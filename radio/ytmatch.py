#!/usr/bin/env python3
# Podcasts V3.1 spike (7 Dec): pair each audio episode with its YouTube video so FamiFlix can play the video at the
# same second. Lengths match within ~1 s when it's the same edit (titles often differ), so: same length (±2 s), and
# if two videos fit, the closer title wins. Lists the channel only (no download). Writes ~/radio/shows/<show>yt.json:
# {"show": id, "videos": {audio episode id: {"v": video id, "d": video seconds}}, "matched": n, "of": m}
# Run: python3 ytmatch.py [show]
import json, os, re, subprocess, sys, time, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); YDL = os.path.expanduser("~/.local/bin/yt-dlp")
CHANNELS = {"lenny": "https://www.youtube.com/@lennyspodcast/videos", "rogan": "https://www.youtube.com/@joerogan/videos", "founders": "https://www.youtube.com/@founderspodcast1/videos"}  # rogan: 8 Dec 00:37; founders: 8 Dec 01:25 (Javier)
TOL = 2


def words(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return set(re.sub(r"[^a-z0-9 ]", " ", s).split())


def num(t):
    m = re.search(r"#\s?(\d{2,5})\b", t or "")
    return m.group(1) if m else None


def match(eps, vids):
    """eps: [{id, t, len}], vids: [(video id, title, seconds)] -> {episode id: {v, d}}.
    8 Dec: an episode number in both titles ("#2592") wins over length (Rogan: lengths collide and his audio has ads);
    every video is used once at most."""
    out, used = {}, set()
    bynum = {}
    for v in vids:
        n = num(v[1])
        if n and n not in bynum:
            bynum[n] = v
    for e in eps:
        n = num(e.get("t"))
        if n and n in bynum and bynum[n][0] not in used:
            v = bynum[n]; out[e["id"]] = {"v": v[0], "d": v[2], "by": "number"}; used.add(v[0])
    for e in eps:
        if e["id"] in out or (bynum and num(e.get("t"))):  # numbered show: no guessing by length (clips share lengths)
            continue
        if not e.get("len"):
            continue
        fit = [v for v in vids if v[2] and abs(v[2] - e["len"]) <= TOL and v[0] not in used and not num(v[1])]
        if not fit:
            continue
        ew = words(e["t"])
        fit.sort(key=lambda v: -len(ew & words(v[1])) / max(1, len(ew | words(v[1]))))
        out[e["id"]] = {"v": fit[0][0], "d": fit[0][2], "by": "length"}; used.add(fit[0][0])
    return out


def main(sid, live=False):
    r = subprocess.run([YDL, "--flat-playlist", "-J", "--playlist-end", "600", CHANNELS[sid]], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print(sid, ": listing failed:", r.stderr[-300:]); return 1
    d = json.loads(r.stdout)
    vids = [(x.get("id"), x.get("title") or "", int(x["duration"]) if x.get("duration") else None) for x in d.get("entries", [])]
    eps = json.load(open(os.path.join(HERE, "founders.json") if sid == "founders" else os.path.join(HERE, "shows", sid + ".json")))["episodes"]  # Founders keeps its own list (V1)
    m = match(eps, vids)
    out = {"show": sid, "videos": m, "matched": len(m), "of": len(eps), "listed": len(vids), "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    p = os.path.join(HERE, "shows", sid + ("yt.json" if live else "ytnext.json"))  # 8 Dec: a show's list goes to staging (ytnext) first; live (yt) only with --live
    with open(p + ".tmp", "w") as f:
        json.dump(out, f, separators=(",", ":"))
    os.replace(p + ".tmp", p)
    print(sid, ": matched", len(m), "of", len(eps), "episodes (", sum(1 for x in m.values() if x["by"] == "number"), "by number,", sum(1 for x in m.values() if x["by"] == "length"), "by length );", len(vids), "videos listed ->", os.path.basename(p))
    for e in eps[:6]:
        x = m.get(e["id"]); print("   ", e["d"], e["len"], "s |", e["t"][:60], "->", (x["v"] + " " + str(x["d"]) + " s by " + x["by"] + (" (length differs %+d s)" % (x["d"] - e["len"]) if x["d"] and abs(x["d"] - e["len"]) > TOL else "")) if x else "no video")
    return 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sys.exit(main(a[0] if a else "lenny", "--live" in sys.argv))
