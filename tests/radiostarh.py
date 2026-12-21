# layer: e2e
# Radio home, star from the top card (staging 21 Dec 22:07, Javier): tap the title: the card opens with the description and ☆ (no ✕), tap again
# closes; ★ before the date on the card and the rows; 22:17: the rows open the same way; a tap on the picture opens the show. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "ST21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
H = "#rdf .rhhero:not(.off) "; on = {"on": True, "at": 6}
def tap(pg, q, w=500): pg.locator(H + q).click(); pg.wait_for_timeout(w)
FIT = "(()=>{var c=document.querySelector('#rdf .rhhero:not(.off)').getBoundingClientRect(),n=document.querySelector('#rdf .rhslot').getBoundingClientRect();return [Math.round(n.top-c.bottom),document.querySelector('#rdf .rfscroll').scrollWidth<=390]})()"
SEED = {"sl": {"businesswars": {"now": ["businesswars-1", "businesswars-0"], "back": [], "at": 5}}, "played": {"businesswars-0": on, "businesswars-1": on}, "star": {"rogan-0": on}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=SEED, top="businesswars"); f0 = pg.evaluate(FIT)
    rec("H1 [staging] closed: no description, no star; a starred episode shows ★ in its row", pg.locator("#rdf .rhmore").count() == 0 and pg.evaluate("[...document.querySelectorAll('#rdf .rfstm')].map(x=>x.closest('.rhslot').dataset.show)") == ["rogan"])
    tap(pg, ".rhtt"); f1 = pg.evaluate(FIT)
    rec("H2 [staging] tap the title: it opens with ☆ only, no ✕, still on Radio home, the rows move down with it", pg.locator(H + ".rhstar").count() == 1 and pg.locator("#rdf .rfrm").count() == 0 and f1 == f0 and pg.evaluate("document.querySelector('.rhhero:not(.off) .rhtt').getAttribute('aria-expanded')") == "true", [f0, f1])
    tap(pg, ".rhstar", 2500); rec("H3 [staging] ☆: starred, ★ before the date on the card, saved; card stays open; nothing plays or moves", K.ST["s"]["star"].get("businesswars-0", {}).get("on") is True and pg.locator(H + ".rfstm").count() == 1 and pg.locator(H + ".rhstar[aria-pressed=true]").count() == 1 and K.ST["s"]["sl"]["businesswars"]["now"] == ["businesswars-1", "businesswars-0"] and pg.evaluate("!document.getElementById('radioAudio')||document.getElementById('radioAudio').paused"), K.ST["s"]["star"])
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "8.png")
    tap(pg, ".rhtt"); rec("H4 [staging] tap again: closed, ★ stays", pg.locator("#rdf .rhmore").count() == 0 and pg.locator(H + ".rfstm").count() == 1)
    pg.locator(H + ".rhtt").focus(); pg.keyboard.press("Enter"); pg.wait_for_timeout(300); rec("H5 [staging] Enter opens it on the Mac", pg.locator(H + ".rhstar").count() == 1)
    RW = "#rdf .rhslot[data-show=rogan] "; ROW = "document.querySelector('#rdf .rhslot[data-show=rogan]')"
    pg.locator(RW + ".rhslt").click(); pg.wait_for_timeout(500); g = pg.evaluate("(()=>{var r=" + ROW + ",b=r.getBoundingClientRect(),s=r.querySelector('.rhstar').getBoundingClientRect();return [s.bottom<=b.bottom+1,s.width,s.height,document.querySelectorAll('#rdf .rhstar').length,document.querySelector('#rdf .rfscroll').scrollWidth<=390]})()")
    rec("H6 [staging] a row's title opens it in place with ☆, the other one closes; still on Radio home", g == [True, 36, 44, 1, True] and pg.locator("#rdf .rfcard").count() == 0, g)
    pg.locator(RW + ".rhstar").click(); pg.wait_for_timeout(2500); rec("H6b [staging] ☆ in a row works, the row stays open", K.ST["s"]["star"]["rogan-0"]["on"] is False and pg.locator(RW + ".rhstar[aria-pressed=false]").count() == 1 and pg.locator(RW + ".rfstm").count() == 0, K.ST["s"]["star"])
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "10.png")
    pg.locator(RW + ".rhslt").click(); pg.wait_for_timeout(500); rec("H6c [staging] tap again: closed", pg.locator("#rdf .rhstar").count() == 0)
    X = "document.querySelector('#rdf .rhslot[data-show=lenny]').closest('.rhpg')"; pg.evaluate(X + ".scrollLeft=9999"); pg.wait_for_timeout(700); pg.locator("#rdf .rhslot[data-show=lenny] .rhslt").click(); pg.wait_for_timeout(700)
    w = pg.evaluate("(()=>{var r=document.querySelector('#rdf .rhslot[data-show=lenny]'),b=r.getBoundingClientRect(),c=r.closest('.rhrcar').getBoundingClientRect();return [b.left>=0&&b.right<=391,!!r.querySelector('.rhstar'),b.bottom<=c.bottom+1]})()")
    rec("H6d [staging] swiped to Lenny: his row opens, stays on Lenny, and isn't cut", w == [True, True, True], w)
    pg.locator(RW + ".rhpic").click(); pg.wait_for_timeout(400); rec("H6e [staging] a tap on the picture opens the show", pg.evaluate("document.querySelector('#rdf .rfcard h1').textContent") == "The Joe Rogan Experience")
    rec("H7 [staging] no page errors", not errs, errs); pg.close()
    A = K.STAR[0][0]; pg, errs = K.go(b, "?staging", seed={"lists": {"now": [A], "back": [], "at": 5}}); tap(pg, ".rhtt"); txt = pg.locator(H + ".rhmore").inner_text(); pg.screenshot(path=os.environ.get("SHOT", "/tmp/x") + "9.png"); tap(pg, ".rhstar", 2500); rec("H8 [staging] Founders on top works the same, with its description", "About #403" in txt and K.ST["s"]["star"].get(A, {}).get("on") is True and not errs, K.ST["s"]["star"]); pg.close()
    pg, errs = K.go(b, "", seed=SEED, top="businesswars"); pg.locator(H + "h1").click(); pg.wait_for_timeout(400); rec("H9 [live] " + ("live has it too" if LIVE else "live unchanged: the title does nothing, no ★"), (pg.locator("#rdf .rhstar").count() == 1) == LIVE and (pg.locator("#rdf .rfstm").count() > 0) == LIVE); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
