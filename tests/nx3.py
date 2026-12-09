# layer: e2e
# V3-Fix2 item 11 piece 3 (staging 9 Dec, Javier): one Watching slot per kind for everyone (Docs and Series were 2). The 2nd item stays
# second in its list, so it is now the top of that kind's backlog; no sideways 2nd slot or dots on Watching. Live since 9 Dec 13:1x.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
NX = """(()=>{var L=document.querySelector('.p2list'),lv=L.querySelectorAll('.p2n.live'),w=L.querySelector('.p2n:not(.live)');return {live:lv.length,first:w?w.dataset.id:null}})()"""
WA = """(()=>{return {dots:document.querySelectorAll('.p2dots').length,pages:document.querySelectorAll('.p2list .p2pg').length,car:!!document.querySelector('.nwcar')}})()"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("javier", "chrissi"):
            for chip, second in (("Docs", K.D[1]), ("Series", None)):
                pg, errs = K.open_next(b, q, who, chip); c = pg.evaluate(NX)
                lst = K.LISTS[who]["lists"]["Docu-series" if chip == "Docs" else "Series"]
                if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
                    rec(f"S1 [{lab}] {who} {chip}: one Now watching row; the 2nd item tops the backlog", c["live"] == 1 and c["first"] == lst[1], c)
                else:
                    rec(f"S2 [{lab}] {who} {chip}: live unchanged (2 on Watching)", c["live"] == 2, c)
                rec(f"S3 [{lab}] {who} {chip}: no page errors", not errs, errs); pg.close()
            pg, errs = K.open_next(b, q, who, None); pg.evaluate("()=>{var b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&/^Watching\\d*$/.test(x.textContent.trim()))[0];if(b)b.click();}"); pg.wait_for_timeout(1200)
            w = pg.evaluate(WA)
            if True: rec(f"S4 [{lab}] {who}: Watching has no sideways 2nd slot (no dots, no pages)", w["dots"] == 0 and w["pages"] == 0 and not w["car"], w)
            pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
