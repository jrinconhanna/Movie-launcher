# layer: e2e
# Radio All filter, History (staging 25 Dec, Javier): the episodes I finished, last played first, each with its day; per show; leaving the show goes
# back to All. Live keeps All / Unplayed / Starred until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "HI25 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ROWS = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)"; ALL = "document.querySelector('#rdf .rfall').textContent"; ON = "document.querySelector('#rdf .rfaf').classList.contains('on')"
MENU = "[...document.querySelectorAll('#rdf .rfafm button')].map(b=>b.textContent+'|'+b.getAttribute('aria-checked'))"
def js(pg, s, w=250): pg.evaluate(s); pg.wait_for_timeout(w)
def all_(pg, sid): js(pg, f"(document.querySelector('#rdf .rhslot[data-show={sid}]')||document.querySelector('#rdf .rhcover[data-show={sid}]')).click()", 400); js(pg, "document.querySelector('#rdf .rfall').click()")
def pick(pg, v): js(pg, "document.querySelector('#rdf .rfaf').click()"); js(pg, f"document.querySelector('#rdf .rfafm [data-af={v}]').click()")
D = lambda day, h=12: int(time.mktime((2026, 12, day, h, 0, 0, 0, 0, -1)) * 1000)
S = {"star": {"rogan-2": {"on": True, "at": 9}}, "played": {"rogan-0": {"on": True, "at": D(20)}, "rogan-2": {"on": True, "at": D(24)}, "rogan-1": {"on": False, "at": D(25)}}}
SUB = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>(r.textContent.match(/✓ played[^·→]*/)||[''])[0].trim())"
BACK = "document.querySelector('#rdf .rfscroll .rfback').click()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=S); all_(pg, "rogan"); a = pg.evaluate(SUB); js(pg, "document.querySelector('#rdf .rfaf').click()")
    m = pg.evaluate(MENU); rec("H1 [staging] the menu: All 3, Unplayed 1, Starred 1, History 2", m == ["All 3|true", "Unplayed 1|false", "Starred 1|false", "History 2|false"], m)
    pg.screenshot(path="/tmp/hi1.png")
    js(pg, "document.querySelector('#rdf .rfafm [data-af=history]').click()"); s = [pg.evaluate(ROWS), pg.evaluate(ON)]
    rec("H2 [staging] History: only finished ones, last played first (un-ticked one stays out)", s == [["rogan-2", "rogan-0"], True], s)
    rec("H3 [staging] each row says when", pg.evaluate(SUB) == ["✓ played 24 Dec", "✓ played 20 Dec"], pg.evaluate(SUB))
    rec("H4 [staging] in All the rows have no day, as before", all(x in ("", "✓ played") for x in a), a); pg.screenshot(path="/tmp/hi2.png")
    pg.fill("#rdf .rfq-in", "episode 3"); pg.wait_for_timeout(200); rec("H5 [staging] search works inside History", pg.evaluate(ROWS) == ["rogan-0"], pg.evaluate(ROWS)); pg.fill("#rdf .rfq-in", "")
    pick(pg, "starred"); rec("H6 [staging] Starred still works after History", pg.evaluate(ROWS) == ["rogan-2"], pg.evaluate(ROWS)); pick(pg, "history")
    js(pg, "document.querySelector('#rdf .rfnow').click()"); js(pg, "document.querySelector('#rdf .rfall').click()"); rec("H7 [staging] Now and back: still History", pg.evaluate(ROWS) == ["rogan-2", "rogan-0"])
    js(pg, BACK, 400); all_(pg, "businesswars"); rec("H8 [staging] another show opens on All", [len(pg.evaluate(ROWS)), pg.evaluate(ON)] == [3, False])
    pick(pg, "history"); rec("H9 [staging] nothing finished there: it says so", "No finished episodes yet" in pg.evaluate("document.getElementById('rffeed').textContent"))
    js(pg, BACK, 400); all_(pg, "rogan"); rec("H10 [staging] back in Rogan: All again", len(pg.evaluate(ROWS)) == 3 and not pg.evaluate(ON))
    rec("H11 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=S); all_(pg, "rogan"); js(pg, "document.querySelector('#rdf .rfaf').click()"); n = len(pg.evaluate(MENU))
    rec("H12 [live] " + ("live has History too" if LIVE else "live unchanged: All / Unplayed / Starred"), n == (4 if LIVE else 3), pg.evaluate(MENU)); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
