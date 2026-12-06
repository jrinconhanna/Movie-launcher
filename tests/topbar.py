# layer: e2e
# V3-Fix2 item 5 (staging 6 Dec, top bar mockup v1.2): on the phone the NOW WATCHING line (⚡ right after it, Radio at the right)
# stays pinned at the top while I scroll; a hairline shows once scrolled; live is unchanged until Javier's go.
import os, sys, json, time, threading, socketserver, http.server
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
lib = json.load(open(ROOT + '/library.json'))['items']; tv = [x for x in lib if x['key'].startswith('tv|')]
LISTS = {"lists": {"Tech": [], "Playlists": [], "Docu-series": [], "Series": ["i:" + x['key'] for x in tv[:8]], "Movies": [], "Other": []}, "lay": "x11b", "chip": "Series"}
R = []; T0 = time.time()
def ok(n, c, m=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ('' if c else '  ' + str(m)))
BAR = "(()=>{var l=document.querySelector('.nowlbl.nwtl');if(!l)return null;var r=l.getBoundingClientRect(),c=getComputedStyle(l);return {top:Math.round(r.top),h:Math.round(r.height),pos:c.position,fs:c.fontSize,line:c.borderBottomColor,chip:!!l.dataset.pt,rd:!!l.querySelector('.rdc')}})()"
def page(b, q):
    pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True); e = []; pg.on("pageerror", lambda x: e.append(str(x)))
    pg.route("**/*", lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    pg.add_init_script("localStorage.setItem('ff-profile','javier');if(!sessionStorage.getItem('seeded')){localStorage.setItem('proto2',%s);sessionStorage.setItem('seeded','1')}" % json.dumps(json.dumps(LISTS)))
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500); return pg, e
with sync_playwright() as p:
    b = p.chromium.launch()
    pg, e = page(b, "?staging")
    a = pg.evaluate(BAR)
    ok('T1 staging: the NOW WATCHING bar is pinned (sticky) and thin (44px)', a and a['pos'] == 'sticky' and a['h'] == 44, a)
    ok('T2 the title is the smaller 13px from the mockup', a and a['fs'] == '13px', a)
    pg.mouse.wheel(0, 900); pg.wait_for_timeout(500)
    s = pg.evaluate(BAR); y = pg.evaluate("window.scrollY")
    ok('T3 after scrolling down the bar is still at the top of the screen', s and y > 300 and s['top'] == 0, [y, s])
    ok('T4 once scrolled, a hairline shows under the bar', s and s['line'] != 'rgba(0, 0, 0, 0)', s)
    ok('T5 ⚡ chip and Radio stay in the bar', s and s['chip'] and s['rd'], s)
    pg.screenshot(path='/tmp/topbar-staging.png')
    ok('T6 no page errors', not e, e); pg.close()
    pg, e = page(b, "")
    l = pg.evaluate(BAR)
    ok('T7 live unchanged: the line is not pinned', l and l['pos'] != 'sticky', l)
    ok('T8 no page errors on live', not e, e); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed in {int(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
