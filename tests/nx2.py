# layer: e2e
# V3-Fix2 item 11 piece 2 (staging 9 Dec, Javier): one backlog on Next: no Icebox, every waiting row shows, BACKLOG counts them all;
# adding stays capped at 10 waiting per kind. Live since 9 Dec 13:1x.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
CHK = """(()=>{var L=document.querySelector('.p2list'),w=[].slice.call(L.querySelectorAll('.p2n:not(.live)')),b=L.querySelector('.p2sep.bkh .bkc');
 return {waiting:w.length,shown:w.filter(function(x){return getComputedStyle(x).display!=='none'}).length,ice:!!L.querySelector('.p2sep.ice'),n:b?+b.textContent:null}})()"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg, errs = K.open_next(b, q); c = pg.evaluate(CHK)
        if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
            rec("I1 [staging] no Icebox; all waiting rows show", not c["ice"] and c["shown"] == c["waiting"] and c["waiting"] > 5, c)
            rec("I2 [staging] BACKLOG counts every waiting row", c["n"] == c["waiting"], c)
        else:
            rec("I3 [live] unchanged: the Icebox is there and hides rows after 5", c["ice"] and c["shown"] == 5, c)
        rec(f"I4 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
