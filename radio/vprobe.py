#!/usr/bin/env python3
# Podcasts V3.1 spike (7 Dec): read-only probe on Whatbox. Which tools are there (yt-dlp, ffmpeg, numpy), how much disk,
# and do Lenny's latest YouTube videos match his latest audio episodes by title? Downloads nothing.
import json, os, re, shutil, subprocess, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
def have(cmd):
    p = shutil.which(cmd) or (os.path.expanduser("~/.local/bin/" + cmd) if os.path.exists(os.path.expanduser("~/.local/bin/" + cmd)) else None)
    return p
for c in ("yt-dlp", "ffmpeg", "ffprobe"):
    p = have(c); v = ""
    if p:
        try: v = subprocess.run([p, "--version" if c == "yt-dlp" else "-version"], capture_output=True, text=True, timeout=30).stdout.splitlines()[0][:60]
        except Exception as e: v = "err " + str(e)
    print("TOOL", c, p or "missing", v)
try:
    import numpy; print("TOOL numpy", numpy.__version__)
except Exception: print("TOOL numpy missing")
t, u, f = shutil.disk_usage(os.path.expanduser("~")); print("DISK free %.0f GB of %.0f GB" % (f / 1e9, t / 1e9))
def norm(s): s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower(); return re.sub(r"[^a-z0-9 ]", " ", s).split()
ydl = have("yt-dlp")
if not ydl: print("NO yt-dlp: cannot list videos"); sys.exit(0)
r = subprocess.run([ydl, "--flat-playlist", "-J", "--playlist-end", "25", "https://www.youtube.com/@lennyspodcast/videos"], capture_output=True, text=True, timeout=180)
if r.returncode != 0: print("YT list failed:", r.stderr[-400:]); sys.exit(0)
d = json.loads(r.stdout); vids = [(e.get("id"), e.get("title") or "", e.get("duration")) for e in d.get("entries", [])]
print("CHANNEL", d.get("channel_id") or d.get("id"), "|", d.get("channel") or d.get("title"), "| videos listed", len(vids))
aud = json.load(open(os.path.join(HERE, "shows", "lenny.json")))["episodes"][:8]
for a in aud:
    aw = set(norm(a["t"])); best = None
    for vid, vt, dur in vids:
        vw = set(norm(vt)); sc = len(aw & vw) / max(1, len(aw | vw))
        if not best or sc > best[0]: best = (sc, vid, vt, dur)
    print("MATCH %.2f | audio %s %ss | %s" % (best[0], a["d"], a["len"], a["t"][:70]))
    print("      -> video %s %ss | %s" % (best[1], best[3], best[2][:70]))
