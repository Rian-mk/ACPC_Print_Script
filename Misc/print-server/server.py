#!/usr/bin/env python3
"""
ACPC print server.
 - POST /api/submit   (multipart: team_name, username, password, file)  <- called by the `print` command
 - GET  /             staff dashboard (queue, open PDF, mark as printed)
Run:  pip install flask reportlab ;  python3 server.py
"""
import os, re, time, json, threading, subprocess
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, render_template_string, redirect, abort
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------------- config ----------------
BASE      = os.path.dirname(os.path.abspath(__file__))
QUEUE_DIR = os.path.join(BASE, "queue")            # pdf + source + meta
PORT      = 8080
MAX_BYTES = 512 * 1024                             # max source file size
MAX_PAGES = 15                                     # refuse absurd prints
AUTO_PRINT = False                                 # True -> also send to CUPS with `lp`
PRINTER    = None                                  # e.g. "HP_LaserJet"; None = default printer
FONT_SIZE, LINE_H = 9, 11.2
TAB = 4
# optional: validate team credentials  {"team03": "pass", ...}; empty = no check
CREDENTIALS = {}
# ----------------------------------------

os.makedirs(QUEUE_DIR, exist_ok=True)
lock = threading.Lock()

def _font():
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              "/usr/share/fonts/dejavu/DejaVuSansMono.ttf"):
        if os.path.exists(p):
            pdfmetrics.registerFont(TTFont("Mono", p))
            b = p.replace("Mono.ttf", "Mono-Bold.ttf")
            pdfmetrics.registerFont(TTFont("Mono-B", b if os.path.exists(b) else p))
            return "Mono", "Mono-B"
    return "Courier", "Courier-Bold"
MONO, MONO_B = _font()

def team_label(name):
    m = re.search(r"(\d+)\s*$", name or "")
    return f"TEAM {int(m.group(1))}" if m else (name or "UNKNOWN").upper()

def decode(data: bytes) -> str:
    for enc in ("utf-8", "utf-16"):
        try: return data.decode(enc)
        except Exception: pass
    return data.decode("latin-1")

def wrap_lines(text, max_chars):
    """-> list of (line_no or None, chunk). Long lines wrap; continuation rows have no number."""
    rows = []
    for i, raw in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        raw = raw.expandtabs(TAB).replace("\x0c", "")
        chunks = [raw[j:j + max_chars] for j in range(0, len(raw), max_chars)] or [""]
        for k, c in enumerate(chunks):
            rows.append((i if k == 0 else None, c))
    if rows and rows[-1] == (len(rows), "") and False: rows.pop()
    return rows

