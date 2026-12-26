# layer: e2e
# Radio home (staging 21 Dec, Javier, mockup "Clear Now Listening" v1.3): a show with nothing in Now shows "Add an episode" (rows dashed, no ▶;
# the top card with its show label), a tap opens the show; everything played but not cleared still shows the last one. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "EH21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
A, B = K.STAR[0][0], K.STAR[1][0]
S = "(()=>{var o=document.getElementById('rdf'),t=o.querySelector('.rhhero:not(.off)')||o.querySelector('.rhcover');return {top:t.innerText+' '+((t.querySelector('h1')||{}).textContent||''),play:!!o.querySelector('.rhhero:not(.off) .rhplay'),car:!!o.querySelector('.rhcar'),bar:document.getElementById('rfbar').hidden,rows:[...o.querySelectorAll('.rhslot')].map(b=>[b.dataset.show,b.querySelector('.rhslt').textContent,!!b.querySelector('.rhsp'),getComputedStyle(b).borderTopStyle]),wide:o.querySelector('.rfscroll').scrollWidth<=390}})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [], "back": [B], "at": 5}, "sl": {"rogan": {"now": ["rogan-1"], "back": [], "at": 5}}}, empty=True, top="founders"); s = pg.evaluate(S); rows = {r[0]: r[1:] for r in s["rows"]}
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "5.png")
    rec("E1 [staging] empty top card: its show's label and Add an episode, no Play, no play bar", "TECH · FOUNDERS" in s["top"] and "Nothing in Now" in s["top"] and not s["play"] and s["bar"], s)
    cards = pg.evaluate("[...document.querySelectorAll('#rdf .rhcar .rhhero')].map(h=>[h.dataset.show,h.classList.contains('off')])")
    rec("E2 [staging] it still swipes with Lenny, also empty, only the front one active", s["car"] and s["wide"] and cards == [["lenny", True], ["founders", False]], cards)
    rec("E3 [staging] empty rows: Add an episode, dashed, no ▶; Rogan with one in Now is as before", rows["businesswars"] == ["Nothing in Now", False, "dashed"] and rows["killtony"] == ["Nothing in Now", False, "dashed"] and rows["rogan"][0].endswith("episode 2") and rows["rogan"][1:] == [True, "solid"], rows)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=businesswars]').click()"); pg.wait_for_timeout(400); rec("E4 [staging] tapping an empty row opens the show", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Business Wars")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(400); pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
    rec("E5 [staging] tapping the empty top card opens its show", pg.evaluate("document.querySelector('#rdf .rfcard h1').textContent") == "Founders")
    rec("E6 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "?staging", empty=True, top="rogan"); s = pg.evaluate(S); rec("E7 [staging] another show on top, empty: CHILL · JOE ROGAN and Add an episode", "CHILL · JOE ROGAN" in s["top"] and "Nothing in Now" in s["top"], s); pg.close()
    on = {"on": True, "at": 6}
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [A], "back": [B], "at": 5}, "played": {A: on}}, top="founders"); s = pg.evaluate(S); rec("E8 [staging] all played, not cleared: the card still shows that episode (Founders)", "#403 How Jensen Works" in s["top"], s); pg.close()
    pg, errs = K.go(b, "", empty=True, top="founders"); rows = {r[0]: r[1] for r in pg.evaluate(S)["rows"]}
    rec("E9 [live] " + ("live shows Add an episode too" if LIVE else "live unchanged: an empty show still shows its newest"), rows["businesswars"] == (("Nothing in Now" if "ED21 = true" in open(os.path.join(K.ROOT, "index.html")).read() else "Add an episode") if LIVE else "Business Wars episode 3"), rows); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
