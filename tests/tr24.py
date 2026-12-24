# layer: e2e
# 24 Dec 09:28 (Javier's go): Radio's swipe rows work like the top card: nothing in the layout changes during a swipe, each card keeps its size,
# the rows below follow the finger on screen, Lenny's glow is on his row. Chrome can't show the iPhone spring-back: proven on his iPhone only.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var TR24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}, "rogan": {"now": ["rogan-0"], "back": [], "at": 5}, "killtony": {"now": ["killtony-0"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}
M = """()=>{const s=document.querySelector('#rdf .rfscroll'),r=e=>e.getBoundingClientRect(),C=[...s.querySelectorAll('.rhrcar')];
return {layout:[s.scrollHeight,s.scrollWidth].concat(C.map(c=>{const g=c.querySelector('.rhpg');return [c.offsetTop,c.offsetHeight,g.offsetHeight,g.scrollWidth,g.scrollHeight].join('/')})).join(),
rows:C.map(c=>{const g=c.querySelector('.rhpg'),k=[...g.children],n=Math.round(g.scrollLeft/g.clientWidth);return {x:Math.round(g.scrollLeft),show:k[n].dataset.show,top:r(k[n]).top,bottom:r(k[n]).bottom,left:Math.round(r(k[n]).left),w:k[n].offsetWidth,h:k.map(e=>e.offsetHeight),glow:k.map(e=>getComputedStyle(e).boxShadow)}}),layers:s.querySelectorAll('.lt24g').length}}"""
near = lambda a, b: abs(a - b) <= 1
def gaps(m): return [round(m["rows"][i + 1]["top"] - m["rows"][i]["bottom"], 1) for i in range(len(m["rows"]) - 1)]
def finger(pg, i, a, z, shot=None):
    cd = pg.context.new_cdp_session(pg); L = set()
    y = pg.evaluate("(i)=>document.querySelectorAll('#rdf .rhrcar')[i].querySelector('.rhslot').getBoundingClientRect().top+45", i)
    cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a, "y": y}]})
    for k in range(1, 13):
        cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a + (z - a) * k / 12, "y": y}]}); pg.wait_for_timeout(16); L.add(pg.evaluate(M)["layout"])
        if k == 7 and shot: pg.screenshot(path=shot)
    cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    for k in range(8): pg.wait_for_timeout(100); L.add(pg.evaluate(M)["layout"])
    return L, pg.evaluate(M)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q in ["?staging"] + ([""] if ON else []):
        nm = (q or "live") + ": "; pg, errs = K.go(b, q, seed=SEED, top="businesswars"); pg.wait_for_timeout(600)
        pg.evaluate("()=>{const e=document.querySelectorAll('#rdf .rhrcar')[1];if(e)e.querySelectorAll('.rhslt')[1].textContent='A very long title that needs two whole lines on an iPhone screen for sure'}")
        pg.locator("#rdf .rhslot[data-show=lenny] .rhslt").click(); pg.wait_for_timeout(700)
        pg.evaluate("()=>{const e=document.querySelectorAll('#rdf .rhrcar')[1];if(e)e.querySelectorAll('.rhslt')[1].textContent='A very long title that needs two whole lines on an iPhone screen for sure';document.querySelectorAll('#rdf .rhpg').forEach(g=>g.dispatchEvent(new Event('scroll')))}"); pg.wait_for_timeout(300)
        a = pg.evaluate(M); pg.screenshot(path="/tmp/tr1.png"); t = a["rows"][0]
        rec(nm + "T1 two swipe rows; Lenny's is open and much taller than Founders'", len(a["rows"]) == 2 and t["show"] == "lenny" and t["h"][0] - t["h"][1] > 20 and t["left"] == 14 and t["w"] == 362, a)
        rec(nm + "T2 Lenny's glow is on his row, no extra layer", "24px 2px" in t["glow"][0] and t["glow"][1] == "none" and a["layers"] == 0, a)
        rec(nm + "T3 8px between the rows", all(near(g, 8) for g in gaps(a)), gaps(a))
        L, l = finger(pg, 0, 330, 60, "/tmp/tr2.png"); pg.screenshot(path="/tmp/tr3.png")
        rec(nm + "T4 a finger swipe reaches Founders, the row below moves up with it", l["rows"][0]["show"] == "founders" and l["rows"][0]["left"] == 14 and all(near(g, 8) for g in gaps(l)), [l, gaps(l)])
        rec(nm + "T5 nothing in the layout changes during the swipe", L == {a["layout"]}, [a["layout"], L])
        L, r2 = finger(pg, 1, 330, 60)
        rec(nm + "T6 the second row swipes too, still 8px, nothing resized", r2["rows"][1]["show"] == "killtony" and all(near(g, 8) for g in gaps(r2)) and L == {a["layout"]}, [r2, L])
        L, r = finger(pg, 0, 60, 330)
        rec(nm + "T7 back to Lenny with both moved: right place, nothing resized", r["rows"][0]["show"] == "lenny" and near(r["rows"][0]["top"], t["top"]) and all(near(g, 8) for g in gaps(r)) and L == {a["layout"]}, [r, L])
        hit = pg.evaluate("()=>{const C=document.querySelectorAll('#rdf .rhrcar'),o=[];C.forEach(c=>{const g=c.querySelector('.rhpg'),k=g.children[Math.round(g.scrollLeft/g.clientWidth)],b=k.getBoundingClientRect();[b.top+4,b.bottom-4].forEach(y=>{const e=document.elementFromPoint(b.left+150,y);o.push(!!e&&k.contains(e))})});return o}")
        rec(nm + "T8 every row gets its own taps, top and bottom edge", all(hit), hit); rec(nm + "T9 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