def make_pdf(path, team, filename, text, req_id):
    W, H = A4
    ML, MR, MT, MB = 36, 30, 78, 36
    gutter = 34
    cw = pdfmetrics.stringWidth("M", MONO, FONT_SIZE)
    max_chars = int((W - ML - MR - gutter) // cw)
    rows = wrap_lines(text, max_chars)
    per_page = int((H - MT - MB) // LINE_H)
    pages = max(1, -(-len(rows) // per_page))
    if pages > MAX_PAGES:
        raise ValueError(f"too long: {pages} pages (max {MAX_PAGES})")

    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle(f"{team} - {filename}")
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for p in range(pages):
        # header
        c.setFont(MONO_B, 22); c.drawString(ML, H - 40, team)
        c.setFont(MONO, 9)
        c.drawString(ML, H - 55, f"File: {filename}")
        c.drawRightString(W - MR, H - 40, f"Page {p+1}/{pages}")
        c.drawRightString(W - MR, H - 55, f"{stamp}   #{req_id}")
        c.setLineWidth(1); c.line(ML, H - 64, W - MR, H - 64)
        # code
        chunk = rows[p * per_page:(p + 1) * per_page]
        y = H - MT
        for idx, (no, line) in enumerate(chunk):
            if (p * per_page + idx) % 2 == 0:           # light stripe for readability
                c.setFillColorRGB(0.94, 0.94, 0.94)
                c.rect(ML, y - 2.6, W - ML - MR, LINE_H, stroke=0, fill=1)
            c.setFillColorRGB(0.35, 0.35, 0.35); c.setFont(MONO, FONT_SIZE - 1)
            if no is not None:
                c.drawRightString(ML + gutter - 6, y, str(no))
            c.setFillColorRGB(0, 0, 0); c.setFont(MONO, FONT_SIZE)
            c.drawString(ML + gutter, y, line)
            y -= LINE_H
        # gutter line + footer
        c.setStrokeColorRGB(0.6, 0.6, 0.6); c.setLineWidth(0.5)
        c.line(ML + gutter - 3, H - MT + LINE_H - 2.6, ML + gutter - 3, MB)
        c.setStrokeColorRGB(0, 0, 0)
        c.setFont(MONO, 8); c.drawCentredString(W / 2, 20, f"{team}  |  {filename}  |  {p+1}/{pages}")
        c.showPage()
    c.save()
    return pages, len(text.split("\n"))

def meta_path(i): return os.path.join(QUEUE_DIR, f"{i}.json")

def next_id():
    ids = [int(f.split(".")[0]) for f in os.listdir(QUEUE_DIR) if f.endswith(".json")]
    return max(ids, default=0) + 1

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES + 4096

@app.post("/api/submit")
def submit():
    username = (request.form.get("username") or "").strip()
    team = (request.form.get("team_name") or username).strip()
    password = request.form.get("password") or ""
    f = request.files.get("file")
    if not f or not team:
        return jsonify(error="missing file/team"), 400
    if CREDENTIALS and CREDENTIALS.get(username) != password:
        return jsonify(error="bad credentials"), 403
    data = f.read()
    if b"\x00" in data[:4096]:
        return jsonify(error="binary file, not source code"), 415
    filename = os.path.basename(f.filename or "code.txt")[:80]
    text = decode(data)
    with lock:
        rid = next_id()
        pdf_path = os.path.join(QUEUE_DIR, f"{rid}.pdf")
        try:
            pages, nlines = make_pdf(pdf_path, team_label(team), filename, text, rid)
        except ValueError as e:
            return jsonify(error=str(e)), 413
        meta = dict(id=rid, team=team_label(team), filename=filename, pages=pages,
                    lines=nlines, time=time.time(), status="pending")
        json.dump(meta, open(meta_path(rid), "w"))
        open(os.path.join(QUEUE_DIR, f"{rid}.src"), "wb").write(data)
    if AUTO_PRINT:
        cmd = ["lp"] + (["-d", PRINTER] if PRINTER else []) + [pdf_path]
        subprocess.Popen(cmd)
    return jsonify(ok=True, id=rid, pages=pages)

def all_meta():
    out = []
    for fn in os.listdir(QUEUE_DIR):
        if fn.endswith(".json"):
            try: out.append(json.load(open(os.path.join(QUEUE_DIR, fn))))
            except Exception: pass
    return sorted(out, key=lambda m: m["id"], reverse=True)

PAGE = """<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=5>
<title>Print queue</title>
<style>
body{font-family:system-ui,sans-serif;margin:20px;background:#fafafa}
table{border-collapse:collapse;width:100%}th,td{padding:10px 12px;border-bottom:1px solid #ddd;text-align:left}
tr.pending{background:#fff3cd;font-weight:600} tr.done{color:#888}
.team{font-size:1.4em} button,a.b{padding:6px 12px;border:1px solid #444;border-radius:6px;background:#fff;cursor:pointer;text-decoration:none;color:#000}
</style>
<h2>Print queue — pending: {{ pend }}</h2>
<table><tr><th>#</th><th>Team</th><th>File</th><th>Pages</th><th>Time</th><th></th></tr>
{% for m in items %}
<tr class="{{ m.status }}"><td>{{ m.id }}</td><td class=team>{{ m.team }}</td><td>{{ m.filename }}</td>
<td>{{ m.pages }}</td><td>{{ m.t }}</td>
<td><a class=b target=_blank href="/pdf/{{ m.id }}">Open / Print</a>
{% if m.status=='pending' %}<form style="display:inline" method=post action="/done/{{ m.id }}"><button>Printed ✓</button></form>{% endif %}</td></tr>
{% endfor %}</table>"""

@app.get("/")
def index():
    items = all_meta()
    for m in items: m["t"] = datetime.fromtimestamp(m["time"]).strftime("%H:%M:%S")
    return render_template_string(PAGE, items=items, pend=sum(m["status"] == "pending" for m in items))

@app.get("/pdf/<int:i>")
def pdf(i):
    if not os.path.exists(os.path.join(QUEUE_DIR, f"{i}.pdf")): abort(404)
    return send_from_directory(QUEUE_DIR, f"{i}.pdf", mimetype="application/pdf")

@app.post("/done/<int:i>")
def done(i):
    p = meta_path(i)
    if os.path.exists(p):
        m = json.load(open(p)); m["status"] = "done"; json.dump(m, open(p, "w"))
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)