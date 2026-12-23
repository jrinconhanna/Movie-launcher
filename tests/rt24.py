# layer: e2e
# 24 Dec 00:38 (Javier): the page saves Founders' seconds on their own (fo, a part of g), Lenny's only as g; live follows RT24.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var RT24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"lists": {"now": [K.STAR[1][0]], "back": [], "at": 5}}
PTS = "(()=>{const s=JSON.parse(localStorage.getItem('radiost')||'{}'),o={g:0,fo:0};Object.values(s.pts||{}).forEach(d=>Object.values(d).forEach(x=>{o.g+=x.g||0;o.fo+=x.fo||0}));return o})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", ON)):
        for sid in ("founders", "lenny"):
            nm = (q or "live") + " " + sid; pg, errs = K.go(b, q, seed=SEED, fresh=True, top=sid); pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(5000); pg.evaluate("document.getElementById('radioAudio').pause()"); pg.wait_for_timeout(900)
            r = pg.evaluate(PTS); rec(nm + ": Tech seconds counted", r["g"] >= 2, r)
            rec(nm + ": " + ("saved on their own too" if on and sid == "founders" else "no Founders seconds"), r["fo"] == r["g"] if on and sid == "founders" else r["fo"] == 0, r); rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
