# V3.5 Icebox on Next (staging), copied from mockup v1.2
# layer: e2e
import json,http.server,socketserver,threading,sys,time
from playwright.sync_api import sync_playwright
ROOT='/home/claude/movie-launcher'
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a): pass
srv=socketserver.TCPServer(("127.0.0.1",0),Q);P=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
lib=json.load(open(ROOT+'/library.json'))['items']; tv=[x for x in lib if x['key'].startswith('tv|')]
# 6 Dec: the 13th series is used as the 'one too many'; pick one whose name isn't part of another series' name ("Star Trek" also matched "Star Trek: The Next Generation" after the library update)
OUT_I=next(i for i in range(12,len(tv)) if not any(tv[i]['title'] in y['title'] and y is not tv[i] for y in tv))
R=[];T0=time.time()
def ok(n,c,m=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(m)))
def st(n): return {"lists":{"Tech":[],"Playlists":[],"Docu-series":[],"Series":["i:"+x['key'] for x in tv[:n]],"Movies":[],"Other":[]},"lay":"x11b","chip":"Series"}
def page(b,n,q='?staging',extra=''):
    pg=b.new_page(viewport={'width':390,'height':844}); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route("**/api.trakt.tv/**",lambda r:r.abort())
    pg.add_init_script("if(!sessionStorage.getItem('seeded')){localStorage.setItem('proto2',%s);sessionStorage.setItem('seeded','1')}"%json.dumps(json.dumps(st(n)))+extra)
    pg.goto(f"http://127.0.0.1:{P}/index.html"+q); pg.wait_for_timeout(2500)
    pg.locator('nav button:has-text("Next"), button:has-text("Next")').first.click(); pg.wait_for_timeout(800); return pg,e
VIS="[...document.querySelectorAll('.p2list .p2n:not(.live)')].filter(r=>r.offsetParent).length"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg,e=page(b,10)  # 2 on Watching + 8 waiting
    seps=pg.evaluate("[...document.querySelectorAll('.p2list .p2sep')].map(s=>s.textContent)")
    ok('I1 "Waiting" is now "Up next", plus the Icebox line','Up next' in seps and not any('Waiting' in x for x in seps) and any('Icebox' in x for x in seps),seps)
    ok('I2 Icebox closed by default: only 5 waiting rows show',pg.evaluate(VIS)==5,pg.evaluate(VIS))
    ok('I3 Icebox line sits right after the 5th Up next row',pg.evaluate("(()=>{var W=[...document.querySelectorAll('.p2list .p2n:not(.live)')];return W[4].nextElementSibling.classList.contains('ice')})()"))
    ok('I4 Icebox line is dashed, no count',pg.evaluate("getComputedStyle(document.querySelector('.p2sep.ice')).borderTopStyle")=='dashed' and not any(c.isdigit() for c in pg.locator('.p2sep.ice').inner_text()))
    pg.locator('.p2sep.ice').click(); pg.wait_for_timeout(200)
    ok('I5 tap opens it: all 8 waiting show',pg.evaluate(VIS)==8)
    pg.reload(); pg.wait_for_timeout(2500); pg.locator('button:has-text("Next")').first.click(); pg.wait_for_timeout(800)
    ok('I6 stays open after reload',pg.evaluate(VIS)==8)
    pg.locator('.p2sep.ice').click(); pg.wait_for_timeout(200)
    ok('I7 tap again closes it',pg.evaluate(VIS)==5)
    first_iced=pg.evaluate("document.querySelectorAll('.p2list .p2n.iced')[0].dataset.id")
    pg.evaluate("(()=>{var p=JSON.parse(localStorage.getItem('proto2'));var L=p.lists.Series;L.splice(3,1);localStorage.setItem('proto2',JSON.stringify(p))})()")
    pg.reload(); pg.wait_for_timeout(2500); pg.locator('button:has-text("Next")').first.click(); pg.wait_for_timeout(800)
    ok('I8 an Up next item leaves: the top Icebox item moves up by itself',pg.evaluate("(()=>{var W=[...document.querySelectorAll('.p2list .p2n:not(.live)')];return W[4].dataset.id})()")==first_iced)
    ok('I9 no page errors',not e,e); pg.close()
    # Full: 2 Watching + 10 waiting
    pg,e=page(b,12)
    pg.locator('button:has-text("Discover")').first.click(); pg.wait_for_timeout(800); pg.locator('button:has-text("Series")').first.click(); pg.wait_for_timeout(1200)
    n0=pg.evaluate("JSON.parse(localStorage.getItem('proto2')).lists.Series.length")
    out=tv[OUT_I]['title']
    card=pg.locator('main.grid .card').filter(has_text=out).first
    card.locator('.more').click(); pg.wait_for_timeout(200)
    card.locator('.opts button[title="Add to bottom of Next"]').click(); pg.wait_for_timeout(400)
    ok('I10 11th waiting: "Full · Remove items to add new" popup',pg.locator('#icefull').is_visible() and 'Remove items to add new' in pg.locator('#icefull').inner_text())
    ok('I11 nothing was added',pg.evaluate("JSON.parse(localStorage.getItem('proto2')).lists.Series.length")==n0)
    pg.locator('#icefull button').click(); pg.wait_for_timeout(200)
    ok('I12 OK closes the popup',pg.locator('#icefull').count()==0)
    ok('I13 no page errors',not e,e); pg.close()
    # 9 waiting: adding one is fine, goes last (Icebox)
    pg,e=page(b,11)
    pg.locator('button:has-text("Discover")').first.click(); pg.wait_for_timeout(800); pg.locator('button:has-text("Series")').first.click(); pg.wait_for_timeout(1200)
    card=pg.locator('main.grid .card').filter(has_text=tv[OUT_I]['title']).first
    card.locator('.more').click(); pg.wait_for_timeout(200); card.locator('.opts button[title="Add to bottom of Next"]').click(); pg.wait_for_timeout(400)
    L=pg.evaluate("JSON.parse(localStorage.getItem('proto2')).lists.Series")
    ok('I14 under the limit: added last (into the Icebox), no popup',L[-1]=='i:'+tv[OUT_I]['key'] and pg.locator('#icefull').count()==0,L[-3:])
    pg.close()
    pg,e=page(b,10)  # menu actions keep my place on the page
    row=pg.locator('.p2list .p2n:not(.live)').nth(3); row.scroll_into_view_if_needed(); pg.mouse.wheel(0,150); pg.wait_for_timeout(300); y0=pg.evaluate('scrollY')
    row.click(button='right'); pg.wait_for_timeout(300)  # V3.6: the row menu opens on long-press / right-click (the old menu button is hidden); pg.locator('#p2menu button:has-text("Move up")').click(); pg.wait_for_timeout(400)
    ok('I16 "Move up" keeps the screen where it was (no jump to the top)',y0>0 and abs(pg.evaluate('scrollY')-y0)<2,(y0,pg.evaluate('scrollY'))); pg.close()
    pg,e=page(b,10,q='')
    ok('I15 live (V3.5 live): Icebox line there too',pg.locator('.p2sep.ice').count()==1); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed in {int(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
