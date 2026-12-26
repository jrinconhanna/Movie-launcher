# layer: e2e
# Radio V2.2 (staging 7 Dec): Radio home shows 3 slots, one show each (Lenny · Work · Tech, Joe Rogan · Chill, Kill Tony · Sleep),
# with its cover, newest episode, date and length; the Playlists slot is hidden (Javier). V2.3: tap a slot, the show's own page
# (Now box, Backlog, All, search), lists saved per show; 2+ in a show's Now box: the card shows the next one, dashes and 0/2; Chill and Sleep count as fun.
# Live keeps the dashed placeholders until the go.
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
C = "[...document.querySelectorAll('#rdf .rhslot')].map(b=>({show:b.dataset.show,lab:b.querySelector('div:nth-child(2) > div').textContent,t:b.querySelector('.rhslt').textContent,sub:b.querySelector('.rhslt').nextElementSibling.textContent,img:(b.querySelector('img')||{}).src||''}))"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed={**(K.SEED or {}), "sl": {"lenny": {"now": [], "back": [], "at": 5}}}, top="founders"); pg.wait_for_timeout(800)
    c = pg.evaluate(C)
    rec("V1 [staging] Founders on top swipes with Lenny; rows: Tech-Chill (Business Wars, All-In), Chill (Joe Rogan, Kill Tony) (13 Dec)", [x["show"] for x in c] == ["businesswars", "allin", "rogan", "killtony"] and [x["lab"] for x in c] == ["TECH-CHILL · BUSINESS WARS", "TECH-CHILL · ALL-IN", "CHILL · JOE ROGAN", "CHILL · KILL TONY"], c)
    rec("V2 [staging] each slot shows its cover and newest episode", all(x["img"].endswith("/%s.jpg" % x["show"]) for x in c) and c[0]["t"] == "Business Wars episode 3" and c[3]["t"] == "Kill Tony episode 3", c)
    rec("V3 [staging] date and length under it, no episode total (Javier 13:53)", c and c[0]["sub"] == "6 Dec · 1h", c and c[0]["sub"])
    txt = pg.evaluate("document.querySelector('#rdf .rfscroll').innerText")
    rec("V4 [staging] no Playlists slot (Alan Mulally) and no 'Coming in' placeholders", "PLAYLIST" not in txt and "Mulally" not in txt and "Coming in" not in txt, txt[-300:])
    rec("V5 [staging] Founders is still the hero above them", pg.evaluate("!!document.querySelector('#rdf .rhhero') && document.querySelector('#rdf .rhhero').compareDocumentPosition(document.querySelector('#rdf .rhslot')) & 4"))
    # V2.3: tap a slot, the show's own page (like Founders): Now box, Backlog, All with search
    F0 = json.dumps(K.ST["s"]["lists"])
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=lenny]')||document.querySelector('#rdf .rhhero[data-show=lenny] .rhcover')).click()"); pg.wait_for_timeout(400)
    pgh = pg.evaluate("(()=>{var o=document.getElementById('rdf');return {h1:o.querySelector('h1').textContent,sub:o.querySelector('h1').nextElementSibling.textContent,img:(o.querySelector('.rfcard img')||{}).src||'',all:o.querySelector('.rfall').textContent,now:o.querySelector('.rfnow').textContent,bar:o.querySelector('.rfb1t').textContent}})()")
    rec("V6 [staging] tap Lenny: his own page, name, Tech, cover; Now 0 · All 3", pgh["h1"] == "Lenny's Podcast" and pgh["sub"] == "Tech" and pgh["img"].endswith("/lenny.jpg") and pgh["all"] == "All 3" and pgh["now"] == "Now 0" and pgh["bar"] == "Lenny's PodcastTech", pgh)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.fill("#rdf .rfq-in", "episode 2"); pg.wait_for_timeout(300)
    rec("V7 [staging] All: search finds his episode", pg.evaluate("[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.querySelector('.rftt div').textContent)") == ["Lenny's Podcast episode 2"])
    pg.fill("#rdf .rfq-in", ""); pg.wait_for_timeout(200)
    for i in (0, 1):
        pg.evaluate("document.querySelector('#rffeed .rfrow[data-id=\"lenny-%d\"] .rfq').click()" % i); pg.wait_for_timeout(300)
    pg.wait_for_timeout(2500)
    sl = K.ST["s"].get("sl", {}).get("lenny", {})
    rec("V8 [staging] → adds to his Backlog, saved on Whatbox under Lenny; Founders' lists untouched", sl.get("back") == ["lenny-0", "lenny-1"] and json.dumps(K.ST["s"]["lists"]) == F0, [sl, K.ST["s"]["lists"] == json.loads(F0)])
    pg.evaluate("document.querySelector('#rdf .rfback').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
    rec("V9 [staging] Founders' page is still Founders (its own list and Now)", pg.evaluate("document.querySelector('#rdf h1').textContent") == "Founders" and pg.evaluate("document.querySelector('#rdf .rfall').textContent").startswith("All ") and pg.evaluate("document.querySelector('#rdf .rfall').textContent") != "All 3")
    rec("V10 [staging] no page errors", not errs, errs); pg.close()
    # playlist: 2 in Lenny's Now box: the home card shows the next one, the dashes and 0/2; one played: the second one and 1/2
    pg, errs = K.go(b, "?staging", seed={"sl": {"lenny": {"now": ["lenny-0", "lenny-1"], "back": [], "at": 5}}}, top="rogan"); pg.wait_for_timeout(800)
    P = "(()=>{var b=document.querySelector('#rdf .rhslot[data-show=lenny]');return {t:b.querySelector('.rhslt').textContent,dash:b.querySelectorAll('.rhpl > div:first-child > div').length,c:(b.querySelector('.rhplc')||{}).textContent||'',other:document.querySelectorAll('#rdf .rhslot[data-show=rogan] .rhpl').length}})()"
    a1 = pg.evaluate(P)
    rec("V11 [staging] 2 in Lenny's Now: his card shows the first of them, 2 dashes and 0/2 (Rogan with none: no bar)", a1 == {"t": "Lenny's Podcast episode 3", "dash": 2, "c": "0/2", "other": 0}, a1)
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=lenny]')||document.querySelector('#rdf .rhhero[data-show=lenny] .rhcover')).click()"); pg.wait_for_timeout(400)
    rec("V12 [staging] his page's Now box has the 2, amber, 0/2", pg.evaluate("[document.querySelectorAll('#rfnowbox .rfrow').length, document.getElementById('rfcount').textContent]") == [2, "0/2"])
    pg.close()
    pg, errs = K.go(b, "?staging", seed={"sl": {"lenny": {"now": ["lenny-0", "lenny-1"], "back": [], "at": 5}}, "played": {"lenny-0": {"on": True, "at": 9}}}, top="rogan"); pg.wait_for_timeout(800)
    a2 = pg.evaluate(P)
    rec("V13 [staging] the first one played: the card moves to the next one, 1/2", a2["t"] == "Lenny's Podcast episode 2" and a2["c"] == "1/2", a2)
    # listening to a Chill show counts as fun (takes 🔥), not Tech
    pg.evaluate("(document.querySelector('#rdf .rhslot[data-show=rogan]')||document.querySelector('#rdf .rhhero[data-show=rogan] .rhcover')).click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rffeed .rfrow .rfplay').click()"); pg.wait_for_timeout(4500)
    src = pg.evaluate("document.getElementById('radioAudio').src")
    pg.evaluate("document.getElementById('radioAudio').pause()"); pg.wait_for_timeout(2500)
    pts = pg.evaluate("(()=>{var s=JSON.parse(localStorage.getItem('radiost')).pts||{},g=0,f=0;Object.keys(s).forEach(d=>Object.keys(s[d]).forEach(k=>{g+=s[d][k].g||0;f+=s[d][k].f||0}));return [g,f]})()")
    rec("V14 [staging] Rogan plays inside, and his minutes count as fun (f), not Tech (g)", src.endswith("rogan0.mp3") and pts[1] >= 2 and pts[0] == 0, [src, pts])
    rec("V15 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED, top="founders"); pg.wait_for_timeout(500)
    rec("V16 [live] live rows since 13 Dec 01:1x: Tech-Chill and Chill pairs (4 cards), no placeholders; tap opens the show", pg.evaluate("document.querySelectorAll('#rdf .rhslot').length") == 4 and "Mulally" not in pg.evaluate("document.querySelector('#rdf .rfscroll').innerText") and (pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony]').click()") or True) and (pg.wait_for_timeout(400) or True) and pg.evaluate("document.querySelector('#rdf h1').textContent") == "Kill Tony")
    rec("V17 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
