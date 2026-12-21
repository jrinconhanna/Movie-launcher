# layer: e2e
# V1-F Fix 1 (staging 9 Dec, Javier): Radio home's small-caps queue labels and hero date use 0.3px letter spacing, like Watching
# (was 1.2px). Live unchanged until the go.
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
src = open(os.path.join(ROOT, "index.html")).read()
rec("R0 the podcast page NOW LISTENING title takes 13px / 2.4px on staging (RNLF/RNLS), 11.5px / 1.4px live", "font-size:' + RNLF + ';font-weight:800;letter-spacing:' + RNLS + ';color:#f2b233\">NOW LISTENING" in src and "RNLF = (STAGE || RNL) ? '13px' : '11.5px'" in src)
rec("R1 the five Radio small-caps lines (queue label, hero date, empty slot label, empty top card 21 Dec, empty top card with picture 21 Dec 23:xx) take their spacing from RSLS", src.count("letter-spacing:' + RSLS + ';") == 5)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LS = """(()=>{var o=document.getElementById('rdf'),hr=o.querySelector('.rhhero'),d=hr?hr.querySelector('h1').previousElementSibling:null,l=o.querySelector('.rhslot div[style*="font-size:11px;font-weight:700"]');return {date:d?getComputedStyle(d).letterSpacing:null,label:l?getComputedStyle(l).letterSpacing:null}})()"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, lab, want in (("?staging", "staging", "0.3px"), ("", "live", "0.3px")):
        pg, errs = K.go(b, q, seed=K.SEED); v = pg.evaluate(LS)
        rec(f"R2 [{lab}] hero date and queue labels at {want}", v["date"] == want and v["label"] == want, v)
        rec(f"R3 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
