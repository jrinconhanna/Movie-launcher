# layer: e2e
# V1-Fix1 (staging 8 Dec, Javier 12:28): on 3G an episode restarted from 0 though he had listened 35 min; a line to drag in
# the bottom bar; the top card's video button did nothing (only the bar's worked).
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
NOW = int(time.time() * 1000)
def openshow(pg, show):
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=%s] .rhslt')||document.querySelector('#rdf .rhcover[data-show=%s]')).click()" % (show, show)); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
def tap(pg, eid): pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=\"%s\"] .rfplay').click()" % eid)
A = "document.getElementById('radioAudio')"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    # P1: slow start (audio held), the phone locks/pauses before the jump: the 40 s place must survive
    pg, errs = K.go(b, "?staging", seed={"p": {"lenny-0": {"t": 40, "at": NOW}}}); pg.wait_for_timeout(800)
    held = []; pg.route("**/audio.test/**", lambda r: held.append(r))
    openshow(pg, "lenny"); K.ST["puts"].clear(); tap(pg, "lenny-0"); pg.wait_for_timeout(600)
    pg.evaluate(A + ".pause()"); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(600)
    ls = pg.evaluate("JSON.parse(localStorage.getItem('radiost')).p['lenny-0'].t")
    put0 = [x["p"]["lenny-0"]["t"] for x in K.ST["puts"] if "lenny-0" in x.get("p", {})]
    rec("P1 [staging] slow start, paused before the jump: the 40 s place is not overwritten (phone and Whatbox)", ls == 40 and all(t == 40 for t in put0), [ls, put0])
    pg.unroute("**/audio.test/**"); pg.route("**/audio.test/**", K.audio_route)
    for r in held:
        try: K.audio_route(r)
        except Exception: pass
    pg.evaluate(A + ".play()"); pg.wait_for_timeout(2500)
    ct = pg.evaluate(A + ".currentTime")
    rec("P2 [staging] once the audio arrives it plays from the place (a few seconds before 40 s)", 30 <= ct <= 42, ct)
    pg.evaluate(A + ".pause()"); pg.close()
    # P3: the place from Whatbox arrives late (after the tap): jump to it
    # (already in Now: 21 Dec, playing one that is not in Now asks Whatbox at the tap, so its place would come at once)
    pg, errs2 = K.go(b, "?staging", seed={"sl": {"rogan": {"now": ["rogan-1"], "back": [], "at": 5}}}, fresh=True); pg.wait_for_timeout(800)
    openshow(pg, "rogan"); K.ST["s"]["p"]["rogan-1"] = {"t": 45, "at": NOW}
    tap(pg, "rogan-1"); pg.wait_for_timeout(2500)
    c0 = pg.evaluate(A + ".currentTime")
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1500)
    c1 = pg.evaluate(A + ".currentTime")
    rec("P3 [staging] place from Whatbox arrives after the tap: it jumps there (was at the start)", c0 < 10 and 34 <= c1 <= 47, [c0, c1])
    # S: the line in the bar
    sk = pg.evaluate("(()=>{var s=document.querySelector('#rfbar .rfseek');var r=s.getBoundingClientRect();return {hid:s.hidden,x:r.left,w:r.width,y:r.top+r.height/2}})()")
    rec("S1 [staging] the bottom bar has the line to drag while an episode plays", not sk["hid"] and sk["w"] > 300, sk)
    pg.touchscreen.tap(sk["x"] + sk["w"] * 0.5, sk["y"]) if False else None
    pg.mouse.move(sk["x"] + sk["w"] * 0.2, sk["y"]); pg.mouse.down(); pg.mouse.move(sk["x"] + sk["w"] * 0.5, sk["y"], steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    ct2, dur = pg.evaluate("[" + A + ".currentTime," + A + ".duration]")
    rec("S2 [staging] drag to the middle: the episode moves to the middle and the place is saved", abs(ct2 - dur / 2) < 3 and abs(K.ST["s"]["p"]["rogan-1"]["t"] - dur / 2) < 3, [ct2, dur, K.ST["s"]["p"].get("rogan-1")])
    pg.evaluate(A + ".pause()")
    # V: the top card's video button (Founders on top)
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    openshow(pg, "founders"); tap(pg, K.STAR[0][0]); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('#rdf .rhvideo').click()"); pg.wait_for_timeout(500)
    v = pg.evaluate("(()=>{var o=document.getElementById('rdvid');return !!o && !o.classList.contains('off')})()")
    rec("V1 [staging] Founders on top with a video: the top card's video button opens it", v)
    pg.evaluate("var x=document.querySelector('#rdvid .rdvb');x&&x.click()"); pg.evaluate(A + ".pause()")
    rec("E1 [staging] no page errors", not errs and not errs2, errs + errs2); pg.close()
    pg, errs = K.go(b, "", seed=None); pg.wait_for_timeout(800)
    openshow(pg, "rogan"); tap(pg, "rogan-0"); pg.wait_for_timeout(2500)
    rec("L1 [live] live since 8 Dec 21:55 (Javier’s go): the line to drag is in the bar", pg.evaluate("!document.querySelector('#rfbar .rfseek').hidden"))
    pg.evaluate(A + ".pause()"); rec("E2 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
