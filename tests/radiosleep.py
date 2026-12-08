# layer: e2e
# 8 Dec (Javier 13:14): Kill Tony is for falling asleep, so a Sleep show played 23:00–08:00 (Madrid) counts nothing:
# no fun minutes, no fire taken. At other hours it is fun, as before. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
F = "(()=>{var s=JSON.parse(localStorage.getItem('radiost')||'{}').pts||{},n=0;Object.keys(s).forEach(d=>Object.keys(s[d]).forEach(k=>n+=s[d][k].f||0));return n})()"
A = "document.getElementById('radioAudio')"
def listen(pg, hour, secs=4):
    pg.evaluate("window.__fakeHour=%d" % hour); pg.evaluate(A + ".play()"); pg.wait_for_timeout(secs * 1000); pg.evaluate(A + ".pause()"); pg.wait_for_timeout(300)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for lab, q in (("staging", "?staging"), ("live", "")):
        pg, errs = K.go(b, q, seed=K.SEED, fresh=True); pg.wait_for_timeout(500)
        pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=killtony] .rhslt')||document.querySelector('#rdf .rhcover[data-show=killtony]')).click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
        pg.evaluate("window.__fakeHour=2;document.querySelector('#rffeed .rfrow[data-id=\"killtony-0\"] .rfplay').click()"); pg.wait_for_timeout(2500); pg.evaluate(A + ".pause()")
        f0 = pg.evaluate(F); listen(pg, 2); f1 = pg.evaluate(F); listen(pg, 14); f2 = pg.evaluate(F)
        if lab == "staging":
            rec("K1 [staging] Kill Tony at 02:00: no fun seconds counted", f1 == f0 == 0, [f0, f1])
            rec("K2 [staging] Kill Tony at 14:00: counts as fun, as before", f2 - f1 >= 3, [f1, f2])
        else:
            rec("K3 [live] live since 8 Dec 21:55 (Javier’s go): Kill Tony at 02:00 counts as sleep, no fun seconds", f1 == f0 == 0, [f0, f1])
        rec(f"K4 [{lab}] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
