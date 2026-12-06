# layer: e2e
# Podcasts V1.1 spike (staging 6 Dec): the 📻 Radio button on ?staging opens a bare Radio test. The Founders list comes
# from Whatbox (faked here), a tap plays one episode in its own audio element with lock-screen info; live still says
# "coming soon"; Chrissi has no Radio button. The real checks (locked iPhone, mobile data) are Javier's, by hand.
import http.server, socketserver, threading, os, time, json, struct
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def go(q="?staging", who="javier", down=False):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort())
        pg.route("**/radio.comfypigeon.box.ca/**", (lambda r: r.fulfill(status=503, body="no")) if down else (lambda r: r.fulfill(status=200, content_type="application/json", body=LIST)))
        pg.route("**/audio.test/**", lambda r: r.fulfill(status=200, content_type="audio/wav", body=WAV))
        pg.add_init_script("localStorage.setItem('ff-profile','%s');localStorage.removeItem('radiolog');" % who)
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    pg, errs = go()
    has = pg.evaluate("!!document.querySelector('.nowlbl .rdc')")
    rec("R1 staging: the Radio button is there (my profile)", has)
    pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1200)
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
    pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('rdpp').click()"); pg.wait_for_timeout(400)
    lg = pg.evaluate("[document.getElementById('radioAudio').paused, localStorage.getItem('radiolog')]")
    rec("R10 Play / pause pauses it; the log is kept on the device (pause logged)", lg[0] and lg[1] and "pause" in lg[1], lg)
    rec("R11 no page errors (staging)", not errs, errs); pg.close()
    pg, errs = go(down=True); pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1200)
    m = pg.evaluate("document.getElementById('rdst').textContent")
    rec("R12 Whatbox down: the sheet says it couldn't load the list", m.startswith("Couldn’t load the list from Whatbox"), m)
    rec("R13 no page errors (Whatbox down)", not errs, errs); pg.close()
    pg, errs = go(q="")
    pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(600)
    lv = pg.evaluate("({sheet:!!document.getElementById('rdtest'),toast:(document.getElementById('toast')||{}).textContent})")
    rec("R14 live: the Radio button still says it's coming soon, no test sheet", not lv["sheet"] and "coming soon" in (lv["toast"] or ""), lv)
    rec("R15 no page errors (live)", not errs, errs); pg.close()
    pg, errs = go(who="chrissi")
    rec("R16 Chrissi (staging): no Radio button", not pg.evaluate("!!document.querySelector('.nowlbl .rdc')"))
    rec("R17 no page errors (Chrissi)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
