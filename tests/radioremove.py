# layer: e2e
# Radio (staging 21 Dec, Javier, mockup "Clear Now Listening" v1.3): tap a title in Now or Backlog, Remove under the description takes that
# one episode out: back to All, place kept, not marked played; if it was playing it stops. Not in All. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "RM21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
A, B, C, D = (K.STAR[i][0] for i in range(4))
Q = "(()=>{var q=s=>[...document.querySelectorAll('#rdf .rfrow[data-where='+s+']')].map(r=>r.dataset.id);return [q('now'),q('back')]})()"
def founders(pg): pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
def op(pg, i): pg.locator(f"#rdf .rfrow[data-id='{i}'] .rftt").click(); pg.wait_for_timeout(300)
SEED = {"lists": {"now": [A, B], "back": [C, D], "at": 5}, "p": {B: {"t": 20, "at": 6}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=SEED, top="founders"); founders(pg)
    rec("M1 [staging] no Remove until a title is opened", pg.locator("#rdf .rfrm").count() == 0)
    op(pg, B); rec("M2 [staging] opened: one Remove, under the description", pg.locator("#rdf .rfrm").count() == 1 and pg.evaluate("(()=>{var b=document.querySelector('.rfrm').parentNode,d=b.previousElementSibling;return b.getBoundingClientRect().top>=d.getBoundingClientRect().bottom-1&&/About/.test(d.textContent)})()"))
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "4.png")
    pg.locator(f"#rdf .rfrow[data-id='{B}'] .rfplay").click(); pg.wait_for_timeout(2000)
    pg.locator("#rdf .rfrm").click(); pg.wait_for_timeout(2500); q = pg.evaluate(Q); W = K.ST["s"]
    rec("M3 [staging] Remove takes only that one out, no question; saved; it was playing: stops, place kept, not played", q == [[A], [C, D]] and W["lists"]["now"] == [A] and W["p"][B]["t"] >= 5 and not W["played"].get(B, {}).get("on") and pg.evaluate("document.getElementById('radioAudio').paused"), [q, W["p"]])
    op(pg, C); pg.locator("#rdf .rfrm").click(); pg.wait_for_timeout(400); rec("M4 [staging] works in Backlog too", pg.evaluate(Q) == [[A], [D]], pg.evaluate(Q))
    pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(300); op(pg, B); rec("M5 [staging] in All: it can be added again, says where I stopped, and has no Remove", pg.locator("#rdf .rfrm").count() == 0 and pg.locator(f"#rffeed .rfrow[data-id='{B}'] .rfq").count() == 1 and "resume at" in pg.locator(f"#rffeed .rfrow[data-id='{B}']").inner_text())
    rec("M6 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=SEED, top="founders"); founders(pg); op(pg, B); rec("M7 [live] " + ("live has Remove too" if LIVE else "live unchanged: no Remove until the go"), (pg.locator("#rdf .rfrm").count() == 1) == LIVE); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
