# Shared test kit for the Radio checks (V1.4): fake Whatbox (list, state with the real merge), fake audio with byte ranges.
import http.server, socketserver, threading, os, sys, json, struct
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'radio')); import state as RS
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
    def do_GET(s):  # 1 Jan 2027: OLDBOOK serves the page with Rules of Flow (5/27) still in Reading, for the checks of the tick, points and bar written on it; mf01 checks the real books
        if not (OLDBOOK and s.path.split("?")[0] == "/index.html"): return super().do_GET()
        t = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(); a = "function mfOn() { return STAGE || MF01; }"; assert t.count(a) == 1
        t = t.replace(a, "function mfOn() { return false; }").encode(); s.send_response(200); s.send_header("Content-Type", "text/html; charset=utf-8"); s.send_header("Content-Length", str(len(t))); s.end_headers(); s.wfile.write(t)
OLDBOOK = False
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
STAR = [("497d58c6-ad43-11f0-864d-bff3f4ddb337", "#403 How Jensen Works", "2025-10-20", 3300), ("aef7de2c-81d5-11f0-8fa2-a3b724b9d80b", "#399 How Elon Works", "2025-08-25", 5580),
        ("27066cd2-b92e-11f0-9dc5-9381e59b6094", "#404 How Larry Ellison Thinks", "2025-11-04", 3720), ("a190e8b0-70db-11f0-a7ce-4378a1959ae3", "#397 Jiro Ono", "2025-08-04", 2460),
        ("529f4e80-f26e-11f0-8916-431f4182f962", "The Singular Life of Rick Rubin", "2026-01-16", 4800), ("cbf381ac-82bb-4a57-8ce7-89867034c49d", "#328 Tom Murphy", "2023-11-22", 2520)]
EPS = [{"id": a, "t": t, "d": d, "len": l, "desc": "About " + t, "mp3": "https://audio.test/%s.mp3" % a[:8]} for a, t, d, l in STAR] + [{"id": "g%d" % i, "t": "#%d Episode %d" % (i, i), "d": "2024-%02d-01" % (1 + i % 12), "len": 1800, "desc": "x", "mp3": "https://audio.test/ep%d.mp3" % i} for i in range(20, 0, -1)]
LIST = json.dumps({"show": "Founders", "cover": "https://img.test/founders.jpg", "fetched": "2026-12-06T20:00:00Z", "count": len(EPS), "episodes": EPS})
SEED = None
# V2.2: one fake list per show (Lenny, Rogan, Kill Tony), newest first
SHOWS = {sid: {"id": sid, "show": nm, "slot": sl, "cover": "https://img.test/%s.jpg" % sid, "count": 3, "episodes": [
    {"id": "%s-%d" % (sid, i), "t": "%s episode %d" % (nm, 3 - i), "d": "2026-12-0%d" % (6 - i), "len": 3600 + 600 * i, "desc": "", "mp3": "https://audio.test/%s%d.mp3" % (sid, i)} for i in range(3)]}
    for sid, nm, sl in (("lenny", "Lenny's Podcast", "Tech"), ("rogan", "The Joe Rogan Experience", "Chill"), ("killtony", "Kill Tony", "Sleep"), ("businesswars", "Business Wars", "Tech-Chill"), ("allin", "All-In", "Tech-Chill"))}
YT = {"lennyyt": {"show": "lenny", "videos": {"lenny-0": {"v": "vidL0", "d": 3600}, "lenny-1": {"v": "vidL1", "d": 4200}}},  # V3.1: Lenny's videos
      "killtonyytnext": {"show": "killtony", "videos": {"killtony-0": {"v": "vidK0", "d": 3600}}},  # 8 Dec: a list on staging only (ytnext)
      "roganytnext": {"show": "rogan", "videos": {"rogan-0": {"v": "vidR0", "d": 40}}},
      "foundersytnext": {"show": "founders", "videos": {"497d58c6-ad43-11f0-864d-bff3f4ddb337": {"v": "vidF0", "d": 60}}}}  # 8 Dec V3.3: Founders on staging only, same length as the audio (no ads)  # 8 Dec: Rogan's video 40 s vs the 60 s fake audio (ads in the audio)
