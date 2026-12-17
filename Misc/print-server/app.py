#!/usr/bin/env python3
"""
ACPC print server
  - POST /api/submit      : called by acpcprint (client). No auth, but validated against accounts.tsv
  - GET  /admin           : admin panel (HTTP Basic Auth)
Run:
  ADMIN_PASS=secret PRINTER=HP_LaserJet python3 app.py
Test without a printer:
  DRY_RUN=1 ADMIN_PASS=secret python3 app.py
"""
import csv
import os
import secrets
import sqlite3
import subprocess
import time
from functools import wraps
from pathlib import Path

from flask import (Flask, Response, abort, jsonify, render_template_string,
                   request, send_file)

BASE = Path(__file__).resolve().parent
UPLOADS = BASE / "uploads"
UPLOADS.mkdir(exist_ok=True)
DB_PATH = BASE / "print.db"

ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "changeme")
PRINTER = os.environ.get("PRINTER", "")          # empty = CUPS default printer
DRY_RUN = os.environ.get("DRY_RUN", "0") == "1"  # don't call lp, just pretend
ACCOUNTS_FILE = Path(os.environ.get("ACCOUNTS_FILE", BASE / "accounts.tsv"))
PORT = int(os.environ.get("PORT", "8080"))
MAX_MB = int(os.environ.get("MAX_MB", "5"))
ALLOWED_EXT = {".txt", ".pdf", ".c", ".cpp", ".cc", ".h", ".hpp", ".java",
               ".py", ".kt", ".md", ".in", ".out", ".sh"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_MB * 1024 * 1024


# ----------------------------------------------------------------- database
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS requests(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team TEXT NOT NULL,
            username TEXT NOT NULL,
            orig_name TEXT NOT NULL,
            stored_name TEXT NOT NULL,
            size INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',  -- pending|printed|failed|rejected
            note TEXT DEFAULT '',
            copies INTEGER NOT NULL DEFAULT 1,
            created_at REAL NOT NULL,
            printed_at REAL,
            ip TEXT
        );
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
        """)
        for k, v in {"paused": "0", "max_pending": "3"}.items():
            c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (k, v))


def get_setting(key):
    with db() as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r["value"] if r else None


def set_setting(key, value):
    with db() as c:
        c.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, str(value)))


# ----------------------------------------------------------------- accounts
def load_accounts():
    """accounts.tsv format: [id, team_name, username, password]. Returns None if file is missing
    (validation disabled)."""
    if not ACCOUNTS_FILE.exists():
        return None
    acc = {}
    with open(ACCOUNTS_FILE, encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        next(reader, None)
        for row in reader:
            if len(row) >= 4:
                acc[row[2].strip()] = {"name": row[1].strip(), "password": row[3].strip()}
    return acc


# ----------------------------------------------------------------- auth
def need_admin(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        auth = request.authorization
        if not (auth and secrets.compare_digest(auth.username or "", ADMIN_USER)
                and secrets.compare_digest(auth.password or "", ADMIN_PASS)):
            return Response("Login required", 401,
                            {"WWW-Authenticate": 'Basic realm="ACPC Print"'})
        return fn(*a, **kw)
    return wrapper


# ----------------------------------------------------------------- client API
@app.post("/api/submit")
def submit():
    if get_setting("paused") == "1":
        return jsonify(error="printing is paused"), 503

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    f = request.files.get("file")
    if not username or f is None or not f.filename:
        return jsonify(error="bad request"), 400

    team = request.form.get("team_name", username).strip() or username
    acc = load_accounts()
    if acc is not None:
        a = acc.get(username)
        if not a or not secrets.compare_digest(a["password"], password):
            return jsonify(error="invalid credentials"), 403
        team = a["name"]

    ext = Path(f.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        return jsonify(error=f"file type {ext} not allowed"), 415

    with db() as c:
        pending = c.execute(
            "SELECT COUNT(*) n FROM requests WHERE username=? AND status='pending'",
            (username,)).fetchone()["n"]
        if pending >= int(get_setting("max_pending") or 3):
            return jsonify(error="too many pending requests"), 429

        stored = f"{int(time.time())}_{secrets.token_hex(6)}{ext}"
        path = UPLOADS / stored
        f.save(path)
        c.execute(
            "INSERT INTO requests(team,username,orig_name,stored_name,size,created_at,ip) "
            "VALUES(?,?,?,?,?,?,?)",
            (team, username, os.path.basename(f.filename)[:120], stored,
             path.stat().st_size, time.time(), request.remote_addr))
    return jsonify(ok=True)


# ----------------------------------------------------------------- admin API
def row_to_dict(r):
    return {k: r[k] for k in r.keys() if k != "stored_name"}


@app.get("/api/requests")
@need_admin
def list_requests():
    with db() as c:
        rows = c.execute("SELECT * FROM requests ORDER BY id DESC LIMIT 500").fetchall()
    return jsonify(
        requests=[row_to_dict(r) for r in rows],
        settings={"paused": get_setting("paused") == "1",
                  "max_pending": int(get_setting("max_pending") or 3)},
        dry_run=DRY_RUN, printer=PRINTER or "(default)")


def _get(req_id):
    with db() as c:
        r = c.execute("SELECT * FROM requests WHERE id=?", (req_id,)).fetchone()
    if not r:
        abort(404)
    return r


@app.post("/api/requests/<int:req_id>/print")
@need_admin
def do_print(req_id):
    r = _get(req_id)
    copies = max(1, min(5, int((request.json or {}).get("copies", 1))))
    path = UPLOADS / r["stored_name"]
    if not path.exists():
        abort(404)

    if DRY_RUN:
        ok, note = True, "dry-run"
    else:
        cmd = ["lp", "-n", str(copies), "-t", f"{r['team']} - {r['orig_name']}"[:80]]
        if PRINTER:
            cmd += ["-d", PRINTER]
        cmd.append(str(path))
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            ok = p.returncode == 0
            note = (p.stdout if ok else p.stderr).strip()[:200]
        except Exception as e:  # lp missing, timeout, ...
            ok, note = False, str(e)[:200]

    with db() as c:
        c.execute("UPDATE requests SET status=?, note=?, copies=?, printed_at=? WHERE id=?",
                  ("printed" if ok else "failed", note, copies, time.time(), req_id))
    return jsonify(ok=ok, note=note)


@app.post("/api/requests/<int:req_id>/reject")
@need_admin
def reject(req_id):
    _get(req_id)
    reason = ((request.json or {}).get("reason") or "rejected by admin")[:200]
    with db() as c:
        c.execute("UPDATE requests SET status='rejected', note=? WHERE id=?", (reason, req_id))
    return jsonify(ok=True)


@app.post("/api/requests/<int:req_id>/reset")
@need_admin
def reset(req_id):
    _get(req_id)
    with db() as c:
        c.execute("UPDATE requests SET status='pending', note='' WHERE id=?", (req_id,))
    return jsonify(ok=True)


@app.get("/files/<int:req_id>")
@need_admin
def view_file(req_id):
    r = _get(req_id)
    path = UPLOADS / r["stored_name"]
    if not path.exists():
        abort(404)
    # PDFs inline; everything else as plain text (never render uploaded HTML)
    if path.suffix == ".pdf":
        resp = send_file(path, mimetype="application/pdf")
    else:
        resp = send_file(path, mimetype="text/plain; charset=utf-8")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@app.post("/api/settings")
@need_admin
def settings():
    data = request.json or {}
    if "paused" in data:
        set_setting("paused", "1" if data["paused"] else "0")
    if "max_pending" in data:
        set_setting("max_pending", max(1, int(data["max_pending"])))
    return jsonify(ok=True)


# ----------------------------------------------------------------- admin page
PAGE = """<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8">
<title>ACPC Print Queue</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--bg:#f6f7f9;--fg:#1d2330;--card:#fff;--line:#e2e5ea;--ok:#1a9b50;--warn:#d98a00;--bad:#d12f2f;--acc:#2f6fed}
@media (prefers-color-scheme:dark){:root{--bg:#15181e;--fg:#e8ebf0;--card:#1e222a;--line:#2f3541}}
body{margin:0;font-family:system-ui,Tahoma,sans-serif;background:var(--bg);color:var(--fg)}
header{display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:12px 20px;background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0}
h1{font-size:18px;margin:0 0 0 auto}
main{padding:16px 20px}
input,select,button{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
button{cursor:pointer}
button.p{background:var(--acc);color:#fff;border-color:var(--acc)}
button.d{color:var(--bad)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);font-size:14px}
td.l{direction:ltr;text-align:left;font-family:ui-monospace,monospace}
tr.pending{background:rgba(217,138,0,.08)}
.tick{color:var(--ok);font-size:20px;font-weight:700}
.badge{padding:2px 8px;border-radius:10px;font-size:12px;color:#fff}
.b-pending{background:var(--warn)}.b-printed{background:var(--ok)}.b-failed,.b-rejected{background:var(--bad)}
.stat{padding:4px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg)}
.warn{background:var(--bad);color:#fff;padding:6px 20px;text-align:center}
</style></head><body>
<div id="banner"></div>
<header>
  <span class="stat">در انتظار: <b id="npending">0</b></span>
  <span class="stat">چاپ‌شده: <b id="nprinted">0</b></span>
  <input id="q" placeholder="جستجوی تیم / فایل…">
  <select id="filter">
    <option value="all">همه</option><option value="pending" selected>در انتظار</option>
    <option value="printed">چاپ‌شده</option><option value="failed">ناموفق</option>
    <option value="rejected">ردشده</option>
  </select>
  <label>حداکثر صف هر تیم: <input id="maxp" type="number" min="1" style="width:60px"></label>
  <button id="pause"></button>
  <span class="stat" id="printer"></span>
  <h1>🖨️ ACPC Print Queue</h1>
</header>
<main>
<table><thead><tr>
  <th>#</th><th>تیم</th><th>فایل</th><th>حجم</th><th>زمان</th><th>وضعیت</th><th>عملیات</th>
</tr></thead><tbody id="rows"></tbody></table>
</main>
<script>
const $=id=>document.getElementById(id);
let lastPending=-1, paused=false;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtT=t=>t?new Date(t*1000).toLocaleTimeString('fa-IR'):'';
const fmtS=b=>b<1024?b+' B':(b/1024).toFixed(1)+' KB';
const stFa={pending:'در انتظار',printed:'چاپ شد',failed:'خطا',rejected:'رد شد'};

function beep(){try{const a=new AudioContext(),o=a.createOscillator();o.connect(a.destination);
  o.frequency.value=880;o.start();setTimeout(()=>{o.stop();a.close()},200)}catch(e){}}

async function api(url,body){
  const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
  return r.json();
}
async function printReq(id){
  const c=prompt('تعداد نسخه؟','1'); if(c===null)return;
  const r=await api('/api/requests/'+id+'/print',{copies:+c||1});
  if(!r.ok) alert('خطا در چاپ: '+r.note);
  load();
}
async function rejectReq(id){
  const reason=prompt('دلیل رد (برای ثبت):','');
  if(reason===null)return; await api('/api/requests/'+id+'/reject',{reason}); load();
}
async function resetReq(id){await api('/api/requests/'+id+'/reset'); load();}

async function load(){
  const r=await fetch('/api/requests'); if(!r.ok)return;
  const d=await r.json();
  paused=d.settings.paused;
  $('pause').textContent=paused?'▶ ادامه دریافت':'⏸ توقف دریافت';
  $('pause').className=paused?'p':'';
  if(document.activeElement!==$('maxp'))$('maxp').value=d.settings.max_pending;
  $('printer').textContent='پرینتر: '+d.printer;
  $('banner').innerHTML=(d.dry_run?'<div class="warn">حالت DRY_RUN: چیزی چاپ نمی‌شود</div>':'')+
                        (paused?'<div class="warn">دریافت درخواست جدید متوقف است</div>':'');
  const np=d.requests.filter(x=>x.status==='pending').length;
  $('npending').textContent=np;
  $('nprinted').textContent=d.requests.filter(x=>x.status==='printed').length;
  if(lastPending>=0&&np>lastPending)beep();
  lastPending=np;

  const f=$('filter').value, q=$('q').value.toLowerCase();
  $('rows').innerHTML=d.requests.filter(x=>(f==='all'||x.status===f)&&
      (x.team+x.orig_name+x.username).toLowerCase().includes(q)).map(x=>`
    <tr class="${x.status}">
      <td>${x.id}</td>
      <td>${esc(x.team)}<br><small>${esc(x.username)} · ${esc(x.ip||'')}</small></td>
      <td class="l"><a href="/files/${x.id}" target="_blank">${esc(x.orig_name)}</a></td>
      <td>${fmtS(x.size)}</td>
      <td>${fmtT(x.created_at)}</td>
      <td>${x.status==='printed'?'<span class="tick">✔</span> ':''}
          <span class="badge b-${x.status}">${stFa[x.status]}</span>
          ${x.note?'<br><small>'+esc(x.note)+'</small>':''}</td>
      <td>
        ${x.status==='pending'||x.status==='failed'?`<button class="p" onclick="printReq(${x.id})">چاپ</button>
          <button class="d" onclick="rejectReq(${x.id})">رد</button>`:
          `<button onclick="printReq(${x.id})">چاپ مجدد</button>
           <button onclick="resetReq(${x.id})">↺</button>`}
      </td></tr>`).join('');
}
$('pause').onclick=async()=>{await api('/api/settings',{paused:!paused});load();};
$('maxp').onchange=async()=>{await api('/api/settings',{max_pending:+$('maxp').value});};
$('filter').onchange=$('q').oninput=load;
load(); setInterval(load,3000);
</script></body></html>"""


@app.get("/admin")
@need_admin
def admin():
    return render_template_string(PAGE)


@app.get("/")
def index():
    return "ACPC print server", 200


if __name__ == "__main__":
    init_db()
    print(f"Admin: http://0.0.0.0:{PORT}/admin  (user: {ADMIN_USER})"
          f"{'  [DRY RUN]' if DRY_RUN else ''}")
    app.run(host="0.0.0.0", port=PORT, threaded=True)
