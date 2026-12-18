# layer: e2e
# 18 Dec (Javier, V5-F Fix 1 + Usable Fix 1): a Kill Tony (Sleep) episode started 23:00–08:00 counts nothing and never locks
# until it is paused or ends, even past 08:00 (SN18); the 🔥 This week popup shows a play log (PL18). Live unchanged until the go.
import os, sys, time, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
F = "(()=>{var s=JSON.parse(localStorage.getItem('radiost')||'{}').pts||{},n=0;Object.keys(s).forEach(d=>Object.keys(s[d]).forEach(k=>n+=s[d][k].f||0));return n})()"
A = "document.getElementById('radioAudio')"
TODAY = datetime.datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
def start(b, q, seed=None):
    pg, errs = K.go(b, q, seed=seed, fresh=True); pg.wait_for_timeout(500)
    pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0}));localStorage.removeItem('rdplaylog')")
    pg.add_init_script("window.__fakeHour=7"); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=killtony] .rhslt')||document.querySelector('#rdf .rhcover[data-show=killtony]')).click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("window.__fakeHour=7;document.querySelector('#rffeed .rfrow[data-id=\"killtony-0\"] .rfplay').click()"); pg.wait_for_timeout(2500)
    return pg, errs
def flush(pg): pg.evaluate(A + ".pause()"); pg.wait_for_timeout(400)
LOCK = {"pts": {"phone": {TODAY: {"g": 0, "f": 2700}}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for lab, q in (("staging", "?staging"), ("live", "")):
        # counting: started 07:xx, still playing at 09:00, then paused and played again
        pg, errs = start(b, q); pg.evaluate("window.__fakeHour=9"); pg.wait_for_timeout(4000); flush(pg); f1 = pg.evaluate(F)
        pg.evaluate(A + ".play()"); pg.wait_for_timeout(4000); flush(pg); f2 = pg.evaluate(F)
        if lab == "staging":
            rec("S1 [staging] started 07:xx, still playing at 09:00: no fun seconds", f1 == 0, f1)
            rec("S2 [staging] paused, played again at 09:00: counts as fun", f2 >= 3, f2)
            pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
            pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(400)
            L = pg.evaluate("(()=>{var p=document.querySelector('#rhweek .pl18');if(!p)return null;return {dev:[...p.querySelectorAll('.pl18d span')].map(e=>e.textContent),rows:[...p.querySelectorAll('.pl18r')].map(e=>[e.dataset.k,e.textContent])}})()")
            rec("L1 [staging] 🔥 popup shows the play log", L is not None, L)
            rec("L2 [staging] a free night row and a Chill row for Kill Tony", bool(L) and any(k == 'n' and 'Kill Tony' in t and 'night, free' in t for k, t in L['rows']) and any(k == 'f' and 'Kill Tony' in t and 'Chill' in t for k, t in L['rows']), L)
            rec("L3 [staging] per-device row: This device first", bool(L) and L['dev'][:1] == ['This device'], L)
        else:
            rec("S3 [live] unchanged: past 08:00 without a pause counts as fun", f1 >= 3, f1)
            pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
            pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(400)
            rec("L4 [live] no play log in the popup yet", pg.evaluate("!!document.querySelector('#rhweek') && !document.querySelector('#rhweek .pl18')"))
        rec(f"E1 [{lab}] no page errors", not errs, errs); pg.close()
        # lock: 🔥 already at −45; started 07:xx, it keeps playing past 08:00 until paused
        pg, errs = start(b, q, seed=LOCK); pg.evaluate("window.__fakeHour=9"); pg.wait_for_timeout(4000); on = pg.evaluate("!" + A + ".paused")
        if lab == "staging":
            rec("K1 [staging] locked, started 07:xx: still playing at 09:00", on, on)
            flush(pg); pg.evaluate(A + ".play()"); pg.wait_for_timeout(1500)
            rec("K2 [staging] paused and played again at 09:00: locked like Chill", pg.evaluate(A + ".paused"))
        else:
            rec("K3 [live] unchanged: locked at 09:00 stops it", not on, on)
        rec(f"E2 [{lab}] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
