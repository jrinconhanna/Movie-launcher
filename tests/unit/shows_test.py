# layer: unit
# Podcasts V2.1 (7 Dec): more shows (Lenny, Rogan, Kill Tony) read with the Founders reader, one list per show;
# a failed fetch keeps the last good list; the server hands out /shows/<id>.json and nothing else from disk.
# Run: python3 tests/unit/shows_test.py
import os, sys, json, tempfile, threading, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "radio"))
import shows
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
X = b"""<?xml version="1.0"?><rss xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel><title>KILL TONY</title>
<itunes:image href="https://img/kt.jpg"/>
<item><title>KILL TONY #776</title><guid>k2</guid><pubDate>Tue, 14 Jul 2026 10:00:00 GMT</pubDate><itunes:duration>6480</itunes:duration><enclosure url="https://a/776.mp3"/></item>
<item><title>KILL TONY #777</title><guid>k3</guid><pubDate>Tue, 21 Jul 2026 10:00:00 GMT</pubDate><itunes:duration>1:50:00</itunes:duration><enclosure url="https://a/777.mp3"/></item>
</channel></rss>"""
ok("S1 shows and slots: Lenny Tech, Rogan Chill, Kill Tony Sleep, Business Wars and All-In Tech-Chill (12 Dec)", {k: v[1] for k, v in shows.SHOWS.items()} == {"lenny": "Tech", "rogan": "Chill", "killtony": "Sleep", "businesswars": "Tech-Chill", "allin": "Tech-Chill"})
o = shows.build("killtony", X, now="2026-12-07T12:00:00Z")
ok("S2 a show's list: name, slot, cover, count, newest first", o["show"] == "Kill Tony" and o["slot"] == "Sleep" and o["cover"] == "https://img/kt.jpg" and o["count"] == 2 and o["episodes"][0]["id"] == "k3", {k: o[k] for k in ("show", "slot", "cover", "count")})
ok("S3 lengths read the same way as Founders (6480 s, 1:50:00)", [e["len"] for e in o["episodes"]] == [6600, 6480])
d = tempfile.mkdtemp(); shows.DIR = d
shows.save("killtony", o, d)
ok("S4 saved as shows/killtony.json", json.load(open(os.path.join(d, "killtony.json")))["count"] == 2)
real = shows.fetch
shows.fetch = lambda url: (_ for _ in ()).throw(OSError("feed down"))
rc = shows.main(["killtony"])
ok("S5 a failed fetch keeps the last good list (and says so)", rc == 1 and json.load(open(os.path.join(d, "killtony.json")))["count"] == 2)
shows.fetch = lambda url: b"""<rss><channel><title>x</title></channel></rss>"""
rc = shows.main(["killtony"])
ok("S6 an empty feed doesn't wipe the list", rc == 1 and json.load(open(os.path.join(d, "killtony.json")))["count"] == 2)
shows.fetch = lambda url: X if "simplecast" in url else (_ for _ in ()).throw(OSError("down"))
rc = shows.main(list(shows.SHOWS))
ok("S7 one show failing doesn't stop the others", rc == 1 and os.path.exists(os.path.join(d, "killtony.json")) and not os.path.exists(os.path.join(d, "lenny.json")))
shows.fetch = real
# server: /shows/<id>.json serves the file, rejects anything else
import server
from http.server import ThreadingHTTPServer
server.HERE = os.path.dirname(d); os.rename(d, os.path.join(os.path.dirname(d), "shows")) if not os.path.exists(os.path.join(os.path.dirname(d), "shows")) else None
srv = ThreadingHTTPServer(("127.0.0.1", 0), server.H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
def get(path):
    try:
        r = urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5); return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
st, b = get("/shows/killtony.json")
ok("S8 server: /shows/killtony.json gives the list", st == 200 and json.loads(b)["show"] == "Kill Tony", st)
ok("S9 server: an unknown show is 404", get("/shows/nope.json")[0] == 404)
ok("S10 server: no way out of the shows folder (../, odd names)", get("/shows/..%2Fport.json")[0] == 404 and get("/shows/../port")[0] == 404 and get("/shows/KillTony.json")[0] == 404)
srv.shutdown()
print(f"{sum(R)} of {len(R)} passed"); sys.exit(0 if all(R) else 1)
