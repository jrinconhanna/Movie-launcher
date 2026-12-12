#!/usr/bin/env python3
# Podcasts V2.1 spike (7 Dec): Whatbox reads more shows' feeds, one list per show in ~/radio/shows/<id>.json.
# Same reader as Founders (founders.parse). Runs every hour (cron). Standard Python only.
# If a show's fetch fails, its last good list stays; the other shows still update.
# Run: python3 shows.py            (all shows)    python3 shows.py lenny    (one show)
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from founders import parse

# id: (name, slot, feed). Picked by Javier 7 Dec 13:2x: one show per slot to prove many shows.
SHOWS = {
    "lenny": ("Lenny's Podcast", "Tech", "https://api.substack.com/feed/podcast/10845.rss"),
    "rogan": ("The Joe Rogan Experience", "Chill", "https://feeds.megaphone.fm/GLT1412515089"),
    "killtony": ("Kill Tony", "Sleep", "https://feeds.simplecast.com/JZSQrle9"),
    "businesswars": ("Business Wars", "Tech-Chill", "https://rss.art19.com/business-wars"),  # 12 Dec (Javier): Tech-Chill, growth you listen to like a movie
    "allin": ("All-In", "Tech-Chill", "https://allinchamathjason.libsyn.com/rss"),  # 12 Dec (Javier): Tech-Chill, after Business Wars
}
HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "shows")


def build(sid, data, now=None):
    """Feed bytes for show sid -> the saved list (show name, slot, cover, episodes newest first)."""
    name, slot, feed = SHOWS[sid]
    out = parse(data)
    out.update({"id": sid, "show": name, "slot": slot, "feed": feed,
                "fetched": now or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "count": len(out["episodes"])})
    return out


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "FamiFlix-radio/1 (personal)"})
    return urllib.request.urlopen(req, timeout=90).read()


def save(sid, out, d=DIR):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, sid + ".json")
    with open(p + ".tmp", "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(p + ".tmp", p)


def main(ids):
    bad = 0
    for sid in ids:
        try:
            out = build(sid, fetch(SHOWS[sid][2]))
        except Exception as e:
            print(sid, ": fetch failed, keeping the last good list:", e); bad += 1; continue
        if not out["episodes"]:
            print(sid, ": feed had no playable episodes, keeping the last good list"); bad += 1; continue
        save(sid, out)
        print(sid, ":", out["count"], "episodes, newest", out["episodes"][0]["d"], "|", out["episodes"][0]["t"][:70])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[1:] if a in SHOWS] or list(SHOWS)))
