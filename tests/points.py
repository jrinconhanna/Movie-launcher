# layer: e2e
# V-Test1.1 (3 Dec): points maths, merging, groups and first-version logs moved to unit tests (tests/unit/points.test.js); P6, P7, P16, P21 removed here. This file keeps what needs the screen.
# V3.7 piece 1 (staging 3 Dec): learning earns points. The player counts seconds actually played:
# Tech and Playlists x2, Business docs x1, nothing else; skips and pauses don't count; saved on pause, close and every 30 s;
# kept per device and per day in ptlog, synced in the Trakt snapshot (field PT), devices merged by taking the bigger number.
import http.server, socketserver, threading, json, os, time, datetime
TODAY = datetime.date.today().isoformat()  # 8 Dec 22:24: staging points are weekly now, so staging seeds use today (inside this week)
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
L = json.load(open(ROOT + "/library.json", encoding="utf-8"))
learn = L["learn"]; base = "/home/javierrincon/files/Javi/"; fake = []; seen = set()
for i, v in enumerate(learn):
    if v.get("old") or v["key"] in seen: continue
    seen.add(v["key"]); fake.append({"Id": "t" + str(i), "Path": base + v["key"].split("|", 1)[1], "UserData": {"PlayedPercentage": 0, "Played": False}, "RunTimeTicks": 30 * 60 * 10**7})
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
LISTS = "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':[],Series:[],Movies:[],Other:[]}}));"
def page(b, q="?staging&play", extra=""):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    hang = []
    pg.route("**/*hls*", lambda r: hang.append(r))  # the stream never starts: our fake clock drives the video
    pg.route("https://jf.test/**", lambda r: hang.append(r) if "m3u8" in r.request.url else r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": fake})))
    pg.add_init_script("window.__go=function(){}; localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev', '\"ml-test\"');" % json.dumps(json.dumps(S)) + LISTS + extra)
    pg.goto(f"http://127.0.0.1:{P}/index.html" + q); pg.wait_for_timeout(4000); return pg, errs
# a fake clock on the player's video: t = media time, paused / seeking flags we set
FAKE = """(()=>{var v=document.querySelector('#plov video');v.onerror=null;window.__t=0;window.__p=false;window.__s=false;
Object.defineProperty(v,'currentTime',{configurable:true,get:()=>window.__t,set:()=>{}});
Object.defineProperty(v,'paused',{configurable:true,get:()=>window.__p});Object.defineProperty(v,'seeking',{configurable:true,get:()=>window.__s});
v.dispatchEvent(new Event('playing'));return true})()"""
def play(pg, secs, step=0.25):
    n = int(secs / step)
    for _ in range(n):
        pg.wait_for_timeout(int(step * 1000)); pg.evaluate("window.__t+=%s;document.querySelector('#plov video').dispatchEvent(new Event('timeupdate'))" % step)
def today(pg, g='g'): return pg.evaluate("(()=>{var L=window.__pt.log(),d=new Date(),k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),t=0;Object.keys(L).forEach(x=>{t+=+((L[x][k]||{})['%s']||0)});return t})()" % g)
def gsprow(pg): return pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text="GSP").first
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = page(b)
    rec("P23 the page loads logic.js (window.FFLogic)", pg.evaluate("!!(window.FFLogic&&FFLogic.ptBal)"))
    rec("P1 the balance starts at 0", pg.evaluate("window.__pt.bal()") == 0, pg.evaluate("window.__pt.bal()"))
    gsprow(pg).click(); pg.wait_for_timeout(600); pg.evaluate(FAKE)
    play(pg, 2)
    pg.evaluate("window.__p=true;document.querySelector('#plov video').dispatchEvent(new Event('pause'))"); pg.wait_for_timeout(100)
    w = today(pg)
    rec("P2 2 s of a TOC talk played, then pause: saved as ~2 Growth seconds", 1.5 <= w <= 2.3, w)
    play(pg, 1)
    rec("P3 while paused nothing counts", today(pg) == w, today(pg))
    pg.evaluate("window.__p=false;document.querySelector('#plov video').dispatchEvent(new Event('playing'))")
    pg.evaluate("window.__s=true;window.__t+=300;document.querySelector('#plov video').dispatchEvent(new Event('seeking'));window.__s=false;document.querySelector('#plov video').dispatchEvent(new Event('timeupdate'))")
    play(pg, 1)
    pg.evaluate("document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(300)
    w2 = today(pg)
    rec("P4 skipping 5 minutes ahead earns nothing; the 1 s after it does; close saves it (~+1)", 0.7 <= w2 - w <= 1.3, w2 - w)
    rec("P5 the points go into the Trakt snapshot (field PT)", bool(pg.evaluate("(()=>{var s=window.__snapshot();return s.PT&&Object.keys(s.PT).length})()")))
    dv = pg.evaluate("JSON.parse(localStorage.getItem('ptdev'))")
    pg.evaluate("window.__pt.merge({other:{'%s':{g:300}}, %s:{'%s':{g:0.5}}})" % (TODAY, json.dumps(dv), TODAY))
    pg.reload(); pg.wait_for_timeout(3000)
    rec("P8 still there after a reload", pg.evaluate("window.__pt.bal()") == 10)
    CHIP = "(()=>{var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc');if(!l||!c)return null;var a=getComputedStyle(l,'::after'),lr=l.getBoundingClientRect(),cr=c.getBoundingClientRect();return [l.getAttribute('data-pt'),a.content,Math.round(lr.right-cr.right),l.firstChild.textContent,a.position]})()"
    ch = pg.evaluate(CHIP)
    rec("P12 Watching: amber chip shows the balance (\u26a1 10) right after Now watching (V-Fix1, 4 Dec); the line stays the card's width", ch and ch[0] == "\u26a1 10" and "10" in ch[1] and ch[4] == "static" and abs(ch[2]) <= 1, ch)
    rec("P13 the label's own text is unchanged (Now watching)", ch and ch[3] == "Now watching", ch)
    gsprow(pg).click(); pg.wait_for_timeout(600); pg.evaluate(FAKE); play(pg, 1)
    pg.evaluate("window.__pt.add('g',30)"); pg.evaluate("document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(400)
    rec("P14 after watching, the chip shows the new balance without a reload (\u26a1 11)", pg.evaluate(CHIP)[0] == "\u26a1 11", pg.evaluate(CHIP))
    pg.evaluate("window.__pt.add('gf',300);window.__pt.add('f',180)")
    box = pg.evaluate("(()=>{var l=document.querySelector('.nowlbl.nwtl'),r=l.getBoundingClientRect(),t=document.createRange();t.selectNodeContents(l.firstChild);return [t.getBoundingClientRect().right+30,r.top+r.height/2,r.left+20]})()")
    pg.mouse.click(box[2], box[1]); pg.wait_for_timeout(200)
    rec("P17 a tap on the label text doesn't open the week", pg.locator("#ptpop").count() == 0)
    pg.mouse.click(box[0], box[1]); pg.wait_for_timeout(300)
    rows = pg.evaluate("[...document.querySelectorAll('#ptpop .ptr')].map(r=>r.textContent)")
    wk = pg.evaluate("window.__pt.week()")
    rec("P18 tap the chip: 'This week' with Growth, Growth-fun and Fun in minutes", pg.locator("#ptpop b").inner_text() == "This week" and rows == ["Tech%d min" % wk["g"], "Tech-Chill5 min", "Chill3 min"], [rows, wk])  # 12 Dec: staging names Tech · Tech-Chill · Chill
    pos = pg.evaluate("(()=>{var b=document.querySelector('#ptpop .ptp').getBoundingClientRect(),le=document.querySelector('.nowlbl.pt37'),l=le.getBoundingClientRect();return [Math.round(b.left-window.__ptx),Math.round(b.top-l.bottom+parseFloat(getComputedStyle(le).paddingBottom))]})()".replace('window.__ptx', str(box[0]-20)))
    rec("P22 the popup opens right under the chip, from the chip's left edge or moved left to fit the screen (V-Fix1)", pos[0] <= 2 and 0 <= pos[1] <= 16, pos)
    fit = pg.evaluate("(()=>{var b=document.querySelector('#ptpop .ptp').getBoundingClientRect();return [Math.round(b.left),Math.round(b.right),window.innerWidth]})()")
    rec("P30 the popup stays fully on screen (fix 4 Dec: it ran off the right edge on the iPhone)", fit[0] >= 12 and fit[1] <= fit[2] - 12, fit)
    hit = pg.evaluate("(()=>{var e=document.elementFromPoint(195,700);return e.id||e.className})()"); pg.mouse.click(195, 700); pg.wait_for_timeout(200)
    rec("P19 a tap outside closes it", pg.locator("#ptpop").count() == 0, hit)
    pg.evaluate("window.__pt.pop()"); pg.evaluate("document.querySelector('#ptpop .ptx').click()")
    rec("P20 \u2715 closes it", pg.locator("#ptpop").count() == 0)
    rd = pg.evaluate("(()=>{var x=document.querySelector('.nowlbl.nwtl .rdc'),c=document.querySelector('.nowc');if(!x)return null;var r=x.getBoundingClientRect(),cr=c.getBoundingClientRect(),g=getComputedStyle(x);return [x.textContent,Math.round(r.right-cr.right),g.color,g.backgroundColor,!!x.querySelector('svg'),Math.round(r.width),Math.round(r.height),x.getAttribute('aria-label')]})()")
    rec("P28 Radio button at the right end of the Now watching line, level with the card: round icon 36 x 26 on staging (mockup v1.54); 26 Dec: the three dots on staging", rd and rd[4] and rd[5] == 36 and rd[6] == 26 and rd[7] == "More places" and abs(rd[1]) <= 1 and rd[3] == "rgb(28, 28, 30)", rd)
    pg.locator(".nowlbl.nwtl .rdc").click(); pg.locator("#lbm [data-go=radio]").click(); pg.wait_for_timeout(300)  # 26 Dec: Radio sits in the three-dots menu on staging
    rec("P29 staging: tapping Radio opens Radio (the Founders screen since V1.3), not the week", pg.evaluate("(()=>{var o=document.getElementById('rdf')||document.getElementById('rdtest');return !!o&&!o.hidden})()") and pg.locator("#ptpop").count() == 0) # live still says coming soon: radiotest.py R14
    rec("P9 no page errors", not errs, errs); pg.close()
    pg, errs = page(b, q="?play", extra="localStorage.setItem('ptlog', JSON.stringify({dX:{'%s':{g:300}}}));" % TODAY)  # live weekly since 8 Dec 23:48: seed inside this week
    rec("P24 live: the page loads logic.js too", pg.evaluate("!!(window.FFLogic&&FFLogic.ptBal)"))
    rec("P10 live (V3.7 live 3 Dec): points go into the snapshot", bool(pg.evaluate("window.__snapshot().PT")))
    rec("P15 live: the points chip shows (\u26a1 10)", pg.evaluate("(document.querySelector('.nowlbl.pt37')||{getAttribute:()=>null}).getAttribute('data-pt')") == "\u26a1 10")
    rec("P11 no page errors (live)", not errs, errs); pg.close()
    # V3.7.3 (staging 4 Dec): the chip = points left to spend: Fun minutes are taken off and it can go below 0; live keeps the old chip until the go
    SP = "localStorage.setItem('ptlog', JSON.stringify({dX:{'%s':{g:300,f:900}}}));" % TODAY
    CHIPV = "(document.querySelector('.nowlbl.pt37')||{getAttribute:()=>null}).getAttribute('data-pt')"
    pg, errs = page(b, extra=SP); pg.wait_for_timeout(300)
    rec("P25 staging: 5 Growth min (10 points) - 15 Fun min = \u26a1 -5 on the chip", pg.evaluate(CHIPV) == "\u26a1 -5", pg.evaluate(CHIPV))
    pg.screenshot(path="/tmp/points-spend.png", clip={"x": 0, "y": 0, "width": 390, "height": 330})
    rec("P26 no page errors (spend)", not errs, errs); pg.close()
    pg, errs = page(b, q="?play", extra=SP)
    rec("P27 live (V-Fix1 live 4 Dec): Fun is taken off there too (\u26a1 -5)", pg.evaluate(CHIPV) == "\u26a1 -5", pg.evaluate(CHIPV)); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
