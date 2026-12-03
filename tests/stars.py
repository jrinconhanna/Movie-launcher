# V3.5 piece 3: rating stars on every screen (staging only)
# layer: e2e
import json,http.server,socketserver,threading,sys
from playwright.sync_api import sync_playwright
ROOT='/home/claude/movie-launcher'
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(s,*a): pass
srv=socketserver.TCPServer(("127.0.0.1",0),Q);P=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
lib=json.load(open(ROOT+'/library.json'))['items']
mv=[x for x in lib if x['kind']=='movie'][0]
_LIB=json.load(open(ROOT+'/library.json'))
_rmi=[x for x in _LIB['items'] if x['title']=='Rick and Morty'][0]
if not _rmi.get('next_ep'): _rmi['next_ep']={'s':5,'e':10}; _rmi['status']='progress'; _rmi['progress']=[29,30]  # 3 Dec: the library now has every episode watched; the test keeps one to come
rm=_rmi['next_ep']; NE='%dx%d'%(rm['s'],rm['e'])
_LIBB=json.dumps(_LIB)
def _lib(r): r.fulfill(status=200, content_type='application/json', body=_LIBB)
live={'r':{str(mv['tmdb']):8},'sr':{'60625':9},'ssr':{'60625':{'5':8}},'er':{'60625':{'5x1':8,'5x2':7,NE:6}}}
series=["Rick and Morty","Gold Rush","Early Edition"]
st={"lists":{"Tech":[],"Playlists":[],"Docu-series":[],"Series":["i:tv|"+x for x in series],"Movies":["i:"+mv['key']],"Other":[]},"lay":"x11b","chip":"Series"}
R=[]
def ok(n,c,m=''): R.append((n,bool(c),m)); print(('PASS ' if c else 'FAIL ')+n+(' '+m if m and not c else ''))
def go(pg,q):
    pg.goto(f"http://127.0.0.1:{P}/index.html"+q);pg.wait_for_timeout(2500)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome");pg=b.new_page(viewport={'width':390,'height':844});e=[];pg.on('pageerror',lambda x:e.append(str(x)))
    pg.route("**/api.trakt.tv/**",lambda r:r.abort()); pg.route("**/library.json*",_lib)
    pg.add_init_script("localStorage.setItem('trakt-live',%s);localStorage.setItem('proto2',%s)"%(json.dumps(json.dumps(live)),json.dumps(json.dumps(st))))
    go(pg,'?staging')
    w=pg.locator('.p2r:has-text("Rick and Morty") .rchip, .nowc:has-text("Rick and Morty") .rchip')
    ok('S1 Watching: series row shows the next episode rating ★ 6 (not the series ★ 9)',w.count()==1 and w.first.inner_text().strip()=='★ 6',w.all_inner_texts())
    ok('S2 Watching: next episode not rated, no chip',pg.locator('.p2r:has-text("Gold Rush") .rchip').count()==0)
    first=pg.evaluate("()=>{var c=document.querySelector('.rchip');var p=c&&c.parentElement;return p&&p.firstElementChild===c}")
    ok('S3 Watching: ★ is leftmost in its chip group',first)
    pg.locator('button:has-text("Next")').first.click();pg.wait_for_timeout(800)
    ok('S4 Next: episode ★ 6 on Rick and Morty',pg.locator('.p2n:has-text("Rick and Morty") .rchip, .p2r:has-text("Rick and Morty") .rchip').filter(has_text='★ 6').count()>=1)
    pg.locator('button:has-text("Discover")').first.click();pg.wait_for_timeout(800);pg.locator('button:has-text("Series")').first.click();pg.wait_for_timeout(1200)
    rm=pg.locator('main.grid .card:has-text("Rick and Morty") .rchip').first
    ok('S5 Discover: rated show ★ 9',rm.inner_text().strip()=='★ 9')
    ok('S6 Discover: unrated shows faint ☆',pg.locator('main.grid .card:has-text("Gold Rush") .rchip.off').count()==1)
    ok('S7 Discover: year line has no ★ text',pg.locator('main.grid .card:has-text("Rick and Morty") .y').first.inner_text().find('★')<0)
    pg.locator('main.grid .card:has-text("Gold Rush") .rchip').first.click();pg.wait_for_timeout(300)
    ok('S8 Faint ☆ opens rating popup',pg.locator('#endpop').count()==1)
    pg.locator('#endpop .epst button, #endpop .epst span').nth(6).click();pg.wait_for_timeout(200)
    v=pg.evaluate("()=>JSON.parse(localStorage.getItem('trakt-live')).sr")
    ok('S9 Rating from Discover saves the series rating',any(int(x)==7 for x in v.values()) ,str(v))
    ok('S10 Popup stays open after star tap',pg.locator('#endpop').count()==1)
    pg.locator('#endpop .epft button:has-text("Clear rating")').click();pg.wait_for_timeout(200)
    v2=pg.evaluate("()=>JSON.parse(localStorage.getItem('trakt-live')).sr")
    ok('S11 Clear rating removes it',sum(1 for x in v2.values() if int(x)==7)==0,str(v2))
    pg.locator('#endpop .epx').click();pg.wait_for_timeout(300)
    ok('S12 ✕ closes; card back to faint ☆',pg.locator('#endpop').count()==0 and pg.locator('main.grid .card:has-text("Gold Rush") .rchip.off').count()==1)
    pg.locator('main.grid .card:has-text("Rick and Morty") .poster').first.click();pg.wait_for_timeout(2000)
    pg.locator('button:has-text("S5")').first.click();pg.wait_for_timeout(1000)
    hd=pg.locator('.sp-head').first.inner_text()
    ok('S13 Series page: season line has ★ 8, no "watched"',('★ 8' in hd) and ('watched' not in hd.lower()),hd)
    ok('S14 Series page: no series star (★ 9) in header','★ 9' not in hd,hd)
    ep=pg.locator('.sp-row .sp-pic .rchip')
    ok('S15 Series page: every episode has a chip',ep.count()==pg.locator('.sp-row .sp-pic').count() and ep.count()>0,f"{ep.count()} vs {pg.locator('.sp-row .sp-pic').count()}")
    ok('S16 Series page: E1 ★ 8, E2 ★ 7',ep.nth(0).inner_text().strip()=='★ 8' and ep.nth(1).inner_text().strip()=='★ 7')
    ok('S17 Series page: unrated episode is faint ☆',pg.locator('.sp-row .sp-pic .rchip.off').count()>0)
    ok('S18 No ★ text left in episode info',all('★' not in t for t in pg.locator('.sp-pic .sp-inf:not(.rchip)').all_inner_texts()))
    ok('S19 No page errors',not e,str(e))
    # live (no staging): nothing added
    pg2=b.new_page(viewport={'width':390,'height':844});pg2.route("**/api.trakt.tv/**",lambda r:r.abort());pg2.route("**/library.json*",_lib)
    pg2.add_init_script("localStorage.setItem('trakt-live',%s);localStorage.setItem('proto2',%s)"%(json.dumps(json.dumps(live)),json.dumps(json.dumps(st))))
    go(pg2,'');ok('S20 Live (V3.5 live): rating chips there too',pg2.locator('.rchip').count()>0)
    b.close()
f=[r for r in R if not r[1]];print(f"{len(R)-len(f)}/{len(R)} pass");sys.exit(1 if f else 0)
