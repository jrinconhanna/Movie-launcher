# layer: e2e
# Podcasts V1.4 (6 Dec): listening and saving, on the real Radio screens (moved here from the V1.2 sheet's radiotest.py, now removed),
# plus search in All. Places and played marks on Whatbox with my Jellyfin key; resume 2 s before; played at the end and stop;
# refused or not signed in: kept on the phone; lock-screen info; Whatbox down; Chrissi has no Radio.
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
JENSEN = "497d58c6-ad43-11f0-864d-bff3f4ddb337"; ELON = "aef7de2c-81d5-11f0-8fa2-a3b724b9d80b"
PLAYF = "i=>document.querySelectorAll('#rfnowbox .rfrow .rfplay')[i].click()"
def founders(pg): pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", fresh=True, top="founders"); founders(pg)
    pg.evaluate(PLAYF, 0); pg.wait_for_timeout(2500)
    m = pg.evaluate("(()=>{var x=navigator.mediaSession&&navigator.mediaSession.metadata;return x?[x.title,x.artist]:null})()")
    rec("P1 lock screen shows the episode title and Founders", m == ["#403 How Jensen Works", "Founders"], m)
    pg.evaluate("document.querySelector('#rfbar .rfpp').click()"); pg.wait_for_timeout(800)
    last = K.ST["puts"][-1] if K.ST["puts"] else {}
    rec("P2 pausing saves my place to Whatbox with my Jellyfin key", JENSEN in last.get("p", {}) and last["p"][JENSEN]["t"] > 0.5, last.get("p"))
    pg.close()
    K.ST["s"] = K.RS.merge(K.ST["s"], {"p": {ELON: {"t": 12.0, "at": int(time.time() * 1000) + 5000}}})
    s0 = K.ST["s"]
    pg, errs2 = K.go(b, "?staging", seed=s0, top="founders"); founders(pg)
    meta = pg.evaluate("document.querySelectorAll('#rfnowbox .rfrow')[1].textContent")
    rec("P3 a row I stopped in says resume at (12 s → 0:10)", "resume at 0:10" in meta, meta)
    pg.evaluate(PLAYF, 1); pg.wait_for_timeout(2500)
    t = pg.evaluate("document.getElementById('radioAudio').currentTime")
    rec("P4 saved on another device: it resumes 2 s before where I stopped (12 s → 10 s)", 9.9 <= t <= 12.8, t)
    pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.duration-2})()"); pg.wait_for_timeout(3500)
    e = pg.evaluate("[document.getElementById('radioAudio').paused, document.getElementById('radioAudio').src]")
    rec("P5 played to the very end: marked played on Whatbox", K.ST["s"]["played"].get(ELON, {}).get("on") is True, K.ST["s"]["played"])
    rec("P6 it stops at the end; nothing else plays", e[0] and e[1].endswith("aef7de2c.mp3"), e)
    rec("P7 no page errors (playing, saving)", not errs and not errs2, errs + errs2); pg.close()
    # Whatbox refuses: kept on the phone, sent next time
    st = K.state_route
    K.state_route = lambda r: r.fulfill(status=401, body="{}") if r.request.method != "OPTIONS" else r.fulfill(status=204, body="")
    pg, errs = K.go(b, "?staging", seed=K.ST["s"], top="founders"); founders(pg)
    rec("P8a a new phone while Whatbox refuses: my starred are not moved over (it waits for Whatbox)", pg.evaluate("document.querySelectorAll('#rfnowbox .rfrow').length") == 0)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelectorAll('#rffeed .rfrow .rfplay')[2].click()"); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('#rfbar .rfpp').click()"); pg.wait_for_timeout(800)
    k = pg.evaluate("[JSON.parse(localStorage.getItem('radiodirty')), (JSON.parse(localStorage.getItem('radiost')).p||{})['27066cd2-b92e-11f0-9dc5-9381e59b6094']]")
    rec("P8 Whatbox refuses: the place is kept on this phone, marked to send", k[0] is True and bool(k[1]), k)
    K.state_route = st; pg.unroute("**/radio.comfypigeon.box.ca/state"); pg.route("**/radio.comfypigeon.box.ca/state", st); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(2000)
    rec("P9 next time Whatbox answers, the kept place is sent", "27066cd2-b92e-11f0-9dc5-9381e59b6094" in K.ST["s"]["p"] and pg.evaluate("JSON.parse(localStorage.getItem('radiodirty'))") is False)
    pg.close()
    # search in All
    pg, errs = K.go(b, "?staging", seed=K.ST["s"], top="founders"); founders(pg)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
    pg.locator("#rfsearch input").fill("ELON"); pg.wait_for_timeout(300)
    rows = pg.evaluate("[...document.querySelectorAll('#rffeed .rfrow')].map(x=>x.dataset.id)")
    rec("P10 search all episodes: “ELON” finds How Elon Works (any case), and only it", rows == [ELON], rows)
    rec("P11 the keyboard stays: the search box keeps focus while typing", pg.evaluate("document.activeElement && document.activeElement.classList.contains('rfq-in')"))
    pg.locator("#rfsearch input").fill("zzz"); pg.wait_for_timeout(200)
    rec("P12 nothing matches: it says so", "No episode matches" in pg.evaluate("document.getElementById('rffeed').textContent"))
    pg.locator("#rfsearch input").fill(""); pg.wait_for_timeout(200)
    rec("P13 empty search: every episode again (26)", pg.evaluate("document.querySelectorAll('#rffeed .rfrow').length") == 26)
    rec("P14 no page errors (search)", not errs, errs); pg.close()
    # not signed in to Jellyfin: nothing sent
    n0 = len(K.ST["puts"])
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/radio.comfypigeon.box.ca/state", K.state_route)
    pg.route("**/radio.comfypigeon.box.ca/founders.json", lambda r: r.fulfill(status=200, content_type="application/json", body=K.LIST)); pg.route("**/audio.test/**", K.audio_route); pg.route("**/img.test/**", lambda r: r.fulfill(status=200, content_type="image/png", body=K.PNG))
    pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.removeItem('jf_s');")
    pg.goto(f"http://127.0.0.1:{K.P}/index.html?staging"); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    rec("P15 not signed in to Jellyfin: nothing is sent to Whatbox", len(K.ST["puts"]) == n0)
    rec("P16 no page errors (not signed in)", not errs, errs); pg.close()
    # Whatbox down
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/radio.comfypigeon.box.ca/**", lambda r: r.fulfill(status=503, body="no"))
    pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('jf_s', JSON.stringify({srv:'https://jellyfin.test',token:'tok-J',name:'javier'}));")
    pg.goto(f"http://127.0.0.1:{K.P}/index.html?staging"); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
    rec("P17 Whatbox down: Radio says it couldn’t load the list", "Couldn’t load the list from Whatbox" in pg.evaluate("document.getElementById('rdf').textContent"))
    rec("P18 no page errors (Whatbox down)", not errs, errs); pg.close()
    # Chrissi
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.add_init_script("localStorage.setItem('ff-profile','chrissi');"); pg.goto(f"http://127.0.0.1:{K.P}/index.html?staging"); pg.wait_for_timeout(2500)
    rec("P19 Chrissi: no Radio button", not pg.evaluate("!!document.querySelector('.nowlbl .rdc')"))
    rec("P20 no page errors (Chrissi)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
