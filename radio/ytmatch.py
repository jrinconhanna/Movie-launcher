#!/usr/bin/env python3
# Podcasts V3.1 spike (7 Dec): pair each audio episode with its YouTube video so FamiFlix can play the video at the
# same second. Lengths match within ~1 s when it's the same edit (titles often differ), so: same length (±2 s), and
# if two videos fit, the closer title wins. Lists the channel only (no download). Writes ~/radio/shows/<show>yt.json:
# {"show": id, "videos": {audio episode id: {"v": video id, "d": video seconds}}, "matched": n, "of": m}
# Run: python3 ytmatch.py [show]
import json, os, re, subprocess, sys, time, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); YDL = os.path.expanduser("~/.local/bin/yt-dlp")
CHANNELS = {"lenny": "https://www.youtube.com/@lennyspodcast/videos", "rogan": "https://www.youtube.com/@joerogan/videos"}  # rogan: 8 Dec 00:37 (Javier)
TOL = 2


def words(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return set(re.sub(r"[^a-z0-9 ]", " ", s).split())


def match(eps, vids):
    """eps: [{id, t, len}], vids: [(video id, title, seconds)] -> {episode id: {v, d}}"""
    out = {}
    for e in eps:
        if not e.get("len"):
            continue
        fit = [v for v in vids if v[2] and abs(v[2] - e["len"]) <= TOL]
        if not fit:
            continue
        ew = words(e["t"])
        fit.sort(key=lambda v: -len(ew & words(v[1])) / max(1, len(ew | words(v[1]))))
        out[e["id"]] = {"v": fit[0][0], "d": fit[0][2]}
    return out


def main(sid):
    r = subprocess.run([YDL, "--flat-playlist", "-J", "--playlist-end", "600", CHANNELS[sid]], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print(sid, ": listing failed:", r.stderr[-300:]); return 1
    d = json.loads(r.stdout)
    vids = [(x.get("id"), x.get("title") or "", int(x["duration"]) if x.get("duration") else None) for x in d.get("entries", [])]
    eps = json.load(open(os.path.join(HERE, "shows", sid + ".json")))["episodes"]
    m = match(eps, vids)
    out = {"show": sid, "videos": m, "matched": len(m), "of": len(eps), "listed": len(vids), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    p = os.path.join(HERE, "shows", sid + "yt.json")
    with open(p + ".tmp", "w") as f:
        json.dump(out, f, separators=(",", ":"))
    os.replace(p + ".tmp", p)
    print(sid, ": matched", len(m), "of", len(eps), "episodes;", len(vids), "videos listed")
    for e in eps[:6]:
        x = m.get(e["id"]); print("   ", e["d"], e["len"], "s |", e["t"][:60], "->", (x["v"] + " " + str(x["d"]) + " s") if x else "no video")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "lenny"))
