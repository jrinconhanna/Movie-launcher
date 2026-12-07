# layer: e2e
# Radio V2.2 (staging 7 Dec): Radio home shows 3 slots, one show each (Lenny · Work · Tech, Joe Rogan · Chill, Kill Tony · Sleep),
# with its cover, newest episode, date, length and episode count; the Playlists slot is hidden (Javier). Tap a slot: opens next (V2.3).
# Live keeps the dashed placeholders until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
C = "[...document.querySelectorAll('#rdf .rhslot')].map(b=>({show:b.dataset.show,lab:b.querySelector('div:nth-child(2) > div').textContent,t:b.querySelector('.rhslt').textContent,sub:b.querySelector('.rhslt').nextElementSibling.textContent,img:(b.querySelector('img')||{}).src||''}))"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=K.SEED); pg.wait_for_timeout(800)
    c = pg.evaluate(C)
    rec("V1 [staging] 3 slots in order: Lenny (Work · Tech), Joe Rogan (Chill), Kill Tony (Sleep)", [x["show"] for x in c] == ["lenny", "rogan", "killtony"] and [x["lab"] for x in c] == ["WORK · TECH · LENNY", "CHILL · JOE ROGAN", "SLEEP · KILL TONY"], c)
    rec("V2 [staging] each slot shows its cover and newest episode", all(x["img"].endswith("/%s.jpg" % x["show"]) for x in c) and c[0]["t"] == "Lenny's Podcast episode 3" and c[2]["t"] == "Kill Tony episode 3", c)
    rec("V3 [staging] date, length and episode count under it", c and c[0]["sub"] == "6 Dec · 1h · 3 episodes", c and c[0]["sub"])
    txt = pg.evaluate("document.querySelector('#rdf .rfscroll').innerText")
    rec("V4 [staging] no Playlists slot (Alan Mulally) and no 'Coming in' placeholders", "PLAYLIST" not in txt and "Mulally" not in txt and "Coming in" not in txt, txt[-300:])
    rec("V5 [staging] Founders is still the hero above them", pg.evaluate("!!document.querySelector('#rdf .rhhero') && document.querySelector('#rdf .rhhero').compareDocumentPosition(document.querySelector('#rdf .rhslot')) & 4"))
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]').click()"); pg.wait_for_timeout(300)
    rec("V6 [staging] tapping a slot says it opens in the next step", "Joe Rogan opens in the next step" in (pg.evaluate("(document.getElementById('toast')||{}).textContent") or ""))
    rec("V7 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.wait_for_timeout(500)
    rec("V8 [live] unchanged until the go: the 4 dashed placeholders, no show slots", pg.evaluate("document.querySelectorAll('#rdf .rhslot').length") == 0 and "Mulally" in pg.evaluate("document.querySelector('#rdf .rfscroll').innerText"))
    rec("V9 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
