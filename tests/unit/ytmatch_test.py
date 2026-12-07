# layer: unit
# Podcasts V3.1 (7 Dec): audio episodes paired with YouTube videos by length (±2 s; titles often differ), closer title wins a tie.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "radio"))
import ytmatch
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))
eps = [{"id": "a1", "t": "Coding is solved—now what do we do? | Simon Willison", "len": 4433},
       {"id": "a2", "t": "Inside tech’s fastest-growing role | Jack Gaul", "len": 5624},
       {"id": "a3", "t": "First principles | Sherif Mansour", "len": 4898},
       {"id": "a4", "t": "Why PMs are suddenly valuable again | Tulsee Doshi", "len": 3513},
       {"id": "a5", "t": "No length", "len": None}]
vids = [("v1", "Coding is solved: Now what do we do? | Simon Willison", 4434), ("v2", "WTF is a forward-deployed engineer?", 5625),
        ("v3", "What it takes to be a top PM today | Robby Stein", 1153), ("v4", "Why PMs are suddenly valuable again | Tulsee Doshi", 3513),
        ("v5", "A short about PMs", 3514), ("v6", "No duration", None)]
m = ytmatch.match(eps, vids)
ok("Y1 same length matches even when titles differ (Jack Gaul → v2)", m.get("a2", {}).get("v") == "v2", m)
ok("Y2 1 s apart still matches (Simon Willison → v1)", m.get("a1", {}).get("v") == "v1")
ok("Y3 no video of that length: no match (Sherif Mansour)", "a3" not in m)
ok("Y4 two videos fit the length: the closer title wins (Tulsee Doshi → v4, not the short)", m.get("a4", {}).get("v") == "v4")
ok("Y5 an episode without a length is skipped", "a5" not in m)
print(f"{sum(R)} of {len(R)} passed"); sys.exit(0 if all(R) else 1)