YTAPI = "window.__ytMade=0;window.__ytCalls=[];window.YT={Player:function(id,o){var me=this;window.__ytMade++;window.__yt=o;this.getCurrentTime=function(){return 30.5};this.getPlayerState=function(){return window.__ytState===undefined?1:window.__ytState};['playVideo','pauseVideo','mute','unMute'].forEach(function(k){me[k]=function(){window.__ytCalls.push(k)}});this.seekTo=function(x){window.__ytCalls.push('seekTo:'+x)};this.destroy=function(){window.__ytGone=1};var el=document.getElementById(id);if(el)el.textContent='player '+o.videoId;setTimeout(function(){o.events&&o.events.onReady&&o.events.onReady({target:me})},50)}};if(window.onYouTubeIframeAPIReady)window.onYouTubeIframeAPIReady();"
def shows_route(r):
    sid = r.request.url.rsplit("/", 1)[-1].replace(".json", "")
    if sid in YT: return r.fulfill(status=200, content_type="application/json", body=json.dumps(YT[sid]))
    if sid in SHOWS: return r.fulfill(status=200, content_type="application/json", body=json.dumps(SHOWS[sid]))
    r.fulfill(status=404, body="{}")
def wav(sec=60, rate=8000):
    n = sec * rate; return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate, 1, 8) + b"data" + struct.pack("<I", n) + b"\x80" * n
WAV = wav()
PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")
def audio_route(r):
    rg = r.request.headers.get("range")
    if not rg: return r.fulfill(status=200, content_type="audio/wav", body=WAV, headers={"Accept-Ranges": "bytes"})
    a, _, z = rg.replace("bytes=", "").partition("-"); a = int(a or 0); z = int(z) if z else len(WAV) - 1
    r.fulfill(status=206, content_type="audio/wav", body=WAV[a:z + 1], headers={"Accept-Ranges": "bytes", "Content-Range": "bytes %d-%d/%d" % (a, z, len(WAV))})
ST = {"s": RS.empty(), "puts": []}
def state_route(r):
    q = r.request
    if q.method == "OPTIONS": return r.fulfill(status=204, body="")
    if q.headers.get("x-emby-token") != "tok-J": return r.fulfill(status=401, body="{}")
    if q.method == "PUT": ST["puts"].append(json.loads(q.post_data)); ST["s"] = RS.merge(ST["s"], json.loads(q.post_data))
    r.fulfill(status=200, content_type="application/json", body=json.dumps(ST["s"]))
BOOKS = None
def go(b, q="?staging", seed=None, fresh=False, top=None, empty=False, line0=False):
    if seed is not None: ST["s"] = RS.merge(RS.empty(), seed)
    else: ST["s"] = RS.empty()
    if not empty:  # 21 Dec: a show with nothing in Now shows "Add an episode" on home, so each show starts with its newest in Now (empty=True: nothing in Now)
        for sid in SHOWS: ST["s"]["sl"].setdefault(sid, {"now": [sid + "-0"], "back": [], "at": 1})
    pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/jellyfin.test/**", lambda r: r.abort())
    pg.route("**/radio.comfypigeon.box.ca/state", state_route)
    if BOOKS != "file": pg.route("**/data/books.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(BOOKS)) if BOOKS else r.fulfill(status=404, body=""))  # 2 Jan: the list from his Library page changes with it, so tests use the one in the code unless they say "file"
    pg.route("**/radio.comfypigeon.box.ca/founders.json", lambda r: r.fulfill(status=200, content_type="application/json", body=LIST))
    pg.route("**/radio.comfypigeon.box.ca/shows/*", shows_route)
    pg.route("**/www.youtube.com/iframe_api*", lambda r: r.fulfill(status=200, content_type="text/javascript", body=YTAPI))
    pg.route("**/audio.test/**", audio_route); pg.route("**/img.test/**", lambda r: r.fulfill(status=200, content_type="image/png", body=PNG))
    if fresh: pg.add_init_script("if(!sessionStorage.getItem('fr')){localStorage.removeItem('radiost');localStorage.removeItem('radiodirty');sessionStorage.setItem('fr','1')}")
    if line0: pg.add_init_script("localStorage.setItem('firezero', JSON.stringify({day:'2026-12-01',g:0,f:0,gf:0}))")  # 24 Dec: a device that already has its starting line; a brand-new one sometimes takes today's minutes as its line (Podcasts Bugs 9)
    if top: pg.add_init_script("localStorage.setItem('radiotop', JSON.stringify(%r))" % top)  # 13 Dec: which show is on the top card
    pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('jf_s', JSON.stringify({srv:'https://jellyfin.test',token:'tok-J',name:'javier'}));")
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800); return pg, errs
