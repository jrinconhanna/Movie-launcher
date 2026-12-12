# layer: e2e
# RL40 + RR12 (staging 12 Dec, Javier): 🔥 counts from 12 Dec until Monday; at 🔥 −40 fun (Chill, Sleep) pauses and can't start
# until 🔥 is back to 0; Tech still plays. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TD = __import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
SRC = "document.getElementById('radioAudio') ? [document.getElementById('radioAudio').src, document.getElementById('radioAudio').paused] : ['', true]"
def play_rogan(pg):
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow .rfplay').click()"); pg.wait_for_timeout(2500)
def back(pg): pg.evaluate("document.querySelector('#rdf .rfback, #rdf .rhback, #rdf [data-back]') && document.querySelector('#rdf .rfback, #rdf .rhback, #rdf [data-back]').click()"); pg.wait_for_timeout(400)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    # 1. reset: 100 fun minutes on 10 Dec don't count after 12 Dec
    pg, errs = K.go(b, "?staging", seed={"pts": {"phone": {"2026-12-10": {"g": 0, "f": 6000}}}}, fresh=True)
    ch = pg.evaluate("document.querySelector('#rdf .rhfire').textContent")
    rec("R1 [staging] fresh from 12 Dec: 100 fun minutes on 10 Dec don't count", TD < "2026-12-14" and ch == "\U0001F525 0" or TD >= "2026-12-14", ch)
    rec("R2 [staging] no page errors", not errs, errs); pg.close()
    # 2. at −40: a Chill show won't start, toast says why; Tech still plays
    pg, errs = K.go(b, "?staging", seed={"pts": {"phone": {TD: {"g": 0, "f": 2700}}}}, fresh=True)
    pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0}))"); pg.reload(); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    ch = pg.evaluate("document.querySelector('#rdf .rhfire').textContent")
    lk = pg.evaluate("(()=>{var r=s=>{var e=document.querySelector(s);return e&&e.classList.contains('rllk')};var c=getComputedStyle(document.querySelector('#rdf .rhfire'));return {rogan:r('#rdf .rhslot[data-show=rogan]'),kill:r('#rdf .rhslot[data-show=killtony]'),lenny:r('#rdf .rhslot[data-show=lenny]'),col:c.color,op:getComputedStyle(document.querySelector('#rdf .rhslot[data-show=rogan]')).opacity,lock:getComputedStyle(document.querySelector('#rdf .rhslot[data-show=rogan]'),':after').content,img:(()=>{var i=document.querySelector('#rdf .rhslot[data-show=rogan] img');return i?getComputedStyle(i).filter:'none'})()}})()")
    rec("R3a [staging] locked: Chill and Sleep cards grey with a 🔒 (movies look: .38, grey picture, 🔒 top-left), Tech open", lk["rogan"] and lk["kill"] and not lk["lenny"] and lk["op"] == "0.38" and "\U0001F512" in lk["lock"] and "grayscale" in lk["img"], lk)
    rec("R3b [staging] the 🔥 chip turns red while locked", lk["col"] == "rgb(255, 107, 94)", lk["col"])
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan]').click()"); pg.wait_for_timeout(500)
    rec("R3c [staging] tapping a locked card says why and doesn't open it", "Locked at" in pg.evaluate("document.body.innerText") and pg.evaluate("document.querySelector('#rdf h1') ? document.querySelector('#rdf h1').textContent : ''") != "The Joe Rogan Experience")
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=lenny]').click()"); pg.wait_for_timeout(400); pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    rec("R3d [staging] Tech rows are not greyed", pg.evaluate("document.querySelectorAll('#rffeed .rfrow.rllk').length") == 0 and pg.evaluate("document.querySelectorAll('#rffeed .rfrow').length") > 0)
    pg.goto(pg.url); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    pg.evaluate("window.__rl=1"); pg.evaluate("document.documentElement.classList.remove('rl40')")
    pg.evaluate("(()=>{var b=document.querySelector('#rdf .rhslot[data-show=rogan]');b.classList.remove('rllk');})()")
    play_rogan(pg); a = pg.evaluate(SRC); t = pg.evaluate("document.body.innerText")
    rec("R3 [staging] at 🔥 −45 a Chill show won't play, and says why", ch == "\U0001F525 -45" and (not a[0].endswith("rogan0.mp3") or a[1]) and "Locked at" in t, [ch, a])
    pg.goto(pg.url); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=lenny]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow .rfplay').click()"); pg.wait_for_timeout(3000)
    a = pg.evaluate(SRC)
    rec("R4 [staging] Tech still plays while locked", a[0].endswith("lenny0.mp3") and not a[1], a)
    rec("R5 [staging] no page errors", not errs, errs); pg.close()
    # 3. playing fun when the balance crosses −40: it pauses
    pg, errs = K.go(b, "?staging", seed={"pts": {"phone": {TD: {"g": 0, "f": 2398}}}}, fresh=True)
    pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0}));localStorage.setItem('rdlock','0')"); pg.reload(); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    play_rogan(pg); pg.wait_for_timeout(6000); a = pg.evaluate(SRC)
    rec("R6 [staging] a Chill show playing at −39 pauses once it reaches −40", a[0].endswith("rogan0.mp3") and a[1] and pg.evaluate("localStorage.getItem('rdlock')") == "1", [a, pg.evaluate("localStorage.getItem('rdlock')")])
    rec("R7 [staging] no page errors", not errs, errs); pg.close()
    # 4. live unchanged
    pg, errs = K.go(b, "", seed={"pts": {"phone": {TD: {"g": 0, "f": 2700}}}}, fresh=True)
    pg.evaluate("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0}))"); pg.reload(); pg.wait_for_timeout(2500)
    if pg.evaluate("document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    play_rogan(pg); a = pg.evaluate(SRC)
    rec("R8 [live] live has no Radio lock yet: Rogan plays at −45", a[0].endswith("rogan0.mp3") and not a[1], a)
    rec("R9 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
