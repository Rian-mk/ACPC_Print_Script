I will be documenting acpc image related stuff here.


## Base Image
I pulled the same image as last year(bc we're running out of time, what a surprise). here's the  link :
**[ubuntu-22.04.1-icpc2023-20240207-amd64.iso](https://image.icpc.global/icpc2023/ubuntu-22.04.1-icpc2023-20240207-amd64.iso)**

## Diffs
```bash
diff -qr /path/to/drive1/ /path/to/drive2/
```
- **Brief Output (-q):** The -q (or --brief) flag tells diff to stop as soon as it finds a difference and just report that the files are different. This gives you a clean list.
- **Recursive (-r):** The -r flag makes it scan the entire directory structure.

## The changes we made last year: The installer
so i mounted our image in media and the official icpc image in mnt, and i ran the diff thing :
```bash
sudo diff -qr /mnt/icpc /media/arian/ICPC\ World\ Finals\ 2023\ 2024.11.1 > last_year_changes_iso
```
this was the output :
```diff
Files /mnt/icpc/boot/grub/grub.cfg and /media/arian/ICPC World Finals 2023 2024.11.1/boot/grub/grub.cfg differ
Files /mnt/icpc/boot/grub/loopback.cfg and /media/arian/ICPC World Finals 2023 2024.11.1/boot/grub/loopback.cfg differ
Files /mnt/icpc/boot.catalog and /media/arian/ICPC World Finals 2023 2024.11.1/boot.catalog differ
Files /mnt/icpc/casper/filesystem.manifest and /media/arian/ICPC World Finals 2023 2024.11.1/casper/filesystem.manifest differ
Files /mnt/icpc/casper/filesystem.manifest-minimal-remove and /media/arian/ICPC World Finals 2023 2024.11.1/casper/filesystem.manifest-minimal-remove differ
Files /mnt/icpc/casper/filesystem.manifest-remove and /media/arian/ICPC World Finals 2023 2024.11.1/casper/filesystem.manifest-remove differ
Files /mnt/icpc/casper/filesystem.size and /media/arian/ICPC World Finals 2023 2024.11.1/casper/filesystem.size differ
Files /mnt/icpc/casper/filesystem.squashfs and /media/arian/ICPC World Finals 2023 2024.11.1/casper/filesystem.squashfs differ
Only in /mnt/icpc/casper: filesystem.squashfs.gpg
Files /mnt/icpc/casper/initrd and /media/arian/ICPC World Finals 2023 2024.11.1/casper/initrd differ
Only in /media/arian/ICPC World Finals 2023 2024.11.1/casper: initrd.gz
Files /mnt/icpc/casper/vmlinuz and /media/arian/ICPC World Finals 2023 2024.11.1/casper/vmlinuz differ
Files /mnt/icpc/.disk/info and /media/arian/ICPC World Finals 2023 2024.11.1/.disk/info differ
Files /mnt/icpc/.disk/release_notes_url and /media/arian/ICPC World Finals 2023 2024.11.1/.disk/release_notes_url differ
Files /mnt/icpc/md5sum.txt and /media/arian/ICPC World Finals 2023 2024.11.1/md5sum.txt differ
Files /mnt/icpc/pool/restricted/n/nvidia-graphics-drivers-515/nvidia-kernel-source-515_515.65.01-0ubuntu0.22.04.1_amd64.deb and /media/arian/ICPC World Finals 2023 2024.11.1/pool/restricted/n/nvidia-graphics-drivers-515/nvidia-kernel-source-515_515.65.01-0ubuntu0.22.04.1_amd64.deb differ
Only in /media/arian/ICPC World Finals 2023 2024.11.1: README.diskdefines
```
I don't remember changing these so I'll move on. but the fact that vmlinuz was changed scares me.

## The changes we made last year: The actual fs
so i mounted our squashfs in media and the official one in mnt and ran the diff again :
```bash
sudo diff -qr /mnt/icpcsquashfs /media/arian/disk > last_year_changes_squashfs 
```
some errors occurred. gemini says it's okay and just symlinks to nonexistent files. here is the final result :
```diff
Files /mnt/icpcsquashfs/etc/group and /media/arian/disk/etc/group differ
Files /mnt/icpcsquashfs/etc/group- and /media/arian/disk/etc/group- differ
Files /mnt/icpcsquashfs/etc/gshadow and /media/arian/disk/etc/gshadow differ
Files /mnt/icpcsquashfs/etc/gshadow- and /media/arian/disk/etc/gshadow- differ
Files /mnt/icpcsquashfs/etc/hosts and /media/arian/disk/etc/hosts differ
Files /mnt/icpcsquashfs/etc/iptables.rules and /media/arian/disk/etc/iptables.rules differ
Files /mnt/icpcsquashfs/etc/localtime and /media/arian/disk/etc/localtime differ
Files /mnt/icpcsquashfs/etc/lsb-release and /media/arian/disk/etc/lsb-release differ
Files /mnt/icpcsquashfs/etc/os-release and /media/arian/disk/etc/os-release differ
Files /mnt/icpcsquashfs/etc/passwd and /media/arian/disk/etc/passwd differ
Files /mnt/icpcsquashfs/etc/passwd- and /media/arian/disk/etc/passwd- differ
Files /mnt/icpcsquashfs/etc/shadow and /media/arian/disk/etc/shadow differ
Files /mnt/icpcsquashfs/etc/shadow- and /media/arian/disk/etc/shadow- differ
Files /mnt/icpcsquashfs/etc/subgid and /media/arian/disk/etc/subgid differ
Only in /media/arian/disk/etc: subgid-
Files /mnt/icpcsquashfs/etc/subuid and /media/arian/disk/etc/subuid differ
Only in /media/arian/disk/etc: subuid-
Only in /media/arian/disk/home: icpc
Files /mnt/icpcsquashfs/lib/os-release and /media/arian/disk/lib/os-release differ
Only in /media/arian/disk: lol.sh
Only in /mnt/icpcsquashfs/root: .cache
Only in /media/arian/disk/root: .vim
Only in /media/arian/disk/root: .viminfo
Only in /mnt/icpcsquashfs/run: cryptsetup
Only in /mnt/icpcsquashfs/run: firefox-restart-required
Only in /mnt/icpcsquashfs/run: hplip
Only in /mnt/icpcsquashfs/run: lock
Only in /mnt/icpcsquashfs/run: log
Only in /mnt/icpcsquashfs/run: lvm
Only in /mnt/icpcsquashfs/run: motd
Only in /mnt/icpcsquashfs/run: mount
Only in /mnt/icpcsquashfs/run: openvpn
Only in /mnt/icpcsquashfs/run: openvpn-client
Only in /mnt/icpcsquashfs/run: openvpn-server
Only in /mnt/icpcsquashfs/run: reboot-required
Only in /mnt/icpcsquashfs/run: reboot-required.pkgs
Only in /mnt/icpcsquashfs/run: sendsigs.omit.d
Only in /mnt/icpcsquashfs/run: shm
Only in /mnt/icpcsquashfs/run: speech-dispatcher
Only in /mnt/icpcsquashfs/run: spice-vdagentd
Only in /mnt/icpcsquashfs/run: sudo
Only in /mnt/icpcsquashfs/run: systemd
Only in /mnt/icpcsquashfs/run: ufw.lock
Only in /mnt/icpcsquashfs/run: user
Only in /media/arian/disk: sudorm.sh
Only in /mnt/icpcsquashfs/tmp: .X11-unix
Files /mnt/icpcsquashfs/usr/lib/os-release and /media/arian/disk/usr/lib/os-release differ
Files /mnt/icpcsquashfs/var/log/faillog and /media/arian/disk/var/log/faillog differ
Files /mnt/icpcsquashfs/var/log/lastlog and /media/arian/disk/var/log/lastlog differ
Only in /media/arian/disk/var/spool/cron/crontabs: root
```

* gemini's opinion: **One of these filesystems (/mnt/icpcsquashfs)-theirs- is a snapshot of an actively running system, while the other (/media/arian/disk)-ours- is a customized but "clean" or "master" image.** The presence of directories like /run/systemd, /run/lock, /run/reboot-required, and /tmp/.X11-unix is definitive proof that **/mnt/icpcsquashfs--theirs-- is a snapshot taken from an operating system that was booted and actively running.** These files are created by services as they start up.


so i guess that's cubic fiddling with the environment.

### /etc
* /etc/group : icpc group added
* /etc/group- gdm : group added
* /etc/gshadow and /etc/gshadow- : group passwords
* /etc/hosts : just a newline
* /etc/iptables.rules **IMPORTANT**
	```
	*filter
	:INPUT DROP [0:0]
	:FORWARD DROP [0:0]
	:OUTPUT DROP [0:0]
	
	# internal interface
	-A INPUT -i lo -j ACCEPT
	-A OUTPUT -o lo -j ACCEPT
	
	# allow all outbound
	-A INPUT -s 172.23.128.26 -j ACCEPT
	-A OUTPUT -d 172.23.128.26 -j ACCEPT
	
	
	COMMIT
	```
* /etc/localtime : changed from utc to tehran
* /etc/lsb-release and /etc/os-release : just the name of the distro
* /etc/passwd : added icpc user -> icpc:x:1000:1000:,,,:/home/icpc:/bin/bash
* /etc/passwd- : gnome-initial-setup removed(probably a cubic thing) and icpc added
* /etc/shadow : added two hashes(the base image doesn't have icpc user and is passwordless(nologin))
	```
	root:$y$j9T$O4DS7bGeNVEGRgzrm81DQ1$9QmvKaH2xe7V8vjdPpZC3Bw8JwBrIcew6R79y4QQo1/:20040:0:99999:7:::
	icpc:$y$j9T$iJ4vhmVizAZTh78cW21DM.$.2pPVRHTiXe3t64K.CmeLwgifg5Y/82VlwwTXI5GVp4:20040:0:99999:7:::
	```
	the root password is `iamafuckingloser`(yay saman(98) :D) and the icpc password is `acpc`.
* /etc/shadow- : gnome-initial-setup removed(probably a cubic thing) and root added??
* /etc/subgid and /etc/subuid : icpc:100000:65536(probably an artifact of creating the user)

### /home/icpc
ts was created based on the skel directory bc we added the user. the image didn't have an icpc or contestant user(**I found out this was not the case later on**, as it turns out, the user icpc is made and is a nopassword sudoer by default, we just hadn't booted the image completely into  live mode yet. this is why i recommend making your own image from scratch) and one had to be made. also root was nologin. the directory is the same as skel, with a small difference in .profile where TZ(timezone) is set.

### lol.sh
sets the daavar host in /etc/hosts. bc the whole outside world(including dns) is blocked, and using an ip for daavar is both ugly and not working(the Host header in http is probably crucial here).  it is run by cron(* * * * * /lol.sh - aka every minute)(i think we may have fucked up last year). Mental note for future : use systemd.
```bash
#!/bin/bash

HOST_ENTRY="172.23.128.26 daavar.ce.aut.ac.ir"
HOSTS_FILE="/etc/hosts"

if ! grep -qF "$HOST_ENTRY" "$HOSTS_FILE"; then
    echo "$HOST_ENTRY" | tee -a "$HOSTS_FILE" > /dev/null
fi
```

### sudorm.sh
is run by a cronjob(* * * * * /sudorm.sh - aka every minute). this script removes the casper file in sudoers.d which in turn is supposed to remove sudo from a specific user. idk why(i thought it was ubuntu, i even checked with an icpc live environment) but when you boot `try icpc`(in the preliminary graphical boot session where you can either install or run a live os), it creates a nopassword sudo entry in /etc/sudoers.d/casper named icpc. last year's username was coincidentally icpc, which in turn made the contestants have sudo powers without password(this is bad).  so they wrote this cronjob(yeepee). so guys, **DO NOT NAME YOUR USER ICPC**.
```bash
rm /etc/sudoers.d/casper
```

### /run and /tmp
these are cleared on boot, so they are just an artifact of how the image was made.




## ACPC 2025: The New Era

### Important IPs
* DOMJudge Master: 172.23.132.39
* SFTP Server: 172.23.134.40
* Print Server: 172.23.135.151
* static ip range: 172.23.254.x

### What we did
* set iptables rules(+sftp +print)
	```
	*filter
	:INPUT DROP [0:0]
	:FORWARD DROP [0:0]
	:OUTPUT DROP [0:0]
	
	# internal interface
	-A INPUT -i lo -j ACCEPT
	-A OUTPUT -o lo -j ACCEPT
	
	# allow all outbound
	-A INPUT -s 172.23.128.26 -j ACCEPT
	-A OUTPUT -d 172.23.128.26 -j ACCEPT
	-A INPUT -s 172.23.134.40 -j ACCEPT
	-A OUTPUT -d 172.23.134.40 -j ACCEPT
	-A INPUT -s 172.23.135.151 -j ACCEPT
	-A OUTPUT -d 172.23.135.151 -j ACCEPT
	
	
	COMMIT
	```
* tzselect
* adduser acpc(`acpc`)
* TZ -> /home/acpc/.profile
* passwd root(`samefuckingloser`)
* /root/lol.sh - chmod +x - crontab -e - exec /root/lol.sh
* +network tools(curl net-tools iputils-ping dnsutils traceroute wget)
* /usr/bin/acpclogin+apt install sshfs+chmod 711 **NOTE FOR FUTURE CONTESTS: ONE USER PER TEAM(NOT ONE FOLDER). generate ~/.credentials AFTER you've checked it actually exists**
	```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define REMOTE_HOST "172.23.134.40"
#define REMOTE_USER "backupuser"
#define SSHFS_FIXED_PASSWORD "kavarv"
#define MOUNT_POINT "/home/acpc/Desktop/repository"
#define CREDS_FILE "/home/acpc/.credentials"

int main() {
    char username[128], password[128];
    char path[256];
    char mount_cmd[1024];
    FILE *f;
    struct stat st;

    const char *home = getenv("HOME");
    if (!home) {
        fprintf(stderr, "Error: cannot determine HOME directory.\n");
        return 1;
    }

    char creds_path[512];
    snprintf(creds_path, sizeof(creds_path), "%s/.credentials", home);

    // --- Check if credentials file exists
    if (stat(creds_path, &st) == 0) {
        printf("Using saved credentials from %s\n", creds_path);
        f = fopen(creds_path, "r");
        if (!f) {
            perror("fopen");
            return 1;
        }

        if (fscanf(f, "username=%127s\npassword=%127s", username, password) != 2) {
            fprintf(stderr, "Invalid credentials file format.\n");
            fclose(f);
            return 1;
        }
        fclose(f);
    } else {
        // Prompt user for username
        printf("Enter acpc username: ");
        fflush(stdout);
        if (!fgets(username, sizeof(username), stdin)) {
            fprintf(stderr, "Error reading username.\n");
            return 1;
        }
        username[strcspn(username, "\n")] = 0; // remove newline

        while (strlen(username) == 0) {
            printf("username cannot be empty\nEnter acpc username: ");
            fflush(stdout);
            if (!fgets(username, sizeof(username), stdin)) return 1;
            username[strcspn(username, "\n")] = 0;
        }

        // Prompt user for password (hidden)
        char *p = getpass("Enter sftp password: ");
        strncpy(password, p, sizeof(password) - 1);
        password[sizeof(password) - 1] = '\0';

        while (strlen(password) == 0) {
            p = getpass("password cannot be empty, re-enter: ");
            strncpy(password, p, sizeof(password) - 1);
            password[sizeof(password) - 1] = '\0';
        }

        // Save credentials
        f = fopen(creds_path, "w");
        if (!f) {
            perror("fopen");
            return 1;
        }
        fprintf(f, "username=%s\npassword=%s\n", username, password);
        fclose(f);
        chmod(creds_path, 0600);
    }

    // --- Prepare remote dir
    snprintf(path, sizeof(path), "%s_%s", username, password);

    // --- Ensure mount point exists
    struct stat mp;
    if (stat(MOUNT_POINT, &mp) != 0) {
        char mkdir_cmd[256];
        snprintf(mkdir_cmd, sizeof(mkdir_cmd), "mkdir -p %s", MOUNT_POINT);
        system(mkdir_cmd);
    }

    // --- Build sshfs command
    snprintf(
        mount_cmd, sizeof(mount_cmd),
        "bash -c \"sshfs %s@%s:/%s %s "
        "-o password_stdin,reconnect,ServerAliveInterval=15,ServerAliveCountMax=3,cache=yes,"
        "StrictHostKeyChecking=no,UserKnownHostsFile=/dev/null,"
        "uid=%d,gid=%d,umask=022 <<< '%s'\"",
        REMOTE_USER, REMOTE_HOST, path, MOUNT_POINT,
        getuid(), getgid(), SSHFS_FIXED_PASSWORD
    );


    int ret = system(mount_cmd);
    if (ret != 0) {
        fprintf(stderr, "sshfs mount failed with code %d\n", ret);
        return 1;
    }

    printf("Logged in!\n");
    return 0;
}

	```
* /usr/bin/acpcprint, + apt install libcurl4-gnutls-dev + chmod 711
	```c
/*
 * submit.c
 *
 * Usage:
 *   ./submit /path/to/file
 *
 * Exit codes:
 *   2 - usage / wrong argv count
 *   3 - credentials file not found
 *   4 - target file missing or not readable
 *   5 - credentials file malformed / missing username/password
 *   6 - libcurl error while performing request
 *
 * Build:
 *   gcc -o submit submit.c -lcurl
 *
 * Requires libcurl (development headers) installed.
 */

#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <unistd.h>
#include <sys/stat.h>
#include <errno.h>
#include <curl/curl.h>

static void trim(char *s) {
    char *p = s;
    // trim left
    while (*p && isspace((unsigned char)*p)) p++;
    if (p != s) memmove(s, p, strlen(p) + 1);
    // trim right
    size_t len = strlen(s);
    while (len && isspace((unsigned char)s[len-1])) s[--len] = '\0';
}

static size_t discard_response(void *ptr, size_t size, size_t nmemb, void *userdata) {
    (void)ptr; (void)userdata;
    return size * nmemb;  // tell libcurl we "handled" all data
}

int main(int argc, char **argv) {
    const char *API_URL = "http://172.23.135.151:8080/api/submit";

    if (argc != 2) {
        fprintf(stderr, "Usage: %s /path/to/file\n\tprint your documents! on actual paper!\n\trequires acpclogin.\n", argv[0]);
        return 2;
    }

    const char *filepath = argv[1];

    const char *home = getenv("HOME");
    if (!home) {
        fprintf(stderr, "Error: HOME environment variable not set\n");
        return 3;
    }

    char creds_path[4096];
    int rc = snprintf(creds_path, sizeof(creds_path), "%s/.credentials", home);
    if (rc < 0 || (size_t)rc >= sizeof(creds_path)) {
        fprintf(stderr, "Error: credentials path too long\n");
        return 3;
    }

    // Check credentials file exists and readable
    if (access(creds_path, R_OK) != 0) {
        fprintf(stderr, "Error: credentials file not found at %s. Please run acpclogin\n", creds_path);
        return 3;
    }

    // Parse credentials file for username= and password=
    FILE *f = fopen(creds_path, "r");
    if (!f) {
        fprintf(stderr, "Error: cannot open credentials file %s: %s\n", creds_path, strerror(errno));
        return 3;
    }

    char *username = NULL;
    char *password = NULL;
    char line[4096];
    while (fgets(line, sizeof(line), f)) {
        trim(line);
        if (line[0] == '#' || line[0] == '\0') continue;
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = '\0';
        char *key = line;
        char *val = eq + 1;
        trim(key);
        trim(val);
        if (strcmp(key, "username") == 0) {
            free(username);
            username = strdup(val);
        } else if (strcmp(key, "password") == 0) {
            free(password);
            password = strdup(val);
        }
    }
    fclose(f);

    if (!username || !password) {
        fprintf(stderr, "Error: credentials file malformed or missing 'username'/'password' entries\n");
        free(username); free(password);
        return 5;
    }

    // Check target file readable
    if (access(filepath, R_OK) != 0) {
        fprintf(stderr, "Error: file '%s' does not exist or is not readable: %s\n", filepath, strerror(errno));
        free(username); free(password);
        return 4;
    }

    // Prepare libcurl multipart/form POST
    CURL *curl = curl_easy_init();
    if (!curl) {
        fprintf(stderr, "Error: curl_easy_init failed\n");
        free(username); free(password);
        return 6;
    }

    CURLcode cres = CURLE_OK;
    curl_mime *mime = curl_mime_init(curl);
    curl_mimepart *part = NULL;

    // team_name
    part = curl_mime_addpart(mime);
    curl_mime_name(part, "team_name");
    curl_mime_data(part, username, CURL_ZERO_TERMINATED);

    // username
    part = curl_mime_addpart(mime);
    curl_mime_name(part, "username");
    curl_mime_data(part, username, CURL_ZERO_TERMINATED);

    // password
    part = curl_mime_addpart(mime);
    curl_mime_name(part, "password");
    curl_mime_data(part, password, CURL_ZERO_TERMINATED);


    // file part
    part = curl_mime_addpart(mime);
    curl_mime_name(part, "file");
    curl_mime_filedata(part, filepath);

    // configure easy handle
    curl_easy_setopt(curl, CURLOPT_URL, API_URL);
    curl_easy_setopt(curl, CURLOPT_MIMEPOST, mime);
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, discard_response);


    // Optional: make libcurl verbose for debug (comment out in production)
    // curl_easy_setopt(curl, CURLOPT_VERBOSE, 1L);

    // follow redirects if server redirects
    curl_easy_setopt(curl, CURLOPT_FOLLOWLOCATION, 1L);

    // perform
    cres = curl_easy_perform(curl);
    if (cres != CURLE_OK) {
        fprintf(stderr, "Error: curl_easy_perform() failed: %s\n", curl_easy_strerror(cres));
        curl_mime_free(mime);
        curl_easy_cleanup(curl);
        free(username); free(password);
        return 6;
    }

    // get HTTP status code and optionally print it
    long http_code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
    if (http_code >= 400) {
        fprintf(stderr, "Server returned HTTP %ld\n", http_code);
        // still treat as error
        curl_mime_free(mime);
        curl_easy_cleanup(curl);
        free(username); free(password);
        return 6;
    }

    // clean up
    curl_mime_free(mime);
    curl_easy_cleanup(curl);
    free(username); free(password);
    printf("Sent for printing\n");
    // success
    return 0;
}

	```
* /root/ping-check
	```bash
#!/bin/bash
# Monitor AUT network connectivity every 10 seconds
# internet.aut.ac.ir => !
# daavar.ce.aut.ac.ir down => #
# both up => !
# both down => #

while true; do
  IP=$(hostname -I | awk '{print $1}')
  clear
  echo "System IP: $IP"

  echo "Checking internet.aut.ac.ir..."
  timeout 5 curl -s --connect-timeout 3 --max-time 5 https://internet.aut.ac.ir > /dev/null
  INTERNET_OK=$?

  echo "Checking daavar.ce.aut.ac.ir..."
  timeout 5 curl -s --connect-timeout 3 --max-time 5 http://daavar.ce.aut.ac.ir > /dev/null
  DAAVAR_OK=$?

  cols=$(tput cols)
  lines=$(tput lines)

  if [[ $INTERNET_OK -eq 0 ]]; then
    line=$(printf '!%.0s' $(seq 1 $cols))
    for ((i=1; i<=lines; i++)); do echo "$line"; done
  elif [[ $DAAVAR_OK -ne 0 ]]; then
    line=$(printf '#%.0s' $(seq 1 $cols))
    for ((i=1; i<=lines; i++)); do echo "$line"; done
  else
    echo -e "\n✅ ok"
  fi

  sleep 10
done
	```
* /root/ip-toggle. **UNTESTED**, made as a last resort solution.(okay i tested it, it always thinks it has to set an static ip, and the static ip couldn't ping daavar).
	```bash
#!/bin/bash
# Usage: sudo ./toggle-ip.sh <last_octet>
# Example: sudo ./toggle-ip.sh 42

set -euo pipefail

LAST_OCTET=${1:-}
if [[ -z "$LAST_OCTET" || ! "$LAST_OCTET" =~ ^[0-9]+$ || "$LAST_OCTET" -lt 1 || "$LAST_OCTET" -gt 254 ]]; then
  echo "Usage: sudo $0 <1-254>"
  exit 1
fi

# Detect the main (non-loopback, up) interface
IFACE=$(ip -o link show | awk -F': ' '!/lo/ && /state UP/ {print $2; exit}')
if [ -z "$IFACE" ]; then
  echo "❌ No active interface found."
  exit 1
fi

echo "Detected interface: $IFACE"

# Check if dhclient is currently running for this interface
if pgrep -a dhclient | grep -q "$IFACE"; then
  MODE="dhcp"
else
  MODE="static"
fi

echo "Current mode: $MODE"

# Flush old addresses
sudo ip addr flush dev "$IFACE"

if [[ "$MODE" == "dhcp" ]]; then
  # Switch from DHCP → static
  IP="172.23.254.${LAST_OCTET}"
  echo "🔧 Switching $IFACE to static IP: $IP/23"
  sudo ip addr add "$IP/23" dev "$IFACE"
  sudo ip link set "$IFACE" up
  sudo ip route add default via 172.23.254.1 || true
  echo "✅ Set to static $IP"
else
  # Switch from static → DHCP
  echo "🔧 Switching $IFACE to DHCP"
  sudo dhclient -r "$IFACE" || true  # release old lease if any
  sudo dhclient "$IFACE"
  echo "✅ Set to DHCP"
fi

# Show current config
sleep 1
ip addr show "$IFACE" | grep "inet "

	```
* /usr/share/background/ICPC-somethingidkidontevencareanymoreits4am. background image.


## Populating the flashes(aka mitosis)
so there's this protocol now, you plug your flash drive which you want to boot from into the rightmost usb port, and you plug the receiving flash drive into the left usb port. run the latter command and boom, you have a new bootable flash drive! drive1 is the drive that has a partition mounted as /cdrom(aka the booted drive). and drive2 is the receiver.
```bash
dd if=/dev/drive1 of=/dev/drive2 bs=4M status=progress && sync
```
start from smaller usb drives and move onto the larger ones(or dd might fail)
this solution will increase your happy flashes(TM) exponentially!




# The end
so the contest is over, here's a list of things i think i should've done differently(my broken humor included)

## The issues with the current approach
* 1. clion's trial was over and was unusable(damn paywall). probably should set the time to 2024.
* 2. .credentials was being made even if the user entered wrong credentials, forcing us to delete it manually.
* 3. i wanted to use ansible to fix the two previous issues, but had forgotten to setup my ssh keys.
* 4. there's lots of bloat(nvidia drivers were the main cause of the slow boot)
* 5. i tested the static ip script **Briefly**. it worked and set the ip, but the network was like hell nah who the hell are you.

## My opinion on the upcoming years' images
* 1. make it from scratch(zero, nada). or at least, take a diff between the official ubuntu image and the icpc base image, just to make sure. turns out, they also rush things to the last minute just like us.
* 2. include your ssh keys :). ansible may not be the best way to set everything up, but could help mitigate the need to do mitosis again(around 2 hours and lots of strain on your back).
* 3. ffs, make a user per team. wtf is this {user}\_{pass} folder auth.
* 4. do some research on netboot(PXE)
