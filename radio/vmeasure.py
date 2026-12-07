#!/usr/bin/env python3
# Podcasts V3.1 spike (7 Dec): fetch one Lenny video to ~/radio/video/lenny/<video id>.mp4 (720p) and measure the gap
# between the podcast audio and the video's sound at start, middle and end (cross-correlation of 8 kHz mono).
# Run: python3 vmeasure.py <audio episode id or title words> <video id>
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); YDL = os.path.expanduser("~/.local/bin/yt-dlp")
aid, vid = sys.argv[1], sys.argv[2]
EPS = json.load(open(os.path.join(HERE, "shows", "lenny.json")))["episodes"]
ep = ([e for e in EPS if e["id"] == aid] or [e for e in EPS if aid.lower() in e["t"].lower()])[0]  # id, or words in the title
print("AUDIO", ep["id"], "|", ep["t"][:80])
vd = os.path.join(HERE, "video", "lenny"); os.makedirs(vd, exist_ok=True); vf = os.path.join(vd, vid + ".mp4")
if not os.path.exists(vf):
    r = subprocess.run([YDL, "-q", "--no-warnings", "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/b[height<=720]", "--merge-output-format", "mp4", "-o", vf, "https://www.youtube.com/watch?v=" + vid], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0 or not os.path.exists(vf): print("VIDEO DOWNLOAD FAILED:", (r.stderr or r.stdout)[-600:]); sys.exit(1)
print("VIDEO", vf, "%.0f MB" % (os.path.getsize(vf) / 1e6))
tmp = tempfile.mkdtemp(); af = os.path.join(tmp, "a.mp3")
subprocess.run(["curl", "-sSL", "-o", af, ep["mp3"]], check=True, timeout=900)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())
da, dv = dur(af), dur(vf); print("LENGTH audio %.1f s (feed %s) | video %.1f s | diff %.1f s" % (da, ep["len"], dv, da - dv))
SR = 8000
def pcm(f, start, length):
    o = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, start)), "-t", str(length), "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(o, dtype=np.int16).astype(np.float32)
for name, t in (("start", 120), ("middle", da / 2), ("end", da - 300)):
    clip = pcm(af, t, 20); W = 240; win = pcm(vf, t - W, 2 * W + 20)
    if len(clip) < SR or len(win) < len(clip): print("GAP", name, "too short"); continue
    n = 1 << int(np.ceil(np.log2(len(win) + len(clip))))
    c = np.fft.irfft(np.fft.rfft(win, n) * np.conj(np.fft.rfft(clip, n)), n)[: len(win) - len(clip)]
    k = int(np.argmax(c)); norm = c[k] / (np.linalg.norm(clip) * np.linalg.norm(win[k:k + len(clip)]) + 1e-9)
    off = (t - W + k / SR) - t
    print("GAP %-6s at %5.0f s: video is %+.2f s from audio (match %.2f)" % (name, t, off, norm))
os.remove(af); os.rmdir(tmp)
