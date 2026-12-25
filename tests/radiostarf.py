# layer: e2e
# Radio All filter, Starred (staging 21 Dec, Javier): the filter menu gets Starred with its count, per show, played or not; leaving the show goes
# back to All, Unplayed stays remembered as before. Live keeps All / Unplayed until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "SL21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ROWS = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)"; ALL = "document.querySelector('#rdf .rfall').textContent"; ON = "document.querySelector('#rdf .rfaf').classList.contains('on')"
MENU = "[...document.querySelectorAll('#rdf .rfafm button')].map(b=>b.textContent+'|'+b.getAttribute('aria-checked'))"
def js(pg, s, w=250): pg.evaluate(s); pg.wait_for_timeout(w)
def all_(pg, sid): js(pg, f"(document.querySelector('#rdf .rhslot[data-show={sid}]')||document.querySelector('#rdf .rhcover[data-show={sid}]')).click()", 400); js(pg, "document.querySelector('#rdf .rfall').click()")
def pick(pg, v): js(pg, "document.querySelector('#rdf .rfaf').click()"); js(pg, f"document.querySelector('#rdf .rfafm [data-af={v}]').click()")
S = {"star": {"rogan-0": {"on": True, "at": 9}, "rogan-2": {"on": True, "at": 9}, "rogan-1": {"on": False, "at": 9}}, "played": {"rogan-0": {"on": True, "at": 9}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=S); all_(pg, "rogan"); js(pg, "document.querySelector('#rdf .rfaf').click()")
    m = pg.evaluate(MENU); rec("S1 [staging] the menu: All 3, Unplayed 2, Starred 2", m == ["All 3|true", "Unplayed 2|false", "Starred 2|false"] + (["History 1|false"] if len(m) == 4 else []), m)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "7.png")
    js(pg, "document.querySelector('#rdf .rfafm [data-af=starred]').click()"); s = [pg.evaluate(ROWS), pg.evaluate(ALL), pg.evaluate(ON)]
    rec("S2 [staging] Starred: only my stars, played or not; All 2; icon white", s == [["rogan-0", "rogan-2"], "All 2", True], s)
    pg.fill("#rdf .rfq-in", "episode 3"); pg.wait_for_timeout(200); rec("S3 [staging] search works inside Starred", pg.evaluate(ROWS) == ["rogan-0"], pg.evaluate(ROWS)); pg.fill("#rdf .rfq-in", "")
    js(pg, "document.querySelector('#rdf .rfnow').click()"); js(pg, "document.querySelector('#rdf .rfall').click()"); rec("S4 [staging] Now and back: still Starred", len(pg.evaluate(ROWS)) == 2)
    js(pg, "document.querySelector('#rdf .rfscroll .rfback').click()", 400); all_(pg, "businesswars"); rec("S5 [staging] another show opens on All", [len(pg.evaluate(ROWS)), pg.evaluate(ON)] == [3, False])
    pick(pg, "starred"); rec("S6 [staging] none starred there: it says so", "No starred episodes yet" in pg.evaluate("document.getElementById('rffeed').textContent"))
    js(pg, "document.querySelector('#rdf .rfscroll .rfback').click()", 400); all_(pg, "rogan"); rec("S7 [staging] back in Rogan: All again", len(pg.evaluate(ROWS)) == 3)
    pick(pg, "unplayed"); js(pg, "document.querySelector('#rdf .rfscroll .rfback').click()", 400); all_(pg, "businesswars"); rec("S8 [staging] Unplayed stays remembered across shows", pg.evaluate(ON))
    rec("S9 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=S); all_(pg, "rogan"); js(pg, "document.querySelector('#rdf .rfaf').click()")
    rec("S10 [live] " + ("live has Starred too" if LIVE else "live unchanged: All / Unplayed"), len(pg.evaluate(MENU)) in ((3, 4) if LIVE else (2,)), pg.evaluate(MENU)); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
