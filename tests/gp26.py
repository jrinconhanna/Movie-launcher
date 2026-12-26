# layer: e2e
# GP26 (staging 26 Dec, Javier's go 20:03): 22 from the Now watching card to the line on every card, alone or with a second one beside it, like Radio. Live follows the flag.
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
S = open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); LIVE = "var GP26 = true" in S
tm = {i["key"]: i["tmdb"] for i in json.load(open(os.path.join(K.ROOT, "library.json"), encoding="utf-8"))["items"]}
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
F = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": ["i:doc|5- Japan/Begin Japanology (2000)"], "Series": ["i:tv|Rick and Morty"], "Movies": ["i:movie|1- Making it/Antitrust (2001).mp4"], "Other": []}
only = lambda *k: {x: (v if x in k else []) for x, v in F.items()}
CASES = [("TOC + playlist", F, None, 18), ("TOC alone", only("Tech", "Docu-series"), None, 26), ("Docs", F, "i:t%s" % tm["doc|5- Japan/Begin Japanology (2000)"], 26), ("Series + movie", F, "i:t%s" % tm["tv|Rick and Morty"], 18), ("Movie + series", F, "i:m%s" % tm["movie|1- Making it/Antitrust (2001).mp4"], 18), ("Movie alone", only("Movies"), None, 26)]
G = "()=>{var c=document.querySelector('.nwcar .nowc:not(.off)')||document.querySelector('.nowc'),l=[...document.querySelectorAll('.nowlbl:not(.nwtl)')].filter(e=>e.offsetParent)[0],r=document.querySelector('.p2r');return [Math.round(l.getBoundingClientRect().top-c.getBoundingClientRect().bottom),r?Math.round(r.getBoundingClientRect().top-l.getBoundingClientRect().top):null,c.dataset.id]}"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for size, vp in (("phone", (390, 844)), ("Mac", (1280, 900))):
        for nm, lists, lp, was in CASES:
            below = {}
            for q in ("?staging", ""):
                pg = b.new_page(viewport={"width": vp[0], "height": vp[1]}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
                pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);%s" % (json.dumps(json.dumps({"lists": lists})), "localStorage.setItem('lastplay',JSON.stringify({k:%s,at:Date.now(),w:1}))" % json.dumps(lp) if lp else ""))
                pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(2500); g = pg.evaluate(G); below[q] = g[1]
                rec(f"G1 [{size}, {q or 'live'}] {nm}: " + ("22 to the line" if q or LIVE else f"{was}, unchanged until the go"), g[0] == (22 if q or LIVE else was) and not errs, [g, errs]); pg.close()
            rec(f"G2 [{size}] {nm}: the space under the line is the same as live", below["?staging"] == below[""], below)
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
