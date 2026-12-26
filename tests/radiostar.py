# layer: e2e
# Radio stars (staging 21 Dec, Javier, mockup "Clear Now Listening" v1.10 look 5): open a row: ☆ and ✕ under the description (only ☆ in All);
# a star shows as a bright ★ before the date, also on played rows; it moves nothing, survives Clear and Remove, is saved on Whatbox and per show.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "ST21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
A, B, C, D = (K.STAR[i][0] for i in range(4))
Q = "(()=>{var q=s=>[...document.querySelectorAll('#rdf .rfrow[data-where='+s+']')].map(r=>r.dataset.id);return [q('now'),q('back')]})()"
MK = "[...document.querySelectorAll('#rdf .rfstm')].map(x=>x.closest('.rfrow').dataset.id)"
def founders(pg): pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
def op(pg, i): pg.locator(f"#rdf .rfrow[data-id='{i}'] .rftt").click(); pg.wait_for_timeout(300)
SEED = {"lists": {"now": [A, B], "back": [C, D], "at": 5}, "played": {A: {"on": True, "at": 6}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=SEED, top="founders"); founders(pg)
    rec("T1 [staging] closed rows: no star, no marks", pg.locator("#rdf .rfstar").count() == 0 and pg.evaluate(MK) == [])
    op(pg, A); g = pg.evaluate("(()=>{var r=e=>e.getBoundingClientRect(),s=r(document.querySelector('.rfstar')),x=r(document.querySelector('.rfx')),i=r(document.querySelector('.rfstar svg')),t=r(document.querySelector('.rfrow .rftt'));return {side:x.left-s.right,row:s.top===x.top,w:s.width,h:s.height,left:Math.abs(i.left-t.left)}})()")
    rec("T2 [staging] opened: ☆ and ✕ side by side under the description, 36×44, lined up with the text; no Remove pill", g["side"] == 0 and g["row"] and g["w"] == 36 and g["h"] == 44 and g["left"] <= 1.5 and pg.locator("#rdf .rfrm:not(.rfx)").count() == 0, g)
    pg.locator("#rdf .rfstar").click(); pg.wait_for_timeout(2500)
    o = pg.evaluate("(()=>{var r=document.querySelector('.rfrow.rfpl'),n=e=>{var v=1;while(e&&e!==r.parentNode){v*=+getComputedStyle(e).opacity;e=e.parentNode}return v};return [n(r.querySelector('.rfstm')),n(r.querySelector('.rfstar')),n(r.querySelector('.rftt div')),n(r.querySelector('.rfplay')),r.querySelector('.rfstar').getAttribute('aria-pressed')]})()")
    rec("T3 [staging] starred a played one: ★ in its row and the button full bright, the rest still faded", pg.evaluate(MK) == [A] and o == [1, 1, 0.5, 0.5, "true"], o)
    rec("T4 [staging] saved on Whatbox; nothing moved", K.ST["s"]["star"].get(A, {}).get("on") is True and pg.evaluate(Q) == [[A, B], [C, D]], K.ST["s"]["star"])
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "6.png")
    op(pg, C); pg.locator("#rdf .rfstar").click(); pg.wait_for_timeout(300); pg.locator("#rdf .rfx").click(); pg.wait_for_timeout(300); rec("T5 [staging] works in Backlog; ✕ still removes", pg.evaluate(Q) == [[A, B], [D]], pg.evaluate(Q))
    pg.locator("#rdf .rfclrb").click(); pg.locator("#rfclr .y").click(); pg.wait_for_timeout(400); pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(300)
    rec("T6 [staging] stars survive Clear and Remove, seen in All", sorted(pg.evaluate(MK)) == sorted([A, C]), pg.evaluate(MK))
    op(pg, A); rec("T7 [staging] in All only the star, no ✕", pg.locator("#rdf .rfstar").count() == 1 and pg.locator("#rdf .rfrm").count() == 0)
    pg.locator("#rdf .rfstar").click(); pg.wait_for_timeout(2500); rec("T8 [staging] tap again: star off, saved", pg.evaluate(MK) == [C] and K.ST["s"]["star"][A]["on"] is False, K.ST["s"]["star"])
    pg.fill("#rdf .rfq-in", "jiro"); pg.wait_for_timeout(300); op(pg, D); pg.locator("#rdf .rfstar").click(); pg.wait_for_timeout(300)
    s = pg.evaluate("[document.querySelector('#rdf .rfq-in').value,[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)]")
    rec("T8b [staging] while searching in All: a title opens with ☆, ★ shows, the search stays", s == ["jiro", [D]] and pg.evaluate(MK) == [D], [s, pg.evaluate(MK)])
    pg.locator("#rdf .rfstar").click(); pg.fill("#rdf .rfq-in", ""); pg.wait_for_timeout(2500)
    pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("(()=>{var o=document.getElementById('rdf');if(!o||o.hidden)document.querySelector('.nowlbl .rdc').click()})()"); pg.wait_for_timeout(1500); founders(pg); pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(300)
    rec("T9 [staging] still there after reopening the app", pg.evaluate(MK) == [C], pg.evaluate(MK)); rec("T10 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed={**SEED, "star": {A: {"on": True, "at": 9}}}, top="founders"); founders(pg); op(pg, A)
    rec("T11 [live] " + ("live has stars too" if LIVE else "live unchanged: Remove pill, no star, no ★"), (pg.locator("#rdf .rfstar").count() == 1) == LIVE and (pg.evaluate(MK) == [A]) == LIVE and (pg.locator("#rdf .rfrm:not(.rfx)").count() == 1) != LIVE and pg.evaluate("getComputedStyle(document.querySelector('.rfrow.rfpl')).opacity") == ("1" if LIVE else "0.5")); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
