# layer: e2e
# 24 Dec 09:39 (Javier): a started episode shows Movies' red bar along the bottom of its cover on Radio home (top card and rows); live follows RB24.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var RB24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
F, F2 = K.STAR[0][0], K.STAR[1][0]
SEED = {"lists": {"now": [F, F2], "back": [], "at": 5}, "p": {F: {"t": 3105, "at": 5}, "businesswars-0": {"t": 1800, "at": 5}, "rogan-0": {"t": 2, "at": 5}, "lenny-0": {"t": 900, "at": 5}}, "played": {"lenny-0": {"on": True, "at": 6}}}
J = """()=>{const o={};document.querySelectorAll('#rdf .rhhero,#rdf .rhslot').forEach(c=>{const v=c.querySelector('.rhcover,.rhpic'),b=v&&v.querySelector('.rhpb');if(!v)return;const id=c.dataset.show||(v.dataset.show),r=v.getBoundingClientRect(),q=b&&b.getBoundingClientRect(),i=b&&b.firstChild,g=b&&getComputedStyle(b);
o[id]=b?{on:!b.hidden&&q.height>0,pct:Math.round(parseFloat(i.style.width)),h:q.height,gap:Math.round(r.bottom-q.bottom),w:Math.round(r.width-q.width),red:getComputedStyle(i).backgroundColor,track:g.backgroundColor}:null});return o}"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", ON)):
        nm = (q or "live") + ": "; pg, errs = K.go(b, q, seed=SEED, top="businesswars"); pg.wait_for_timeout(800); a = pg.evaluate(J)
        if not on: rec(nm + "flag off, no bar anywhere", not any(a.values()), a); rec(nm + "no page errors", not errs, errs); pg.close(); continue
        f, w = a["founders"], a["businesswars"]
        rec(nm + "B1 started: Founders' row 94%, Business Wars on top 50%", f["on"] and f["pct"] == 94 and w["on"] and w["pct"] == 50, a)
        rec(nm + "B2 Movies' look: 4px, the same red and track, along the bottom edge of the cover", all(x["h"] == 4 and x["gap"] <= 1 and x["w"] <= 2 and x["red"] == "rgb(214, 60, 60)" and x["track"] == "rgba(255, 255, 255, 0.25)" for x in (f, w)), a)
        rec(nm + "B3 clean cover for a new episode (2 s in) and a played one", not a["rogan"]["on"] and not a["lenny"]["on"], a); pg.screenshot(path="/tmp/rb24.png"); pg.close()
        pg, errs = K.go(b, q, seed={"lists": {"now": [F], "back": [], "at": 5}}, fresh=True, top="founders"); pg.wait_for_timeout(500); a0 = pg.evaluate(J)["founders"]
        pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(2500); pg.evaluate("document.getElementById('radioAudio').currentTime=30"); pg.wait_for_timeout(1500); a1 = pg.evaluate(J)["founders"]
        rec(nm + "B4 a new episode gets its bar while it plays", not a0["on"] and a1["on"] and 50 <= a1["pct"] <= 56, [a0, a1]); pg.evaluate("document.getElementById('radioAudio').pause()"); pg.wait_for_timeout(400)
        rec(nm + "B5 no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
