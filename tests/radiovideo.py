# layer: e2e
# Radio V3.1 spike (staging 7 Dec): while a Lenny episode plays, the play bar has a video button; it opens the episode's
# YouTube video (YouTube's player, faked here) at the same second and pauses the audio; Back to audio carries on where the
# video stopped. Shows without matched videos (Rogan) have no button. Live: no button until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
VB = "(()=>{var b=document.querySelector('#rfbar .rfvid');return !!b && !b.hidden && !document.getElementById('rfbar').hidden})()"
def play(pg, show, i):
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=%s]').click()" % show); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=\"%s-%d\"] .rfplay').click()" % (show, i)); pg.wait_for_timeout(3500)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=K.SEED); pg.wait_for_timeout(1000)
    play(pg, "lenny", 0)
    rec("M1 [staging] a Lenny episode playing: the bar shows the video button", pg.evaluate(VB))
    t0 = pg.evaluate("document.getElementById('radioAudio').currentTime")
    pg.evaluate("document.querySelector('#rfbar .rfvid').click()"); pg.wait_for_timeout(800)
    y = pg.evaluate("({o:window.__yt||null,txt:(document.querySelector('#rdvid')||{}).innerText||'',paused:document.getElementById('radioAudio').paused})")
    rec("M2 [staging] tap it: his YouTube video opens 1 s before where the audio was (inside FamiFlix), audio paused", y["o"] and y["o"]["videoId"] == "vidL0" and abs(y["o"]["playerVars"]["start"] - int(t0 - 1)) <= 1 and y["o"]["playerVars"]["playsinline"] == 1 and y["paused"] and "Back to audio" in y["txt"], [y, t0])
    pg.wait_for_timeout(1800)
    c1 = pg.evaluate("[window.__ytCalls, document.querySelector('#rdvid .rdvs').hidden]")
    rec("M8 [staging] the player starts by itself right away; when it plays, no Tap for sound", "playVideo" in c1[0] and "mute" not in c1[0] and c1[1], c1)
    pg.evaluate("document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(250)
    a = pg.evaluate("[document.getElementById('radioAudio').currentTime, document.getElementById('radioAudio').paused, !!document.getElementById('rdvid'), !!window.__ytGone]")
    rec("M3 [staging] Back to audio: audio carries on 1 s before where the video stopped (29.5 s), video closed", abs(a[0] - 29.5) < 1.2 and not a[1] and not a[2] and a[3], a)
    pg.evaluate("document.getElementById('radioAudio').pause()"); pg.evaluate("document.querySelector('#rdf .rfback').click()"); pg.wait_for_timeout(400)
    play(pg, "rogan", 0)
    rec("M4 [staging] Rogan (no matched videos): no video button", not pg.evaluate(VB))
    pg.evaluate("document.querySelector('#rdf .rfback').click()"); pg.wait_for_timeout(300)
    play(pg, "lenny", 1); pg.evaluate("window.__ytState=-1"); pg.evaluate("document.querySelector('#rfbar .rfvid').click()"); pg.wait_for_timeout(2200)
    c2 = pg.evaluate("[window.__ytCalls, document.querySelector('#rdvid .rdvs').hidden]")
    rec("M9 [staging] iPhone holds it at YouTube's screen: it plays muted at the right second with Tap for sound", "mute" in c2[0] and c2[0].count("playVideo") >= 2 and not c2[1], c2)
    pg.evaluate("document.querySelector('#rdvid .rdvs').click()"); pg.wait_for_timeout(200)
    c3 = pg.evaluate("[window.__ytCalls, document.querySelector('#rdvid .rdvs').hidden]")
    rec("M10 [staging] Tap for sound: sound on, button gone", "unMute" in c3[0] and c3[1], c3)
    pg.evaluate("window.__ytState=1; document.querySelector('#rdvid .rdvb').click()"); pg.wait_for_timeout(500); pg.evaluate("document.getElementById('radioAudio').pause()")
    rec("M5 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.wait_for_timeout(1000)
    play(pg, "lenny", 0)
    rec("M6 [live] no video button until the go", not pg.evaluate(VB))
    rec("M7 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
