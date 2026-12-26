# layer: e2e
# V3-Fix2 item 5 (staging 6 Dec, top bar mockup v1.2): on the phone the NOW WATCHING line (⚡ right after it, Radio at the right)
# stays pinned at the top while I scroll; a hairline shows once scrolled; the line keeps live's place and size, lined up with the Radio header
# (fixed 6 Dec 23:3x after Javier's iPhone check: v1 had moved and shrunk the line); live is unchanged until Javier's go.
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
BAR = "(()=>{var l=document.querySelector('.nowlbl.nwtl');if(!l)return null;var r=l.getBoundingClientRect(),c=getComputedStyle(l),g=document.createRange();g.selectNodeContents(l.firstChild);var t=g.getBoundingClientRect(),d=l.querySelector('.rdc');var q=d?d.getBoundingClientRect():null;return {top:Math.round(r.top),h:Math.round(r.height),pos:c.position,fs:c.fontSize,ls:c.letterSpacing,tx:Math.round(t.left),ty:Math.round(t.top+t.height/2),rr:q?Math.round(q.right):null,ry:q?Math.round(q.top+q.height/2):null,sh:c.boxShadow,chip:!!l.dataset.pt,rd:!!d}})()"
RH = "(()=>{var h=document.querySelector('#rdf header');if(!h)return null;var g=document.createRange();g.selectNodeContents(h.firstElementChild.firstChild);var t=g.getBoundingClientRect(),c=getComputedStyle(h.firstElementChild),b=h.querySelector('.rhtv span').getBoundingClientRect();return {tx:Math.round(t.left),ty:Math.round(t.top+t.height/2),fs:c.fontSize,ls:c.letterSpacing,rr:Math.round(b.right),ry:Math.round(b.top+b.height/2)}})()"
def page(b, q):
    pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True); e = []; pg.on("pageerror", lambda x: e.append(str(x)))
    pg.route("**/*", lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    pg.add_init_script("localStorage.setItem('ff-profile','javier');if(!sessionStorage.getItem('seeded')){localStorage.setItem('proto2',%s);sessionStorage.setItem('seeded','1')}" % json.dumps(json.dumps(LISTS)))
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500); return pg, e
with sync_playwright() as p:
    b = p.chromium.launch()
    pg, e = page(b, "?staging")
    a = pg.evaluate(BAR)
    ok('T1 staging: the NOW WATCHING bar is pinned (sticky), 44px tall', a and a['pos'] == 'sticky' and a['h'] == 44, a)
    import radiofounders_kit as K
    rp, re_ = K.go(b, "?staging", seed=K.SEED); rh = rp.evaluate(RH)
    H = "(()=>{var sc=document.querySelector('#rdf .rfscroll'),h=sc.querySelector('.rhhdr'),r=h.getBoundingClientRect(),t=h.querySelector('.rhtv span').getBoundingClientRect(),c=getComputedStyle(h);return {pos:c.position,top:Math.round(r.top),bot:Math.round(r.bottom),tvb:Math.round(t.bottom),sh:c.boxShadow,st:sc.scrollTop}})()"
    rp.set_viewport_size({'width': 390, 'height': 420}); rp.wait_for_timeout(300); rp.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=400"); rp.wait_for_timeout(400); hs = rp.evaluate(H)
    ok('T10 Radio: after scrolling the NOW LISTENING header stays at the top, the round TV button whole inside it with room under it (not cut)', hs['pos'] == 'sticky' and hs['st'] > 100 and hs['tvb'] <= hs['bot'] - 8, hs)
    ok('T11 Radio: a hairline under the header once scrolled, like Watching', '42, 42, 45' in hs['sh'], hs)
    ok('T12 no page errors on Radio', not re_, re_); rp.close()
    ok('T2 lined up with the Radio header: same title size and spacing, same left edge, round button at the same right edge (height: see T9, the test page has an extra line above Watching that the phone hides)', rh and a['fs'] == rh['fs'] and a['ls'] == rh['ls'] and abs(a['tx'] - rh['tx']) <= 1 and abs(a['rr'] - rh['rr']) <= 1, [a, rh])
    pg.close(); pg, e = page(b, "?staging"); pg.set_viewport_size({"width": 390, "height": 480})  # 18 Dec: the page got shorter, a lower window still scrolls
    pg.mouse.wheel(0, 900); pg.wait_for_timeout(500)
    s = pg.evaluate(BAR); y = pg.evaluate("window.scrollY")
    ok('T3 after scrolling down the bar is still at the top of the screen', s and y > 300 and s['top'] == 0, [y, s])
    ok('T4 once scrolled, a hairline shows under the bar', s and '42, 42, 45' in s['sh'], s)
    ok('T5 ⚡ chip and Radio stay in the bar', s and s['chip'] and s['rd'], s)
    pg.screenshot(path='/tmp/topbar-staging.png')
    ok('T6 no page errors', not e, e); pg.close()
    pg2 = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True); pg2.route("**/*", lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
    pg2.add_init_script("localStorage.setItem('ff-profile','chrissi');localStorage.setItem('chrissi:proto2', %s);" % json.dumps(json.dumps(LISTS)))
    pg2.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg2.wait_for_timeout(2500); pg2.mouse.wheel(0, 900); pg2.wait_for_timeout(500); c = pg2.evaluate(BAR); cy = pg2.evaluate("window.scrollY"); pg2.close()
    ok('T13 Chrissi (staging): her bar is pinned too and the same 44px as mine', c and c['pos'] == 'sticky' and c['h'] == 44 and (cy < 100 or c['top'] == 0), [c, cy])
    pg, e = page(b, "")
    l = pg.evaluate(BAR)
    ok('T7 live (7 Dec, on Javier\'s go): the line is pinned like staging', l and l['pos'] == 'sticky' and l['h'] == 44, l)
    ok('T9 staging keeps live\'s place and size for the line (title, ⚡, round button)', l and all(abs(a[k] - l[k]) <= 1 for k in ('tx', 'ty', 'rr', 'ry')) and a['fs'] == l['fs'], [a, l])
    ok('T8 no page errors on live', not e, e); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed in {int(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
