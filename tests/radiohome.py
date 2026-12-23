# layer: e2e
# Podcasts V1.4 (staging 6 Dec): Radio home copied from the mockup. NOW LISTENING with the fire chip and the TV button; Founders hero
# (real cover, date, title, dashes and count, Play · time, video: coming soon); 4 dashed slots; cover opens Founders, its back comes home;
# listening Tech earns 2 fire per minute (skips earn nothing); This week popup. Live (V1.3) opens the Founders screen straight away.
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=K.SEED)
    h = pg.evaluate("""(()=>{var o=document.getElementById('rdf'),hd=o.querySelector('header'),hr=o.querySelector('.rhhero:not(.off)');return {lab:hd.firstElementChild.firstChild.textContent,fire:o.querySelector('.rhfire').textContent,tv:!!o.querySelector('.rhtv'),
      img:hr&&hr.querySelector('.rhcover img')?hr.querySelector('.rhcover img').getAttribute('src'):'',date:hr?hr.querySelector('h1').previousElementSibling.textContent:'',title:hr?hr.querySelector('h1').textContent:'',sub:hr?hr.querySelector('h1').nextElementSibling.textContent:'',
      cnt:hr.querySelector('.rhcount').textContent,play:hr.querySelector('.rhplay').textContent,video:!!o.querySelector('.rhvideo'),slots:[...o.querySelectorAll('.rfscroll > div[style*=dashed]')].map(x=>x.innerText.split('\\n')[0]),
      bg:getComputedStyle(hr).backgroundColor,bd:getComputedStyle(hr).borderTopColor,rad:getComputedStyle(hr).borderTopLeftRadius,bar1:document.getElementById('rfbar1').classList.contains('show'),bar:document.getElementById('rfbar').hidden}})()""")
    rec("H1 staging: Radio opens Radio home: NOW LISTENING, a fire chip, the TV button", h["lab"] == "NOW LISTENING" and h["fire"].startswith("\U0001F525") and h["tv"], h)
    rec("H2 Founders is the hero: real cover, label TECH · FOUNDERS on top, title, date · length below (12 Dec, mockup v1.2), #3a3a3e, light border, 22px", h["img"] == "https://img.test/founders.jpg" and h["date"] == "TECH · FOUNDERS" and h["title"] == "#403 How Jensen Works" and h["sub"] == "20 Oct · 55m" and h["bg"] == "rgb(58, 58, 62)" and h["bd"] == "rgb(207, 207, 207)" and h["rad"] == "22px", h)
    rec("H3 the hero counts Now (0/3) and offers Play · 55m and the video button", h["cnt"] == "0/3" and h["play"] == "Play · 55m" and h["video"], h)
    rec("H4 staging (12 Dec): no dashed slots; below the top card: Tech-Chill (Business Wars, All-In) and Chill (Rogan, Kill Tony) rows, Lenny swipes on top", h["slots"] == [] and pg.evaluate("[...document.querySelectorAll('#rdf .rhslot')].map(b=>b.dataset.show).join()") == "businesswars,allin,rogan,killtony", h["slots"])
    rec("H5 no Founders bar; the play bar always shows on Radio home (13 Dec)", not h["bar1"] and not h["bar"], h)
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate("[document.getElementById('radioAudio').src, document.getElementById('radioAudio').paused, document.querySelector('#rdf .rhhero:not(.off) .rhplay').textContent]")
    rec("H7 Play plays the top of Now (Jensen); the button turns to Pause · time left", a[0].endswith("497d58c6.mp3") and not a[1] and a[2].startswith("Pause ·"), a)
    pg.wait_for_timeout(4200); pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(600)
    rec("H10 Pause pauses it", pg.evaluate("document.getElementById('radioAudio').paused"))
    G = "(()=>{var s=JSON.parse(localStorage.getItem('radiost')).pts||{},n=0;Object.keys(s).forEach(d=>Object.keys(s[d]).forEach(k=>n+=s[d][k].g||0));return n})()"
    secs = pg.evaluate(G)
    rec("H8 listening is counted as Tech (Growth) seconds for today, saved with the place", secs >= 3, secs)
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.currentTime+20})()"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhplay').click()"); pg.wait_for_timeout(600)
    secs2 = pg.evaluate(G)
    rec("H9 skipping 20 s ahead earns nothing (only the time actually heard counts)", secs2 - secs <= 4, [secs, secs2])
    K.ST["s"] = K.RS.merge(K.ST["s"], {"pts": {"other": {__import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d"): {"g": 600, "f": 120}}}})  # another device today (Madrid; 8 Dec the chip is this week): 10 min Tech, 2 min fun
    base = pg.evaluate("Math.floor(" + G + "/60)*2")
    pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
    fire = pg.evaluate("document.querySelector('#rdf .rhfire').textContent")
    rec("H11 the fire chip adds another device: its 10 min Tech (+20) minus 2 min fun (-2) on top of this one's", fire == "\U0001F525 " + str(base + 18), [fire, base])
    pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300)
    wk = pg.evaluate("(()=>{var p=document.getElementById('rhweek');return p?p.innerText:''})()")
    rec("H12 tap the fire chip: This week with Tech, Tech-Chill and Chill minutes (12 Dec)", "This week" in wk and "Tech-Chill" in wk and "Chill" in wk, wk)
    pg.evaluate("document.querySelector('#rhweek .rhwx').click()"); pg.wait_for_timeout(200)
    rec("H13 ✕ closes it", not pg.evaluate("!!document.getElementById('rhweek')"))
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
    rec("H14 tap the cover: the Founders screen", pg.evaluate("document.querySelector('#rdf h1') && document.querySelector('#rdf h1').textContent==='Founders'"))
    pg.evaluate("document.querySelector('#rdf .rfscroll .rfback').click()"); pg.wait_for_timeout(300)
    rec("H15 Founders' ‹ comes back to Radio home", pg.evaluate("!!document.querySelector('#rdf .rhhero:not(.off)')"))
    pg.evaluate("document.querySelector('#rdf .rhtv').click()"); pg.wait_for_timeout(300)
    rec("H16 the TV button goes back to Watching", pg.evaluate("document.getElementById('rdf').hidden"))
    rec("H17 no page errors (staging)", not errs, errs); pg.close()
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [], "back": [], "at": 5}}, fresh=True)
    rec("H18 nothing in Now: the top card says Add an episode (21 Dec) and opens Founders", "Nothing in Now" in pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').textContent"))
    pg.close(); pg, errs = K.go(b, "?staging", seed=K.SEED, fresh=True)
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhvideo').click()"); pg.wait_for_timeout(500)
    rec("H6 the video button opens the top episode's video (8 Dec V1-Fix1; it has one in the kit; before: Video is coming soon)", pg.evaluate("(()=>{var o=document.getElementById('rdvid');return !!o && !o.classList.contains('off')})()"))
    pg.evaluate("var x=document.querySelector('#rdvid .rdvb');x&&x.click()"); pg.wait_for_timeout(300); pg.evaluate("var a=document.getElementById('radioAudio');a&&a.pause()")
    rec("H6b no page errors", not errs, errs)
    pg.close()
    # 6 Dec fix: a new device with lists already on Whatbox never moves the starred over them
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": ["g5"], "back": ["g6"], "at": 5}}, fresh=True); pg.wait_for_timeout(800)
    rec("H21 a new device: my lists on Whatbox stay; the starred are not moved over them", K.ST["s"]["lists"]["now"] == ["g5"] and K.ST["s"]["lists"]["back"] == ["g6"], K.ST["s"]["lists"])
    pg.close()
    # 6 Dec (Javier): the Radio header matches the Watching header: same type, chip, spacing, button place, gap to the card
    # (6 Dec 23:3x: y is where the content starts, so the pinned Watching bar's own padding (V3-Fix2 item 5) doesn't count)
    pg, errs = K.go(b, "?staging", seed=K.SEED, fresh=True)
    M = """(()=>{function m(e,ps,pt){var r=e.getBoundingClientRect(),c=getComputedStyle(e,ps||null);return {x:Math.round(r.x),y:Math.round(r.y+(pt?parseFloat(c.paddingTop||0):0)),r:Math.round(r.right),fs:c.fontSize,fw:c.fontWeight,ls:c.letterSpacing,lh:c.lineHeight,pd:c.padding,col:c.color,bd:c.borderTopColor,bg:c.backgroundColor}}
      var o=document.getElementById('rdf');if(!o.hidden)return {lab:m(o.querySelector('header > div'),null,1),chip:m(o.querySelector('.rhfire')),tv:m(o.querySelector('.rhtv span')),card:m(o.querySelector('.rhhero:not(.off)'))};
      var l=document.querySelector('.nowlbl.nwtl');return {lab:m(l,null,1),chip:m(l,'::after'),tv:m(l.querySelector('.rdc')),card:m(document.querySelector('.nowc'))}})()"""
    r = pg.evaluate(M); pg.evaluate("document.querySelector('#rdf .rhtv').click()"); pg.wait_for_timeout(500)
    pg.add_style_tag(content=".conn{display:none!important}"); pg.wait_for_timeout(200); w = pg.evaluate(M)  # the Trakt line is hidden on my phone (connected)
    same = lambda a, b, ks: all(r[a][k] == w[b][k] for k in ks)
    ok = (same("lab", "lab", ["y", "x", "fs", "fw", "ls"]) and same("chip", "chip", ["fs", "fw", "lh", "pd", "col", "bd", "bg"])
          and same("tv", "tv", ["y", "r"]) and r["card"]["y"] == w["card"]["y"] and r["card"]["x"] == w["card"]["x"])
    rec("H22 the Radio header matches Watching: label, chip, TV button place, gap to the card", ok, [r, w]); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED)
    rec("H19 live (V1.4 live 7 Dec): Radio opens Radio home (NOW LISTENING, the Founders hero)", pg.evaluate("!!document.querySelector('#rdf .rhhero:not(.off)') && !!document.querySelector('#rdf .rhhdr')"))
    rec("H20 no page errors (live)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
