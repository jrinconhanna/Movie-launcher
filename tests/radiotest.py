# layer: e2e
# Podcasts V1.1 spike (staging 6 Dec): the 📻 Radio button on ?staging opens a bare Radio test. The Founders list comes
# from Whatbox (faked here), a tap plays one episode in its own audio element with lock-screen info; live still says
# "coming soon"; Chrissi has no Radio button.
# V1.2 (6 Dec): places and played marks saved to Whatbox (faked here with the real merge) with my Jellyfin key; resume 2 s before; played at the end. The real checks (locked iPhone, mobile data) are Javier's, by hand.
import http.server, socketserver, threading, os, sys, time, json, struct
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'radio')); import state as RS  # the real merge Whatbox uses
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
EPS = [{"id": "g%d" % i, "t": "#%d Episode %d" % (i, i), "d": "2026-%02d-01" % (1 + i % 12), "len": 3723, "desc": "x", "mp3": "https://audio.test/ep%d.mp3" % i} for i in range(465, 0, -1)]
LIST = json.dumps({"show": "Founders", "cover": None, "fetched": "2026-12-06T11:55:33Z", "count": 465, "episodes": EPS})
def wav(sec=20, rate=8000):
    n = sec * rate; return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate, 1, 8) + b"data" + struct.pack("<I", n) + b"\x80" * n
