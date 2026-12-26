# layer: e2e
# Radio All (staging 22 Dec, Javier, mockup "Radio All arrow" v1.0 option 1): the → is a plain grey arrow, no circle, same 40×36 tap area; it still adds to Backlog.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "AR22 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
Q = "(()=>{var b=document.querySelector('#rffeed .rfq'),c=getComputedStyle(b),r=b.getBoundingClientRect();return [c.color,c.borderTopStyle,Math.round(r.width),Math.round(r.height)]})()"
def all_(pg): pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400); pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [], "back": [], "at": 5}}, top="founders"); all_(pg); s = pg.evaluate(Q)
    rec("A1 [staging] grey arrow, no circle, 40×36", s == ["rgb(138, 138, 143)", "none", 40, 36], s)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "12.png")
    i = pg.evaluate("document.querySelector('#rffeed .rfrow').dataset.id"); pg.locator("#rffeed .rfq").first.click(); pg.wait_for_timeout(2500)
    rec("A2 [staging] it still adds to Backlog", i in K.ST["s"]["lists"]["back"], K.ST["s"]["lists"])
    rec("A3 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed={"lists": {"now": [], "back": [], "at": 5}}, top="founders"); all_(pg); s = pg.evaluate(Q)
    rec("A4 [live] " + ("grey too" if LIVE else "unchanged: yellow circle"), (s[:2] == ["rgb(138, 138, 143)", "none"]) == LIVE, s); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
