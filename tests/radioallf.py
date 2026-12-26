# layer: e2e
# Radio All filter, piece 1 (staging 13 Dec, Javier, Radio All filter mockup v1.1 option 2): on a show's All, a filter icon
# beside search: All / Unplayed. Unplayed hides played episodes, the All count follows it, the icon turns white, and the
# choice is remembered on this device. Live keeps All with no icon until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ROWS = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)"
SEED = {"played": {"killtony-0": {"on": True, "at": 9}}}
def open_all(pg):
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=SEED); pg.wait_for_timeout(800)
    open_all(pg)
    rec("A1 [staging] All: filter icon beside search, off; all 3 episodes; All 3", pg.evaluate("!!document.querySelector('#rdf .rfaf') && !document.querySelector('#rdf .rfaf').classList.contains('on')") and pg.evaluate(ROWS) == ["killtony-0", "killtony-1", "killtony-2"] and pg.evaluate("document.querySelector('#rdf .rfall').textContent") == "All 3", pg.evaluate(ROWS))
    pg.evaluate("document.querySelector('#rdf .rfaf').click()"); pg.wait_for_timeout(200)
    m = pg.evaluate("[...document.querySelectorAll('#rdf .rfafm button')].map(b=>b.textContent+'|'+b.getAttribute('aria-checked'))")
    rec("A2 [staging] tap it: All 3 (ticked) / Unplayed 2 / Starred 0 / History (25 Dec)", m == ["All 3|true", "Unplayed 2|false", "Starred 0|false", "History 1|false"], m)
    st = pg.evaluate("(()=>{var m=document.querySelector('#rdf .rfafm'),b=m.querySelector('button'),c=getComputedStyle(m),d=getComputedStyle(b),e=getComputedStyle(b.querySelector('span'));return [c.backgroundColor,c.borderRadius,d.fontSize,e.fontSize,e.fontWeight,b.getBoundingClientRect().height>=44]})()")
    rec("A2b [staging] popup looks like This week (13 Dec 12:06): #1c1c20, 14px corners, 15px rows, counts semibold, 44px rows", st == ["rgb(28, 28, 32)", "14px", "15px", "15px", "600", True], st)
    pg.evaluate("document.querySelector('#rdf .rfafm [data-af=unplayed]').click()"); pg.wait_for_timeout(200)
    rec("A3 [staging] Unplayed: the played one is hidden, All 2, icon white, menu closed", pg.evaluate(ROWS) == ["killtony-1", "killtony-2"] and pg.evaluate("document.querySelector('#rdf .rfall').textContent") == "All 2" and pg.evaluate("document.querySelector('#rdf .rfaf').classList.contains('on') && !document.querySelector('#rdf .rfafm')"), pg.evaluate(ROWS))
    pg.fill("#rdf .rfq-in", "episode 0"); pg.wait_for_timeout(200)
    rec("A4 [staging] search works inside the filter (the played one stays hidden)", pg.evaluate(ROWS) == [], pg.evaluate(ROWS))
    pg.fill("#rdf .rfq-in", ""); pg.wait_for_timeout(200)
    pg.evaluate("document.querySelector('#rdf .rfaf').click()"); pg.wait_for_timeout(150); pg.evaluate("document.querySelector('#rdf h1').click()"); pg.wait_for_timeout(150)
    rec("A5 [staging] tapping elsewhere closes the menu, filter unchanged", pg.evaluate("!document.querySelector('#rdf .rfafm')") and pg.evaluate(ROWS) == ["killtony-1", "killtony-2"])
    rec("A6 [staging] remembered on this device", pg.evaluate("localStorage.getItem('rfallf')") == "unplayed")
    pg.reload(); pg.wait_for_timeout(1000); open_all(pg)
    rec("A7 [staging] after a reload it's still Unplayed", pg.evaluate(ROWS) == ["killtony-1", "killtony-2"] and pg.evaluate("document.querySelector('#rdf .rfaf').classList.contains('on')"), pg.evaluate(ROWS))
    pg.evaluate("document.querySelector('#rdf .rfaf').click()"); pg.wait_for_timeout(150); pg.evaluate("document.querySelector('#rdf .rfafm [data-af=all]').click()"); pg.wait_for_timeout(200)
    rec("A8 [staging] back to All: 3 episodes, All 3, icon off", pg.evaluate(ROWS) == ["killtony-0", "killtony-1", "killtony-2"] and pg.evaluate("document.querySelector('#rdf .rfall').textContent") == "All 3" and not pg.evaluate("document.querySelector('#rdf .rfaf').classList.contains('on')"))
    rec("A9 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=SEED); pg.wait_for_timeout(800)
    pg.evaluate("localStorage.setItem('rfallf','unplayed')"); open_all(pg)
    rec("A10 [live] live since 13 Dec 12:1x: filter icon on, remembered Unplayed hides the played one", pg.evaluate("!!document.querySelector('#rdf .rfaf.on')") and pg.evaluate(ROWS) == ["killtony-1", "killtony-2"], pg.evaluate(ROWS))
    rec("A11 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