WAV = wav()
def audio_route(r):  # serves the test audio with byte ranges, like a real podcast host, so it can seek
    rg = r.request.headers.get("range")
    if not rg: return r.fulfill(status=200, content_type="audio/wav", body=WAV, headers={"Accept-Ranges": "bytes"})
    a, _, z = rg.replace("bytes=", "").partition("-"); a = int(a or 0); z = int(z) if z else len(WAV) - 1
    r.fulfill(status=206, content_type="audio/wav", body=WAV[a:z + 1], headers={"Accept-Ranges": "bytes", "Content-Range": "bytes %d-%d/%d" % (a, z, len(WAV))})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def go(q="", who="javier", down=False):  # V1.3 (6 Dec): the sheet is what live opens; staging opens the Founders screen (radiofounders.py)
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort())
        pg.route("**/radio.comfypigeon.box.ca/**", (lambda r: r.fulfill(status=503, body="no")) if down else (lambda r: r.fulfill(status=200, content_type="application/json", body=LIST)))
        pg.route("**/audio.test/**", audio_route)
        pg.add_init_script("localStorage.setItem('ff-profile','%s');localStorage.removeItem('radiolog');" % who)
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    RADIO = "window.__radioTest()"  # V1.3 live (6 Dec): the Radio button opens the Founders screen; these checks open the V1.2 sheet directly
    pg, errs = go()
    has = pg.evaluate("!!document.querySelector('.nowlbl .rdc')")
    rec("R1 staging: the Radio button is there (my profile)", has)
    pg.evaluate(RADIO); pg.wait_for_timeout(1200)
    st = pg.evaluate("(()=>{var o=document.getElementById('rdtest');return o&&!o.hidden?{st:o.querySelector('#rdst').textContent,rows:[...o.querySelectorAll('.rde')].map(b=>b.textContent)}:null})()")
    rec("R2 staging: it opens the Radio test sheet", bool(st), st)
    rec("R3 the sheet says how many episodes Whatbox sent (465), newest first", st and st["st"].startswith("465 episodes · newest first"), st and st["st"])
    rec("R4 it lists the first 20, newest first (#465 on top)", st and len(st["rows"]) == 20 and st["rows"][0].startswith("#465 "), st and st["rows"][:2])
    rec("R5 each row shows date · length (1:02:03)", st and "· 1:02:03" in st["rows"][0], st and st["rows"][0])
    pg.evaluate("document.querySelectorAll('#rdtest .rde')[0].click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate("(()=>{var a=document.getElementById('radioAudio');var m=navigator.mediaSession&&navigator.mediaSession.metadata;return {src:a&&a.src,paused:a&&a.paused,t:a&&a.currentTime,video:document.querySelectorAll('#radioAudio').length,title:m&&m.title,artist:m&&m.artist,now:document.getElementById('rdnow').textContent,log:document.getElementById('rdlog').textContent,start:document.getElementById('rdstart').textContent}})()")
    rec("R6 a tap plays that episode's MP3 in its own audio element", a["src"] == "https://audio.test/ep465.mp3" and not a["paused"] and a["t"] > 0.5, a)
    rec("R7 lock-screen info: episode title and Founders", a["title"] == "#465 Episode 465" and a["artist"] == "Founders", a)
    rec("R8 the log shows the time to first sound, and the sheet shows it too", "first sound" in a["log"] and "started in" in a["start"], a)
    pg.evaluate("document.querySelector('#rdtest .rdx').click()"); pg.wait_for_timeout(800)
    k = pg.evaluate("({hidden:document.getElementById('rdtest').hidden,paused:document.getElementById('radioAudio').paused})")
    rec("R9 closing the sheet keeps it playing", k["hidden"] and not k["paused"], k)
    pg.evaluate("window.__radioTest()"); pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(400)
    lg = pg.evaluate("[document.getElementById('radioAudio').paused, localStorage.getItem('radiolog')]")
    rec("R10 Play / pause pauses it; the log is kept on the device (pause logged)", lg[0] and lg[1] and "pause" in lg[1], lg)
    rec("R11 no page errors (staging)", not errs, errs); pg.close()
    pg, errs = go(down=True); pg.evaluate("window.__radioTest()"); pg.wait_for_timeout(1200)
    m = pg.evaluate("document.getElementById('rdst').textContent")
    rec("R12 Whatbox down: the sheet says it couldn't load the list", m.startswith("Couldn’t load the list from Whatbox"), m)
    rec("R13 no page errors (Whatbox down)", not errs, errs); pg.close()
    pg, errs = go(q="")
    pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(600)
    pg.wait_for_timeout(1000)  # R14: the real Radio button
    lv = pg.evaluate("(()=>{var o=document.getElementById('rdf');return {on:!!o&&!o.hidden,h:o&&o.querySelector('h1')?o.querySelector('h1').textContent:''}})()")
    rec("R14 live (V1.3 live 6 Dec): the Radio button opens the Founders screen", lv["on"] and lv["h"] == "Founders", lv)
    rec("R15 no page errors (live)", not errs, errs); pg.close()
    pg, errs = go(who="chrissi")
    rec("R16 Chrissi: no Radio button", not pg.evaluate("!!document.querySelector('.nowlbl .rdc')"))
    rec("R17 no page errors (Chrissi)", not errs, errs); pg.close()
    # V1.2: saving, resume, played at the end (fake Whatbox /state using the real merge)
    ST = {"s": RS.empty(), "puts": [], "refuse": False}
    def state_route(r):
        q = r.request
        if q.method == "OPTIONS": return r.fulfill(status=204, body="")
        if q.headers.get("x-emby-token") != "tok-J" or ST["refuse"]: return r.fulfill(status=401, content_type="application/json", body='{"error":"not signed in"}')
        if q.method == "PUT": ST["puts"].append(json.loads(q.post_data)); ST["s"] = RS.merge(ST["s"], json.loads(q.post_data))
        r.fulfill(status=200, content_type="application/json", body=json.dumps(ST["s"]))
    def go2(key=True):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/jellyfin.test/**", lambda r: r.abort())
        pg.route("**/radio.comfypigeon.box.ca/state", state_route)
        pg.route("**/radio.comfypigeon.box.ca/founders.json", lambda r: r.fulfill(status=200, content_type="application/json", body=LIST))
        pg.route("**/audio.test/**", audio_route)
        pg.add_init_script("localStorage.setItem('ff-profile','javier');" + ("localStorage.setItem('jf_s', JSON.stringify({srv:'https://jellyfin.test',token:'tok-J',name:'javier'}));" if key else "localStorage.removeItem('jf_s');"))
        pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(2500)
        pg.evaluate("window.__radioTest()"); pg.wait_for_timeout(1500); return pg, errs
    TAP = "i=>document.querySelectorAll('#rdtest .rde')[i].click()"
    pg, errs = go2()
    pg.evaluate(TAP, 1); pg.wait_for_timeout(2500); pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(800)
    last = ST["puts"][-1] if ST["puts"] else {}
    rec("R18 pausing saves my place to Whatbox with my Jellyfin key", bool(ST["puts"]) and "g464" in last.get("p", {}) and last["p"]["g464"]["t"] > 0.5, last)
    pg.close()
    ST["s"] = RS.merge(ST["s"], {"p": {"g463": {"t": 12.0, "at": int(time.time() * 1000)}}, "played": {}})
    pg, errs = go2()
    pg.evaluate(TAP, 2); pg.wait_for_timeout(2500)
    t = pg.evaluate("document.getElementById('radioAudio').currentTime")
    rec("R19 reopened on another device: it resumes 2 s before where I stopped (12 s -> 10 s)", 9.9 <= t <= 12.6, t)
    pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.duration-2})()"); pg.wait_for_timeout(3500)
    e = pg.evaluate("({paused:document.getElementById('radioAudio').paused,src:document.getElementById('radioAudio').src,log:document.getElementById('rdlog').textContent})")
    rec("R20 played to the very end: marked played on Whatbox", ST["s"]["played"].get("g463", {}).get("on") is True, ST["s"]["played"])
    rec("R21 it stops at the end; nothing else plays", e["paused"] and e["src"].endswith("ep463.mp3") and "stopped at the end" in e["log"], e)
    rec("R22 no page errors (saving)", not errs, errs); pg.close()
    ST["refuse"] = True
    pg, errs = go2()
    pg.evaluate(TAP, 3); pg.wait_for_timeout(2500); pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(800)
    k = pg.evaluate("[JSON.parse(localStorage.getItem('radiodirty')), JSON.parse(localStorage.getItem('radiost')).p.g462]")
    rec("R23 Whatbox refuses: the place is kept on this phone, marked to send", k[0] is True and bool(k[1]) and k[1]["t"] > 0.5, k)
    ST["refuse"] = False; pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("window.__radioTest()"); pg.wait_for_timeout(2000)
    rec("R24 next time Whatbox answers, the kept place is sent", "g462" in ST["s"]["p"] and pg.evaluate("JSON.parse(localStorage.getItem('radiodirty'))") is False, list(ST["s"]["p"].keys()))
    pg.close()
    pg, errs2 = go2(key=False); n1 = len(ST["puts"])
    pg.evaluate(TAP, 4); pg.wait_for_timeout(2500); pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(800)
    rec("R25 not signed in to Jellyfin: nothing is sent, the place stays on this phone", len(ST["puts"]) == n1 and pg.evaluate("!!JSON.parse(localStorage.getItem('radiost')).p.g461"))
    rec("R26 no page errors (refused, not signed in)", not errs and not errs2, errs + errs2); pg.close()
    # V1.2 piece 3: rows say resume / played; the play bar resumes the last episode
    ST["s"] = RS.merge(ST["s"], {"p": {"g465": {"t": 752.0, "at": int(time.time() * 1000) + 5000}}, "played": {"g460": {"on": True, "at": 1}}})
    pg, errs = go2()
    rows = pg.evaluate("[...document.querySelectorAll('#rdtest .rde small')].map(x=>x.textContent)")
    rec("R27 a row I stopped in says where it resumes (12:32 -> resume at 12:30)", "resume at 12:30" in rows[0], rows[:1])
    rec("R28 a played row says ✓ played (and is faded)", "✓ played" in rows[5] and pg.evaluate("document.querySelectorAll('#rdtest .rde')[5].classList.contains('rdpl')"), rows[5])
    bar = pg.evaluate("[document.getElementById('rdnow').textContent, document.getElementById('rdstart').textContent]")
    rec("R29 the play bar offers the episode I was last in (Last: #465 …, resume at 12:30)", bar[0].startswith("Last: #465") and "12:30" in bar[1], bar)
    pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(2500)
    a = pg.evaluate("[document.getElementById('radioAudio').src, document.getElementById('rdlog').textContent]")
    rec("R30 Play / pause with nothing loaded resumes that episode at 12:30 (the test audio is 20 s, so only the choice is checked)", a[0].endswith("ep465.mp3") and "tap: #465 Episode 465 (resume at 12:30)" in a[1], a[0])
    rec("R31 no page errors (rows and play bar)", not errs, errs); pg.close()
    # V1.2 fix: coming back to the page fetches my places again
    pg, errs = go2()
    ST["s"] = RS.merge(ST["s"], {"p": {"g459": {"t": 209.0, "at": int(time.time() * 1000) + 9000}}, "played": {}})
    before = pg.evaluate("[...document.querySelectorAll('#rdtest .rde small')][6].textContent")
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1500)
    after = pg.evaluate("[...document.querySelectorAll('#rdtest .rde small')][6].textContent")
    rec("R32 saved on the iPhone while the Mac page was open: coming back to the Mac page shows it (resume at 3:27)", "resume" not in before and "resume at 3:27" in after, [before, after])
    rec("R33 no page errors (coming back)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
