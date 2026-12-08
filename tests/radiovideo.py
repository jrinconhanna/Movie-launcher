# layer: e2e
# Radio V3.1 (staging 7 Dec): while a Lenny episode plays, the play bar has a video button. His YouTube video's player is made
# ready, hidden, while the episode plays (Javier 23:40: the iPhone only counts a tap for a moment); the tap shows it, jumps to
# 1 s before where the audio was and presses play right away. Back to audio: audio carries on 1 s before where the video
# stopped; the player is paused and kept for the next switch. No second button. Rogan: no button. Live: none until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
VB = "(()=>{var b=document.querySelector('#rfbar .rfvid');return !!b && !b.hidden && !document.getElementById('rfbar').hidden})()"
SHOWN = "(()=>{var o=document.getElementById('rdvid');return !!o && !o.classList.contains('off')})()"
def playf(pg, eid):  # V3.3: Founders from its Radio home card
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=founders] .rhslt')||document.querySelector('#rdf .rhcover[data-show=founders]')).click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=\"%s\"] .rfplay').click()" % eid); pg.wait_for_timeout(3500)
FID = K.STAR[0][0]
def play(pg, show, i):
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=%s] .rhslt')||document.querySelector('#rdf .rhcover[data-show=%s]')).click()" % (show, show)); pg.wait_for_timeout(400)  # a show on top opens from its cover
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=\"%s-%d\"] .rfplay').click()" % (show, i)); pg.wait_for_timeout(3500)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=K.SEED); pg.wait_for_timeout(1000)
    play(pg, "lenny", 0)
    rec("M1 [staging] a Lenny episode playing: the bar shows the video button", pg.evaluate(VB))
    pre = pg.evaluate("[window.__ytMade, (window.__yt||{}).videoId, (window.__yt||{playerVars:{}}).playerVars.autoplay, !!document.getElementById('rdvid'), " + SHOWN + "]")
    rec("M2 [staging] his video’s player is ready before the tap, hidden, not playing", pre == [1, "vidL0", 0, True, False], pre)
    t0 = pg.evaluate("document.getElementById('radioAudio').currentTime")
    c = pg.evaluate("(()=>{window.__ytCalls=[];document.querySelector('#rfbar .rfvid').click();return window.__ytCalls.slice()})()")
    sk = [x for x in c if x.startswith("seekTo:")]
    rec("M3 [staging] the tap jumps to 1 s before the audio and presses play in the same moment (no waiting)", sk and abs(float(sk[0][7:]) - (t0 - 1)) < 1.2 and "playVideo" in c, [c, t0])
    rec("M4 [staging] the video shows over Radio, audio paused, no second button", pg.evaluate(SHOWN) and pg.evaluate("document.getElementById('radioAudio').paused") and pg.evaluate("document.querySelectorAll('#rdvid button').length") == 1)
    FS = "(()=>{var o=document.getElementById('rdvid'),p=o.querySelector('.rdvp > div').getBoundingClientRect(),b=o.querySelector('.rdvb'),br=b.getBoundingClientRect();return {fs:o.classList.contains('fs'),w:Math.round(p.width),h:Math.round(p.height),top:Math.round(p.top),left:Math.round(p.left),vw:innerWidth,vh:innerHeight,btn:b.textContent,lab:b.getAttribute('aria-label'),bw:Math.round(br.width),title:getComputedStyle(o.querySelector('.rdvt')).display}})()"
    f1 = pg.evaluate(FS)
    rec("F1 [staging] upright: full screen, video as wide as the phone in the middle, no top bar; a small ‹ in the corner", f1["fs"] and f1["w"] == f1["vw"] and abs(f1["top"] - (f1["vh"] - f1["h"]) / 2) <= 2 and f1["btn"] == "\u2039" and f1["lab"] == "Back to audio" and f1["bw"] == 44 and f1["title"] == "none", f1)
    pg.set_viewport_size({"width": 844, "height": 390}); pg.wait_for_timeout(300)
    f2 = pg.evaluate(FS)
    rec("F2 [staging] sideways: the video fills the screen height, centred, no cropping", f2["h"] == 390 and abs(f2["w"] - 693) <= 2 and abs(f2["left"] - (844 - f2["w"]) / 2) <= 2, f2)
    pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(250)
    a = pg.evaluate("[document.getElementById('radioAudio').currentTime, document.getElementById('radioAudio').paused, " + SHOWN + ", window.__ytCalls.indexOf('pauseVideo')>=0, !!window.__ytGone]")
    rec("M5 [staging] Back to audio: audio carries on 1 s before where the video stopped (29.5 s); video paused and hidden, kept", abs(a[0] - 29.5) < 1.2 and not a[1] and not a[2] and a[3] and not a[4], a)
    pg.wait_for_timeout(1500)
    c2 = pg.evaluate("(()=>{window.__ytCalls=[];document.querySelector('#rfbar .rfvid').click();return [window.__ytCalls.slice(), window.__ytMade]})()")
    rec("M6 [staging] second switch: same player again, straight to play (one player made in total)", "playVideo" in c2[0] and c2[1] == 1, c2)
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(300); pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    play(pg, "rogan", 1)
    rec("M7 [staging] a Rogan episode without a matched video: no video button", not pg.evaluate(VB))
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    play(pg, "rogan", 0); pg.evaluate("document.getElementById('radioAudio').currentTime=30"); pg.wait_for_timeout(200)
    ta, dur = pg.evaluate("[document.getElementById('radioAudio').currentTime, document.getElementById('radioAudio').duration]")
    c4 = pg.evaluate("(()=>{window.__ytCalls=[];document.querySelector('#rfbar .rfvid').click();return window.__ytCalls.slice()})()")
    sk4 = [x for x in c4 if x.startswith("seekTo:")]
    rec("G1 [staging] Rogan, audio longer than the video (ads): the gap is spread through the episode, video second = audio × video length / audio length, minus 1 s", sk4 and abs(float(sk4[0][7:]) - (ta * 40 / dur - 1)) < 1.2, [c4, ta, dur])
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(250)
    g2 = pg.evaluate("document.getElementById('radioAudio').currentTime")
    rec("G2 [staging] back to audio: the video second scaled back, minus 1 s (30.5 × 60/40 − 1)", abs(g2 - (30.5 * dur / 40 - 1)) < 1.2, [g2, dur])
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    play(pg, "killtony", 0)
    rec("M11 [staging] a show whose list is only on staging (ytnext): video button on staging", pg.evaluate(VB))
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    playf(pg, FID); pg.evaluate("document.getElementById('radioAudio').currentTime=20"); pg.wait_for_timeout(200)
    rec("V1 [staging] a matched Founders episode (#403): the bar shows the video button (V3.3)", pg.evaluate(VB))
    tf = pg.evaluate("document.getElementById('radioAudio').currentTime")
    c5 = pg.evaluate("(()=>{window.__ytCalls=[];document.querySelector('#rfbar .rfvid').click();return window.__ytCalls.slice()})()")
    sk5 = [x for x in c5 if x.startswith("seekTo:")]
    rec("V2 [staging] same length as the audio (no ads): video at the same second, minus 1 s, like Lenny", sk5 and abs(float(sk5[0][7:]) - (tf - 1)) < 1.2 and "playVideo" in c5 and (pg.evaluate("(window.__yt||{}).videoId") == "vidF0" or "vidF0" in pg.evaluate("document.getElementById('rdvid').textContent")), [c5, tf])
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(250)
    pg.evaluate("document.getElementById('radioAudio').pause()")
    rec("M8 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.wait_for_timeout(1000)
    play(pg, "lenny", 0)
    rec("M9 [live] live has the video button too (V3.1 live 8 Dec 00:0x), player ready before the tap", pg.evaluate(VB) and pg.evaluate("window.__ytMade||0") == 1)
    pg.evaluate("document.querySelector('#rfbar .rfvid').click()"); pg.wait_for_timeout(400)
    rec("F3 [live] video screen unchanged until the go (top bar, not full screen)", not pg.evaluate("document.getElementById('rdvid').classList.contains('fs')") and pg.evaluate("document.querySelector('#rdvid .rdvb').textContent").endswith("Back to audio"))
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    play(pg, "killtony", 0)
    rec("M12 [live] that staging-only list never reaches live: no button", not pg.evaluate(VB))
    pg.evaluate("document.getElementById('radioAudio').pause()")
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    playf(pg, FID)
    rec("V3 [live] Founders: no video button until the go", not pg.evaluate(VB))
    pg.evaluate("document.getElementById('radioAudio').pause()")
    rec("M10 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
