# layer: e2e
# Radio All, rows already listed (staging 13 Dec 22:40, Javier, "Radio All in-list rows mockup v1.1" option 2): on a show's
# All, an episode already in Now or Backlog has no → button (an empty spot of the same width keeps titles lined up) and
# keeps its "· in Now" / "· in Backlog" text; the others keep the →. Live: every row keeps the → until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"killtony": {"now": ["killtony-0"], "back": ["killtony-1"], "at": 5}}}
ROWS = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>[r.dataset.id,!!r.querySelector('.rfq'),!!r.querySelector('.rfqx'),r.querySelector('.rftt div:last-child').textContent.includes(' · in ')?r.querySelector('.rftt div:last-child').textContent.split(' · in ')[1]:''])"
X = "[...document.querySelectorAll('#rffeed .rfrow')].map(r=>Math.round(r.querySelector('.rftt').getBoundingClientRect().right))"
def open_all(pg):
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=SEED); pg.wait_for_timeout(800); open_all(pg)
    r = pg.evaluate(ROWS)
    rec("I1 [staging] in Now: no →, empty spot, text says Now", r[0] == ["killtony-0", False, True, "Now"], r[0])
    rec("I2 [staging] in Backlog: no →, empty spot, text says Backlog", r[1] == ["killtony-1", False, True, "Backlog"], r[1])
    rec("I3 [staging] not listed: keeps the amber →", r[2] == ["killtony-2", True, False, ""], r[2])
    x = pg.evaluate(X); rec("I4 [staging] titles stay lined up (same right edge on every row)", len(set(x)) == 1, x)
    pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=killtony-2] .rfq').click()"); pg.wait_for_timeout(400)
    r = pg.evaluate(ROWS)
    rec("I5 [staging] tapping → on the last one: it goes to Backlog and its → goes away", r[2] == ["killtony-2", False, True, "Backlog"], r[2])
    rec("I6 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=SEED); pg.wait_for_timeout(800); open_all(pg)
    r = pg.evaluate(ROWS)
    rec("I7 [live] live since 13 Dec 22:59: listed rows have no →, the last one keeps it", [x[1] for x in r] == [False, False, True] and [x[2] for x in r] == [True, True, False], r)
    rec("I8 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
