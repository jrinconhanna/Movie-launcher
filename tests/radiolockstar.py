# layer: e2e
# Radio lock with stars (staging 21 Dec 22:23, Javier's bug): at 🔥 −40, a tap on a swipe row (finger down → the redraw waits until the swipe
# settles) kept the star but lost the 🔒 on Rogan, and ▶ then moved him to the top. The lock marks must survive that late redraw.
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
day = datetime.date.today().isoformat(); SEED = {"pts": {"other": {day: {"g": 0, "f": 2700}}}}
LK = "[...document.querySelectorAll('#rdf .rhslot.rllk,#rdf .rhhero.rllk')].map(e=>e.dataset.show||e.querySelector('.rhcover').dataset.show).sort()"; TOP = "document.querySelector('#rdf .rhhero:not(.off) .rhcover').dataset.show"
def finger(pg, sel):  # like an iPhone tap: finger down on the row, up, then the click
    pg.evaluate("s=>{var e=document.querySelector(s),g=e.closest('.rhpg');g.dispatchEvent(new Event('touchstart',{bubbles:true}));g.dispatchEvent(new Event('touchend',{bubbles:true}));e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,detail:1}))}", sel); pg.wait_for_timeout(700)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=SEED, top="businesswars")
    # a device's 🔥 starting line is set once, on its first visit; give this one an old one, like Javier's phone
    pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-08',g:0,f:0,gf:0}))"); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(!o||o.hidden)document.querySelector('.nowlbl .rdc').click()})()")
    try: pg.wait_for_selector("#rdf .rhslot.rllk", timeout=8000)
    except Exception: pass
    l0 = pg.evaluate(LK)
    rec("K1 [staging] at −40 Rogan is locked", "rogan" in l0 and "founders" not in l0, l0)
    F = "#rdf .rhslot[data-show=founders] "; finger(pg, F + ".rhslt"); rec("K2 [staging] open a Tech row with a finger: Rogan stays locked", pg.locator(F + ".rhstar").count() == 1 and pg.evaluate(LK) == l0, pg.evaluate(LK))
    finger(pg, F + ".rhstar"); rec("K3 [staging] star it: ★ shows, Rogan stays locked", pg.locator(F + ".rfstm").count() == 1 and pg.evaluate(LK) == l0, pg.evaluate(LK))
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]').classList.remove('rllk')"); pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan] .rhsp').dispatchEvent(new MouseEvent('click',{bubbles:true,detail:1}))"); pg.wait_for_timeout(700)
    rec("K4 [staging] ▶ on a locked show never moves it to the top", pg.evaluate(TOP) == "businesswars" and "rogan" in pg.evaluate(LK), pg.evaluate(TOP))
    rec("K5 [staging] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
