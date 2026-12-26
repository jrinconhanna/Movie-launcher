# layer: e2e
# Radio V1-Better (staging 7 Dec, Javier picked mockup v3 D): each card on Radio home has a faint ▶ (no circle) on the right;
# tapping it plays that card's episode and moves it to the top card; the one on top drops into the cards (Founders too).
# Tapping the rest of a card still opens the show's page; the top card's cover opens its page. The top card is remembered.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TOP = "(()=>{var h=document.querySelector('#rdf .rhcar .rhhero:not(.off)')||document.querySelector('#rdf .rhhero');if(!h)return null;return {t:h.querySelector('h1').textContent,lab:h.querySelector('h1').previousElementSibling.textContent,cover:h.querySelector('.rhcover').dataset.show,cards:[...document.querySelectorAll('#rdf .rhslot')].map(b=>b.dataset.show),src:(document.getElementById('radioAudio')||{}).src||'',paused:(document.getElementById('radioAudio')||{paused:true}).paused}})()"
def home(pg): pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(400)
# 13 Dec: updated to the swipe layout (Tech, Tech-Chill and Chill pairs share the top card or a row; label on top)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed={"sl": {"lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}); pg.wait_for_timeout(1000)
    sp = pg.evaluate("[...document.querySelectorAll('#rdf .rhslot')].map(b=>{var s=b.querySelector('.rhsp');return s?[getComputedStyle(s).borderTopStyle,s.querySelector('path').getAttribute('fill')]:null})")
    rec("T1 [staging] every row card has the faint ▶ on the right, no circle (mockup v3 D)", len(sp) == 4 and all(x and x[0] in ("none", "") and x[1] == "#6a6a70" for x in sp), sp)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=rogan] .rhsp').click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate(TOP)
    rec("T2 [staging] tap Rogan's ▶: Rogan moves to the top card and plays his newest episode", a["cover"] == "rogan" and a["lab"] == "CHILL · JOE ROGAN" and a["src"].endswith("rogan0.mp3") and not a["paused"], a)
    rec("T3 [staging] Tech (Lenny first since 24 Dec, Founders) and Tech-Chill (Business Wars, All-In) are the rows now", a["cards"] == ["lenny", "founders", "businesswars", "allin"], a["cards"])
    fc = pg.evaluate("(()=>{var b=document.querySelector('#rdf .rhslot[data-show=founders]');return {t:b.querySelector('.rhslt').textContent,c:(b.querySelector('.rhplc')||{}).textContent||''}})()")
    rec("T4 [staging] the Founders card shows its next episode and its count", fc["t"] == "#399 How Elon Works" and fc["c"] == "0/2", fc)
    pg.evaluate("document.querySelector('#rdf .rhcar .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(600)
    rec("T5 [staging] the top card's Play / Pause works for Rogan", pg.evaluate("document.getElementById('radioAudio').paused"))
    pg.evaluate("document.querySelector('#rdf .rhcar .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
    rec("T6 [staging] the top card's cover opens Rogan's page", pg.evaluate("document.querySelector('#rdf h1').textContent") == "The Joe Rogan Experience")
    home(pg); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
    rec("T7 [staging] after a reload Rogan is still on top (remembered)", (pg.evaluate(TOP) or {}).get("cover") == "rogan", pg.evaluate(TOP))
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=founders] .rhslt').click()"); pg.wait_for_timeout(400)
    rec("T8 [staging] tapping the Founders card (not the ▶) opens the Founders page", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Founders")
    home(pg)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=businesswars] .rhslt').click()"); pg.wait_for_timeout(400)
    rec("T9 [staging] tapping the Business Wars card opens its page", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Business Wars")
    home(pg)
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=founders] .rhsp').click()"); pg.wait_for_timeout(2500)
    f = pg.evaluate(TOP)
    rec("T10 [staging] Founders' ▶: Founders back on top playing its next episode; Tech-Chill and Chill are the rows", f["cover"] == "founders" and f["t"] == "#399 How Elon Works" and not f["paused"] and f["cards"] == ["businesswars", "allin", "rogan", "killtony"], f)
    pg.evaluate("document.getElementById('radioAudio').pause()")
    rec("T11 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.wait_for_timeout(1000)
    rec("T12 [live] live has the faint ▶ on every card too (V1-Better live 8 Dec 00:0x), Lenny on top to start (since 24 Dec)", pg.evaluate("document.querySelectorAll('#rdf .rhsp').length") == 4 and pg.evaluate("document.querySelector('#rdf .rhcover').dataset.show") == "lenny")
    rec("T13 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
