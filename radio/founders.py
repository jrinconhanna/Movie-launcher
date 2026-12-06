#!/usr/bin/env python3
# Podcasts V1.1 spike (6 Dec): Whatbox reads the Founders feed and keeps the episode list as founders.json.
# Runs on Whatbox every hour (cron). Standard Python only. If the fetch fails, the last good list stays.
# Run: python3 founders.py            (writes ~/radio/founders.json next to this file)
import json, os, re, sys, time, html, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://feeds.megaphone.fm/DSLLC6297708582"  # Founders (Apple id 1141877104), Founders only, not the "David Senra" show
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "founders.json")
IT = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
DESC_MAX = 600  # characters of description kept per episode (spike: keeps the list light)


def seconds(v):
    """itunes:duration as seconds: '5400', '90:00' or '1:30:00'. None if unreadable."""
    v = (v or "").strip()
    if not v:
        return None
    try:
        if ":" in v:
            s = 0
            for p in v.split(":"):
                s = s * 60 + int(float(p))
            return s
        return int(float(v))
    except ValueError:
        return None


def plain(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = re.sub(r"\s+", " ", html.unescape(t)).strip()
    return t[:DESC_MAX]


def parse(xml_bytes):
    """Feed bytes -> list of episodes, newest first."""
    ch = ET.fromstring(xml_bytes).find("channel")
    eps = []
    for it in ch.findall("item"):
        enc = it.find("enclosure")
        url = enc.get("url") if enc is not None else None
        if not url:
            continue  # nothing to play
        try:
            d = parsedate_to_datetime(it.findtext("pubDate") or "")
            iso, ts = d.strftime("%Y-%m-%d"), d.timestamp()
        except Exception:
            iso, ts = "", 0
        eps.append({
            "id": (it.findtext("guid") or url).strip(),
            "t": (it.findtext("title") or "").strip(),
            "d": iso,
            "len": seconds(it.findtext(IT + "duration")),
            "desc": plain(it.findtext(IT + "summary") or it.findtext("description")),
            "mp3": url,
            "_ts": ts,
        })
    eps.sort(key=lambda e: e["_ts"], reverse=True)
    for e in eps:
        e.pop("_ts")
    img = ch.find(IT + "image")
    return {"show": "Founders", "cover": img.get("href") if img is not None else None, "episodes": eps}


def main():
    try:
        req = urllib.request.Request(FEED, headers={"User-Agent": "FamiFlix-radio/1 (personal)"})
        data = urllib.request.urlopen(req, timeout=60).read()
        out = parse(data)
    except Exception as e:
        print("Fetch failed, keeping the last good list:", e)
        return 1
    out.update({"feed": FEED, "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "count": len(out["episodes"])})
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, OUT)
    print("Founders:", out["count"], "episodes, newest", out["episodes"][0]["d"] if out["episodes"] else "-")
    return 0


if __name__ == "__main__":
    sys.exit(main())
