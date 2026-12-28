# layer: e2e
# 24 Dec 09:44 (Javier): the 🔥 This week popup has a "Tech videos" line: the TOC minutes that count towards 🔥 (1 a minute); live follows TV22.
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
ON = "var TV22 = true" in open(os.path.join(K.ROOT, "index.html")).read(); TO = "var TO24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); OT = "var OT24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
W = "(()=>{var p=document.getElementById('rhweek');return p?[...p.querySelectorAll('.ptr')].map(r=>r.querySelector('span').textContent+' '+r.querySelector('em').textContent):null})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", ON)):
        nm = (q or "live") + ": "; pg, errs = K.go(b, q, seed={"pts": {"mac": {datetime.date.today().isoformat(): {"g": 600, "f": 300, "gf": 0, "tv": 720}}}}, line0=True); pg.wait_for_timeout(700)
        fire = pg.evaluate("document.querySelector('#rdf .rhfire').textContent.trim()"); pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300); w = pg.evaluate(W)
        rec(nm + ("Tech videos 12 min, " + ("in the one Tech row (OT24)" if q or OT else "first" if q or TO else "after Tech (until TO24 goes live)") if on else "flag off, no Tech videos line"), w == ((["Tech 10 min"] if q or OC else ["Tech 22 min"] if q or OT else ["Tech videos 12 min", "Tech 10 min"] if q or TO else ["Tech 10 min", "Tech videos 12 min"]) + ["Tech-Chill 0 min", "Chill 5 min"] if on else ["Tech 10 min", "Tech-Chill 0 min", "Chill 5 min"]), w)
        rec(nm + "🔥 = 2 x 10 - 5" + (" + 12" if on else ""), fire.endswith(" 27" if on else " 15"), fire)
        if on: pg.screenshot(path="/tmp/tl24.png", clip={"x": 0, "y": 0, "width": 390, "height": 330})
        rec(nm + "no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
