# layer: unit
# Podcasts V1.1 (6 Dec): the Founders feed becomes the episode list Whatbox hands to FamiFlix.
# Run: python3 tests/unit/feed_test.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "radio"))
import founders
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
X = b"""<?xml version="1.0"?><rss xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel><title>Founders</title>
<itunes:image href="https://img/cover.jpg"/>
<item><title>#400 Old one</title><guid>g1</guid><pubDate>Mon, 03 Jun 2024 10:00:00 GMT</pubDate><itunes:duration>5400</itunes:duration>
<description>&lt;p&gt;Hello &amp;amp; &lt;b&gt;world&lt;/b&gt;&lt;/p&gt;</description><enclosure url="https://a/1.mp3" type="audio/mpeg"/></item>
<item><title> #465 Newest </title><guid>g3</guid><pubDate>Sun, 30 Nov 2026 08:00:00 GMT</pubDate><itunes:duration>1:02:03</itunes:duration>
<itunes:summary>Short text</itunes:summary><enclosure url="https://a/3.mp3" type="audio/mpeg"/></item>
<item><title>#430 Middle</title><guid>g2</guid><pubDate>Tue, 01 Jul 2025 10:00:00 GMT</pubDate><itunes:duration>45:30</itunes:duration>
<description>""" + b"x" * 900 + b"""</description><enclosure url="https://a/2.mp3" type="audio/mpeg"/></item>
<item><title>No audio</title><guid>g4</guid><pubDate>Tue, 01 Jul 2025 10:00:00 GMT</pubDate></item>
<item><title>No date or length</title><guid>g5</guid><enclosure url="https://a/5.mp3"/></item>
</channel></rss>"""
o = founders.parse(X); e = o["episodes"]
ok("F1 every episode with audio is kept (4 of 5; one has no MP3)", len(e) == 4, len(e))
ok("F2 newest first; undated last", [x["id"] for x in e] == ["g3", "g2", "g1", "g5"], [x["id"] for x in e])
ok("F3 title trimmed, date as YYYY-MM-DD", e[0]["t"] == "#465 Newest" and e[0]["d"] == "2026-11-30", e[0])
ok("F4 length read as seconds from 1:02:03, 45:30 and 5400", [e[0]["len"], e[1]["len"], e[2]["len"]] == [3723, 2730, 5400], [x["len"] for x in e])
ok("F5 description: tags and entities cleaned to plain text", e[2]["desc"] == "Hello & world", e[2]["desc"])
ok("F6 description capped at 600 characters", len(e[1]["desc"]) == 600, len(e[1]["desc"]))
ok("F7 MP3 link kept", e[0]["mp3"] == "https://a/3.mp3")
ok("F8 missing date and length don't break it (empty date, no length)", e[3]["d"] == "" and e[3]["len"] is None, e[3])
ok("F9 show cover read from the feed", o["cover"] == "https://img/cover.jpg", o["cover"])
ok("F10 feed is Founders only (Megaphone DSLLC6297708582), not the David Senra show", founders.FEED.endswith("DSLLC6297708582"))
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
