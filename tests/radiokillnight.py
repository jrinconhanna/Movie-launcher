# layer: e2e
# 13 Dec 00:33 (Javier): at 🔥 −40, Kill Tony (Sleep) stays open 23:00–08:00 Madrid, when it counts nothing; outside those hours it locks like Chill. Rogan stays locked. Live unchanged.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LK = "(()=>{var r=s=>{var e=document.querySelector(s);return !!(e&&e.classList.contains('rllk'))};return {rogan:r('#rdf .rhslot[data-show=rogan]'),kill:r('#rdf .rhslot[data-show=killtony]'),fire:document.querySelector('#rdf .rhfire').textContent}})()"
def at(pg, iso):
    pg.clock.set_fixed_time(iso); pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0}))"); pg.reload(); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    return pg.evaluate(LK)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    seed = {"pts": {"phone": {"2026-12-13": {"g": 0, "f": 2700}}}}
    pg, errs = K.go(b, "?staging", seed=seed, fresh=True)
    n = at(pg, "2026-12-13T00:30:00Z")
    rec("N1 [staging] 01:30 Madrid, locked: Kill Tony open, Rogan locked", n["rogan"] and not n["kill"], n)
    d = at(pg, "2026-12-13T11:00:00Z")
    rec("N2 [staging] 12:00 Madrid, locked: Kill Tony locks like Chill", d["rogan"] and d["kill"], d)
    rec("N3 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=seed, fresh=True)
    l = at(pg, "2026-12-13T00:30:00Z")
    rec("N4 [live] since 13 Dec 01:1x: Kill Tony open at night, Rogan locked", not l["kill"] and l["rogan"], l)
    pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
