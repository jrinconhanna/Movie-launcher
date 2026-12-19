# layer: e2e
# V3-Fix small fix (20 Dec, Javier): Radio rows below the hero: label/text top-aligned with the cover, ▶ stays centred.
# 20 Dec 00:17 (mockup v1.3 option 3): 14px above and below each row's content; a swipe pair resizes to the row you are on.
# Live follows the RQ20 flag, so going live is one switch with no test repairs.
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = bool(re.search(r"var RQ20 = true", open(os.path.join(os.path.dirname(__file__), "..", "index.html")).read()))
M = """(()=>{return [...document.querySelectorAll('#rdf .rhslot')].map(b=>{var c=b.firstElementChild.getBoundingClientRect(),t=b.children[1].firstElementChild.getBoundingClientRect(),p=b.querySelector('.rhsp'),r=b.getBoundingClientRect(),pr=p?p.getBoundingClientRect():null;
  return {id:b.dataset.show,dt:Math.round(t.top-c.top),pc:pr?Math.round((pr.top+pr.height/2)-(r.top+r.height/2)):0}})})()"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg, errs = K.go(b, q, seed=K.SEED)
        if q == "": pg.evaluate("var x=document.querySelector('.nowlbl .rdc');x&&x.click()"); pg.wait_for_timeout(1800)
        rows = pg.evaluate(M)
        nm = q or "live"
        rec(nm + ": rows found", len(rows) > 0, rows)
        if on: rec(nm + ": label top = cover top on every row", all(abs(r["dt"]) <= 1 for r in rows), rows)
        else: rec(nm + ": rows still centred (flag off)", any(abs(r["dt"]) > 1 for r in rows), rows)
        rec(nm + ": ▶ centred in the row", all(abs(r["pc"]) <= 1 for r in rows), rows)
        if on:
            g = pg.evaluate("""(()=>{return [...document.querySelectorAll('#rdf .rhslot')].filter(b=>!b.closest('.rhrcar')||b.getBoundingClientRect().left>=0&&b.getBoundingClientRect().left<200).map(b=>{var r=b.getBoundingClientRect(),c=b.firstElementChild.getBoundingClientRect(),t=b.children[1].getBoundingClientRect(),bw=parseFloat(getComputedStyle(b).borderTopWidth);return {id:b.dataset.show,top:Math.round(c.top-r.top-bw),bot:Math.round(r.bottom-bw-Math.max(c.bottom,t.bottom))}})})()""")
            rec(nm + ": 14px above and below each row's content", len(g) > 0 and all(x["top"] == 14 and abs(x["bot"] - 14) <= 1 for x in g), g)
            fitc = "(()=>{var c=document.querySelector('#rdf .rhrcar'),pg=c.querySelector('.rhpg'),n=Math.round(pg.scrollLeft/Math.max(1,pg.clientWidth)),k=pg.children[n];return {car:Math.round(c.getBoundingClientRect().height),row:Math.round(k.getBoundingClientRect().height+pg.offsetTop),n:n,h:[...pg.children].map(x=>Math.round(x.getBoundingClientRect().height))}})()"
            f0 = pg.evaluate(fitc)
            rec(nm + ": a swipe pair is as tall as the row showing", abs(f0["car"] - f0["row"]) <= 1, f0)
            pg.evaluate("(()=>{var pg=document.querySelector('#rdf .rhrcar .rhpg');pg.scrollLeft=pg.children[1].offsetLeft-pg.children[0].offsetLeft})()"); pg.wait_for_timeout(400)
            f1 = pg.evaluate(fitc)
            rec(nm + ": swiped to the other show, the pair resizes to it", f1["n"] == 1 and abs(f1["car"] - f1["row"]) <= 1, f1)
        if q == "?staging": pg.screenshot(path="/tmp/rq20.png")
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d/%d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)
