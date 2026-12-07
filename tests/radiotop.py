# layer: e2e
# Radio V1-Better (staging 7 Dec, Javier picked mockup v3 D): each card on Radio home has a faint ▶ (no circle) on the right;
# tapping it plays that card's episode and moves it to the top card; the one on top drops into the cards (Founders too).
# Tapping the rest of a card still opens the show's page; the top card's cover opens its page. The top card is remembered.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TOP = "(()=>{var h=document.querySelector('#rdf .rhhero');if(!h)return null;return {t:h.querySelector('h1').textContent,sub:h.querySelector('h1').nextElementSibling.textContent,cover:h.querySelector('.rhcover').dataset.show,cards:[...document.querySelectorAll('#rdf .rhslot')].map(b=>b.dataset.show),src:(document.getElementById('radioAudio')||{}).src||'',paused:(document.getElementById('radioAudio')||{paused:true}).paused}})()"
def home(pg): pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(400)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed={"sl": {"lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}); pg.wait_for_timeout(1000)
    sp = pg.evaluate("[...document.querySelectorAll('#rdf .rhslot')].map(b=>{var s=b.querySelector('.rhsp');return s?[getComputedStyle(s).borderTopStyle,s.querySelector('path').getAttribute('fill')]:null})")
    rec("T1 [staging] every card has the faint ▶ on the right, no circle (mockup v3 D)", len(sp) == 3 and all(x and x[0] in ("none", "") and x[1] == "#6a6a70" for x in sp), sp)
    a0 = pg.evaluate(TOP)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=lenny] .rhsp').click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate(TOP)
    rec("T2 [staging] tap Lenny’s ▶: Lenny moves to the top and plays his next playlist episode", a["t"] == "Lenny's Podcast episode 2" and a["sub"] == "Tech · Lenny" and a["cover"] == "lenny" and a["src"].endswith("lenny1.mp3") and not a["paused"], [a0, a])
    rec("T3 [staging] Founders drops into the cards (first), Lenny’s card is gone", a["cards"] == ["founders", "rogan", "killtony"], a["cards"])
    fc = pg.evaluate("(()=>{var b=document.querySelector('#rdf .rhslot[data-show=founders]');return {t:b.querySelector('.rhslt').textContent,c:(b.querySelector('.rhplc')||{}).textContent||''}})()")
    rec("T4 [staging] the Founders card shows its next episode and its count", fc["t"] == "#399 How Elon Works" and fc["c"] == "0/2", fc)
    pg.evaluate("document.querySelector('#rdf .rhplay').click()"); pg.wait_for_timeout(600)
    rec("T5 [staging] the top card’s Play / Pause works for Lenny", pg.evaluate("document.getElementById('radioAudio').paused"))
    pg.evaluate("document.querySelector('#rdf .rhcover').click()"); pg.wait_for_timeout(400)
    rec("T6 [staging] the top card’s cover opens Lenny’s page", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Lenny's Podcast")
    home(pg); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
    rec("T7 [staging] after a reload Lenny is still on top (remembered)", (pg.evaluate(TOP) or {}).get("cover") == "lenny", pg.evaluate(TOP))
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=founders] .rhslt').click()"); pg.wait_for_timeout(400)
    rec("T8 [staging] tapping the Founders card (not the ▶) opens the Founders page", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Founders")
    home(pg)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony] .rhslt').click()"); pg.wait_for_timeout(400)
    rec("T9 [staging] tapping the Kill Tony card opens his page, as before", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Kill Tony")
    home(pg)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=founders] .rhsp').click()"); pg.wait_for_timeout(2500)
    f = pg.evaluate(TOP)
    rec("T10 [staging] Founders’ ▶: Founders back on top playing its next episode; Lenny back in the cards", f["cover"] == "founders" and f["t"] == "#399 How Elon Works" and not f["paused"] and f["cards"] == ["lenny", "rogan", "killtony"], f)
    pg.evaluate("document.getElementById('radioAudio').pause()")
    rec("T11 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.wait_for_timeout(1000)
    rec("T12 [live] live has the faint ▶ on every card too (V1-Better live 8 Dec 00:0x), Founders on top to start", pg.evaluate("document.querySelectorAll('#rdf .rhsp').length") == 3 and (pg.evaluate(TOP) or {}).get("cover") == "founders")
    rec("T13 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
