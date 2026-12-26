# layer: unit
# 26 Dec (Movies Bugs 19): since 10 Dec Trakt shows a build that isn't signed in only the newest 25 plays; the full watched list is kept and added to.
# Run: python3 tests/unit/watched_test.py
import copy, json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
F = lambda i, at: {"watched_at": at, "movie": {"ids": {"tmdb": i}}}
E = lambda t, s, e, at: {"watched_at": at, "show": {"ids": {"tmdb": t}}, "episode": {"season": s, "number": e}}
S = {"movies": [1, 2, 3], "shows": {"655": {"7": [1, 2]}}, "added": {}}
s = copy.deepcopy(S); n = build.merge_watched(s, [F(3, "2026-12-20")], [E(655, 7, 2, "2026-12-20")])
ok("W1 a short answer from Trakt never shrinks the list", s == S and n == (0, 0), s)
n = build.merge_watched(s, [F(4, "2026-12-26"), F(3, "2026-12-20")], [E(655, 7, 3, "2026-12-26"), E(9, 1, 1, "2026-12-25"), E(655, 7, 2, "2026-12-20")])
ok("W2 a new movie, episode and series are added", s["movies"] == [1, 2, 3, 4] and s["shows"] == {"655": {"7": [1, 2, 3]}, "9": {"1": [1]}} and n == (3, 0), s)
n = build.merge_watched(s, [F(3, "2026-12-20")], [E(655, 7, 2, "2026-12-20")])
ok("W3 undone in Trakt: the new ones come off again, the old ones stay", s["movies"] == [1, 2, 3] and s["shows"] == S["shows"] and n == (0, 3), s)
build.merge_watched(s, [F(4, "2026-12-26")], []); n = build.merge_watched(s, [F(5, "2026-12-30"), F(6, "2026-12-29")], [])
ok("W4 a play that is simply too old for the newest 25 stays", 4 in s["movies"] and n == (2, 0) and "m:4" not in s["added"], s)
before = copy.deepcopy(s); build.merge_watched(s, [], []); ok("W5 an empty answer takes nothing off", s["movies"] == before["movies"] and s["shows"] == before["shows"], s)
d = json.load(open(os.path.join(ROOT, "data", "watched.json"), encoding="utf-8"))
ok("W6 the saved list is the full one (291 films, 33 shows, 551 episodes on 26 Dec)", len(d["movies"]) >= 285 and len(d["shows"]) >= 33 and sum(len(e) for v in d["shows"].values() for e in v.values()) >= 545, [len(d["movies"]), len(d["shows"])])
L = json.load(open(os.path.join(ROOT, "library.json"), encoding="utf-8")); w = sum(i.get("status") == "watched" for i in L["items"])
ok("W7 the library shows them (265 titles watched on 10 Dec, 25 when it broke)", w >= 250, w)
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
