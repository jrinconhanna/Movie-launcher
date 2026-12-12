# layer: e2e
# Radio +2 piece 1 (staging 12 Dec, Javier, mockup "Radio Tech on top" v1): Founders and Lenny share the top card,
# swipe sideways with dots on the cover (like Series on top in Watching); the card you're not on has no white outline;
# the shown card becomes the top (Play plays it, remembered); off the top, Tech is one swipeable row. Live unchanged.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ST = "(()=>{var c=document.querySelector('#rdf .rhcar');return {car:!!c,heroes:c?[...c.querySelectorAll('.rhhero')].map(h=>h.dataset.show):[],off:c?[...c.querySelectorAll('.rhhero')].map(h=>h.classList.contains('off')):[],dots:c?[...c.querySelectorAll('.rhhero')].map(h=>h.querySelectorAll('.rhcover .rhdots i').length):[],rows:[...document.querySelectorAll('#rdf .rfscroll > .rhslot')].map(b=>b.dataset.show),rrow:[...document.querySelectorAll('#rdf .rhrcar .rhslot')].map(b=>b.dataset.show),font:(document.querySelector('#rdf .rhhero h1')||{}).style?getComputedStyle(document.querySelector('#rdf .rhhero h1')).fontSize:'',top:localStorage.getItem('radiotop')}})()"
SEED = {"sl": {"lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=SEED); pg.wait_for_timeout(1000)
    a = pg.evaluate(ST)
    rec("R1 [staging] Founders and Lenny share the top card, Founders first", a["car"] and a["heroes"] == ["founders", "lenny"], a)
    rec("R2 [staging] two dots on each cover; the second card has no white outline", a["dots"] == [2, 2] and a["off"] == [False, True], a)
    rec("R3 [staging] Lenny leaves the rows; below is one Chill swipe row: Rogan, then Kill Tony", a["rows"] == [] and a["rrow"] == ["rogan", "killtony"], a)
    rec("R4 [staging] same title size as the live top card (22px)", a["font"] == "22px", a["font"])
    L = "[...document.querySelectorAll('#rdf .rhcar .rhhero')].map(h=>{var t=h.querySelector('h1');return [t.previousElementSibling.textContent,t.nextElementSibling.textContent]})"
    lb = pg.evaluate(L)
    rec("R12 [staging] label on top like the rows (TECH · FOUNDERS), date · length under the title, no year (mockup v1.2)", lb[0][0] == "TECH · FOUNDERS" and lb[0][1].startswith("25 Aug · ") and lb[1][0] == "TECH · LENNY", lb)
    HT = "(()=>{var g=document.querySelector('#rdf .rhcar .rhpg'),n=Math.round(g.scrollLeft/Math.max(1,g.clientWidth));return [Math.round(g.getBoundingClientRect().height),Math.round(g.children[n].getBoundingClientRect().height)]})()"
    h = pg.evaluate(HT)
    rec("R13 [staging] the top area is as tall as the card shown (rows follow, option 4)", abs(h[0] - h[1]) <= 1, h)
    pg.evaluate("(()=>{var g=document.querySelector('#rdf .rhpg');g.scrollLeft=g.clientWidth;g.dispatchEvent(new Event('scroll'))})()"); pg.wait_for_timeout(500)
    a = pg.evaluate(ST)
    rec("R5 [staging] swiping to Lenny: Lenny is the top (remembered), outline and dot move", a["top"] == "\"lenny\"" and a["off"] == [True, False], a)
    pg.evaluate("document.querySelectorAll('#rdf .rhcar .rhhero')[1].querySelector('.rhplay').click()"); pg.wait_for_timeout(2500)
    pg.wait_for_timeout(400); h = pg.evaluate(HT)
    ed = pg.evaluate("(()=>{var c=document.querySelector('#rdf .rhcar'),r=c.getBoundingClientRect(),h=c.querySelector('.rhhero:not(.off)').getBoundingClientRect();return [Math.round(r.left),Math.round(r.right),window.innerWidth,Math.round(h.left),Math.round(window.innerWidth-h.right)]})()")
    rec("R18 [staging] the swipe runs edge to edge; the card at rest keeps its 14px margins", ed[0] == 0 and ed[1] == ed[2] and ed[3] == 14 and ed[4] == 14, ed)
    mid = pg.evaluate("(()=>{var g=document.querySelector('#rdf .rhcar .rhpg'),K=g.children;g.scrollLeft=(K[1].offsetLeft-K[0].offsetLeft)/2;g.dispatchEvent(new Event('scroll'));return [Math.round(g.getBoundingClientRect().height),Math.max(K[0].offsetHeight,K[1].offsetHeight),Math.min(K[0].offsetHeight,K[1].offsetHeight)]})()")
    rec("R19 [staging] mid-swipe the height follows the finger (halfway between the two heights)", abs(mid[0] - (mid[1] + mid[2]) / 2) <= 1, mid)
    pg.evaluate("(()=>{var g=document.querySelector('#rdf .rhcar .rhpg'),K=g.children;g.scrollLeft=K[1].offsetLeft-K[0].offsetLeft;g.dispatchEvent(new Event('scroll'))})()"); pg.wait_for_timeout(400)
    rec("R14 [staging] after the swipe the rows follow Lenny's card height", abs(h[0] - h[1]) <= 1, h)
    rec("R6 [staging] Play on Lenny's card plays Lenny", pg.evaluate("(document.getElementById('radioAudio')||{}).src||''").endswith("lenny1.mp3") and not pg.evaluate("document.getElementById('radioAudio').paused"))
    a = pg.evaluate(ST)
    sc = pg.evaluate("(()=>{var g=document.querySelector('#rdf .rhcar .rhpg');return [g.scrollLeft>0,g.scrollTop]})()")
    rec("R7 [staging] after the redraw Founders stays first, Lenny second, and the card opens on Lenny", a["heroes"] == ["founders", "lenny"] and a["off"] == [True, False] and sc[0], [a, sc])
    h = pg.evaluate(HT)
    rec("R16 [staging] Lenny's card is whole: the area is his height and never scrolls inside", abs(h[0] - h[1]) <= 1 and sc[1] == 0, [h, sc])
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan] .rhsp').click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate(ST)
    rec("R8 [staging] Rogan on top: Rogan and Kill Tony share the top card (Rogan first); Tech is one swipeable row (Founders, Lenny)", a["car"] and a["heroes"] == ["rogan", "killtony"] and a["off"] == [False, True] and a["rrow"] == ["founders", "lenny"] and not a["rows"], a)
    lb = pg.evaluate(L)
    rec("R20 [staging] the Sleep label is gone: Kill Tony shows CHILL · KILL TONY", lb[0][0] == "CHILL · JOE ROGAN" and lb[1][0] == "CHILL · KILL TONY", lb)
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.keyboard.press("ArrowRight")
    rec("R17 [staging] no bounce past the first or last card (overscroll-behavior-x: none)", pg.evaluate("[...document.querySelectorAll('#rdf .rhpg')].every(g=>getComputedStyle(g).overscrollBehaviorX==='none')"))
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]') ? 0 : 0")
    rec("R9 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=SEED); pg.wait_for_timeout(1000)
    a = pg.evaluate(ST)
    rec("R15 [live] top card still shows the date on top", pg.evaluate("document.querySelector('#rdf .rhhero h1').previousElementSibling.textContent") == "25 AUG 2025", pg.evaluate("document.querySelector('#rdf .rhhero h1').previousElementSibling.textContent"))
    rec("R10 [live] unchanged: no swipe, Lenny is its own card, Kill Tony still SLEEP", not a["car"] and a["rows"] == ["lenny", "rogan", "killtony"] and not a["rrow"] and pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony]').textContent.indexOf('SLEEP')>=0"), a)
    rec("R11 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
