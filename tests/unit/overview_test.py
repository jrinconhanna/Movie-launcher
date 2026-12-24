# layer: unit
# 24 Dec: movie descriptions are kept whole, and the ones cut at 400 characters are fetched once more.
# Run: python3 tests/unit/overview_test.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
import build
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
build.time.sleep = lambda s: None
LONG = "x" * 612; calls = []
def fake(path, params, token):
    calls.append(path)
    if path == "/movie/9": raise OSError("TMDB down")
    if path == "/movie/8": return {}
    if path.startswith("/search/"): return {"results": [{"id": 1, "title": "A", "overview": LONG}]}
    return {"overview": LONG}
build.tmdb_get = fake
m = build.tmdb_match({"name": "A", "year": 2015, "prefer": "movie", "group": "Movies"}, "t")
ok("O1 a new match keeps its whole description", m and len(m["overview"]) == 612, m)
cut = lambda i: {"kind": "movie", "tmdb": i, "title": "T", "poster": "/p", "date": "2015", "overview": "y" * 400}
c = {"cut": cut(1), "short": dict(cut(2), overview="Short."), "none": None, "down": cut(9), "empty": cut(8)}
calls.clear(); build.full_overviews(c, "t")
ok("O2 a cut one becomes whole, nothing else in it changes", c["cut"]["overview"] == LONG and (c["cut"]["title"], c["cut"]["poster"], c["cut"]["tmdb"]) == ("T", "/p", 1), c["cut"])
ok("O3 short ones and unmatched ones are left alone", c["short"]["overview"] == "Short." and c["none"] is None and "/movie/2" not in calls, calls)
ok("O4 if TMDB fails or is empty, the old text stays", c["down"]["overview"] == "y" * 400 and c["empty"]["overview"] == "y" * 400)
calls.clear(); build.full_overviews(c, "t")
ok("O5 the next build doesn't fetch the finished one again", "/movie/1" not in calls, calls)
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
