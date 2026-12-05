# layer: unit
# V4.2 piece 1 (5 Dec): Movies > 0- Collections > <Theme> > "Moviename (year)" becomes a movie in group Collections, theme in category.
# Run: python3 tests/unit/build_collections_test.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "scripts"))
import build
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
it = build.group_items(["./z- Other/1- Movies/0- Collections/Christmas/Merry Christmas, Ted Cooper (2025).mp4",
                         "./z- Other/1- Movies/0- Collections/Christmas/A Dog's Perfect Christmas (2026).mp4",
                         "./z- Other/1- Movies/2- Family/Home Alone (1990).mp4"])
c = it.get("movie|0- Collections/Christmas/Merry Christmas, Ted Cooper (2025).mp4")
ok("B1 a Collections file is a movie in group Collections", c and c["group"] == "Collections" and c["prefer"] == "movie", c)
ok("B2 its theme is the folder name (Christmas), kept in category", c and c["category"] == "Christmas", c)
ok("B3 title and year come from Moviename (year), comma kept", c and c["name"] == "Merry Christmas, Ted Cooper" and c["year"] == 2025, c)
d = it.get("movie|0- Collections/Christmas/A Dog's Perfect Christmas (2026).mp4")
ok("B4 an apostrophe is kept in the title", d and d["name"] == "A Dog's Perfect Christmas" and d["year"] == 2026, d)
h = it.get("movie|2- Family/Home Alone (1990).mp4")
ok("B5 normal movies are unchanged: group Movies, genre from their folder", h and h["group"] == "Movies" and h["category"] == "Family", h)
ok("B6 no genre called Collections is made", not any(v["category"] == "Collections" for v in it.values()))
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
