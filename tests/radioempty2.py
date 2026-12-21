# layer: e2e
# Radio home, empty show (staging 21 Dec 23:03, Javier, mockup "Radio home empty slot" v1.3 option 5): no "Add an episode" text; the top card is shaped
# like a full one (96px picture, label, yellow dashed outline, empty line 0/0); rows keep picture and name; a tap opens the show; swipe still works.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "ED21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TOPQ = "(()=>{var h=document.querySelector('#rdf .rhhero:not(.off)'),c=getComputedStyle(h),i=h.querySelector('img,span'),p=i&&i.parentNode.getBoundingClientRect();return {txt:h.innerText,b:c.borderTopStyle+' '+c.borderTopColor,pic:p?[Math.round(p.width),Math.round(p.height)]:null,cnt:(h.querySelector('.rhcount')||{}).textContent,sr:(h.querySelector('h1')||{}).textContent,w:document.querySelector('#rdf .rfscroll').scrollWidth<=390}})()"
ROW = "(()=>{var r=document.querySelector('#rdf .rhslot[data-show=businesswars]');return {txt:r.innerText,img:!!r.querySelector('.rhpic img'),b:getComputedStyle(r).borderTopStyle,sp:!!r.querySelector('.rhsp')}})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", empty=True, top="businesswars"); t = pg.evaluate(TOPQ)
    rec("D1 [staging] empty top card: label and 0/0 only, no 'Add an episode'; 96px picture; yellow dashed", "Add an episode" not in t["txt"] and "TECH-CHILL · BUSINESS WARS" in t["txt"] and t["pic"] == [96, 96] and t["cnt"] == "0/0" and t["b"] == "dashed rgb(107, 82, 32)" and t["w"], t)
    rec("D2 [staging] screen readers still hear 'Nothing in Now'", t["sr"] == "Nothing in Now", t)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "11.png")
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400); rec("D3 [staging] a tap opens the show", pg.evaluate("document.querySelector('#rdf .rfcard h1').textContent") == "Business Wars"); pg.close()
    pg, errs2 = K.go(b, "?staging", empty=True, top="rogan"); r = pg.evaluate(ROW)
    rec("D4 [staging] empty row: picture and name, no text, dashed, no ▶", "Add an episode" not in r["txt"] and "BUSINESS WARS" in r["txt"] and r["b"] == "dashed" and not r["sp"], r)
    pg.close()
    pg, errs3 = K.go(b, "?staging", empty=True); n = pg.evaluate("[...document.querySelectorAll('#rdf .rhcar .rhhero')].map(h=>[h.dataset.show,!!h.querySelector('.rhhc')])")
    rec("D5 [staging] Founders and Lenny both empty still swipe, half circle after the label", n == [["founders", True], ["lenny", True]], n)
    rec("D6 [staging] no page errors", not (errs or errs2 or errs3), [errs, errs2, errs3]); pg.close()
    pg, errs = K.go(b, "", empty=True, top="businesswars"); t = pg.evaluate(TOPQ)
    rec("D7 [live] " + ("live has it too" if LIVE else "live unchanged: 'Add an episode'"), ("Add an episode" in t["txt"]) != LIVE, t); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
