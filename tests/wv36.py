# Fast area test (3 Dec, staging): Watching look (wv36) from mockup v1.15 — white Now watching + Play button, quieter TOC row, thin step progress, same labels top and below
import http.server, socketserver, threading, os, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): ok = ok is True; R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SHOT = sys.argv[1] if len(sys.argv) > 1 else ""
LIVE = "live" in sys.argv
t0 = time.time()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome") if os.path.exists("/usr/bin/google-chrome") else p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.goto(f"http://127.0.0.1:{P}/index.html" + ("" if LIVE else "?staging")); pg.wait_for_selector(".p2list")
    LISTS = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": ["i:doc|5- Japan/Begin Japanology (2000)"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}
    pg.evaluate("l=>{const d=JSON.parse(localStorage.getItem('proto2')||'{}'); d.lists=l; localStorage.setItem('proto2', JSON.stringify(d)); localStorage.removeItem('lastplay');}", LISTS); pg.add_init_script("window.__go=function(){}")
    pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"]').scrollIntoView({block:'center'})"); xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700)
    pg.keyboard.press("Escape"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    ev = lambda js: pg.evaluate(js)
    rec("W0 wv36 class on", ev("document.documentElement.classList.contains('wv36')"))
    rec("W1 Now watching label is white, 15px, with a triangle", ev("(function(){var l=document.querySelector('.nowlbl.nwtl');if(!l)return 'nolabel';var s=getComputedStyle(l),b=getComputedStyle(l,'::before');return s.fontSize==='15px'&&s.color.indexOf('214, 60, 60')<0&&b.clipPath.indexOf('polygon')===0})()"))
    rec("W2 12px between the label and the card", ev("(function(){var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc');return Math.round(c.getBoundingClientRect().top-l.getBoundingClientRect().bottom)})()") == 12, ev("(function(){var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc');return c.getBoundingClientRect().top-l.getBoundingClientRect().bottom})()"))
    rec("W3 card: white outline, lighter background, no round play icon", ev("(function(){var c=document.querySelector('.nowc'),s=getComputedStyle(c);return s.boxShadow.indexOf('240, 238, 233')>=0&&s.backgroundColor==='rgb(56, 56, 61)'&&getComputedStyle(c.querySelector('.npl')).display==='none'})()"))
    go = ev("(function(){var g=document.querySelector('.nowc .go36');return g?g.textContent:null})()")
    rec("W4 Play button on the card", bool(go) and go.startswith("▶  Play"), go)
    rec("W5 card label starts with the area word (like the rows)", ev("(function(){var k=document.querySelector('.nowc small .km');return !!k&&/\\S/.test(k.textContent)&&getComputedStyle(k).fontWeight==='400'})()"))
    rec("W6 time is not on the card picture twice", ev("(function(){var g=document.querySelector('.nowc .go36'),t=(g.textContent.split(' \\u00b7 ')[1]||'');if(!t)return true;return ![...document.querySelectorAll('.nowc .im .lenb')].some(function(e){return e.textContent===t})})()"))
    rec("W7 row area labels not bold", ev("[...document.querySelectorAll('.p2r .m .km')].every(function(e){return getComputedStyle(e).fontWeight==='400'})"))
    rec("W8 TOC row: amber background, no amber edge", ev("(function(){var r=document.querySelector('.p2r.top');if(!r)return 'notoc';return getComputedStyle(r).backgroundColor.indexOf('245, 185, 66')>=0&&getComputedStyle(r.querySelector('.p2v'),'::after').display==='none'})()"))
    rec("W9 progress bars are 2px and stepped", ev("(function(){var b=[...document.querySelectorAll('.p2cp .cb, .nowc .pg')];return b.length>0&&b.every(function(e){return e.getBoundingClientRect().height===2})&&document.querySelectorAll('.st36').length>0})()"))
    rec("W10 bars kept their place (row bar 110px wide)", ev("[...document.querySelectorAll('.p2cp .cb')].every(function(e){return Math.round(e.getBoundingClientRect().width)===110})"))
    open0 = ev("(function(){var d=document.querySelector('details.libchk');return d?d.open:'none'})()"); form0 = ev("!!document.querySelector('details.libchk form.jfin')")
    rec("W12 Library checks starts closed (open only while the Jellyfin sign-in form shows)", open0 == 'none' or open0 is form0, [open0, form0])
    rec("W11 no page errors", not errs, errs[:2])
    if SHOT: pg.screenshot(path=SHOT)
    pg.evaluate("localStorage.setItem('lastplay', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('lastplay')),{k:'f:TOC/GSP Series'})))")
    pg.evaluate("document.querySelector('.p2r.top .p2v').scrollIntoView({block:'center'})"); xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r.top .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    rec("W14 TOC on the card: amber outline + glow, amber-tinted card, amber title", ev("(function(){var c=document.querySelector('.nowc.istoc');if(!c)return 'notoc';var s=getComputedStyle(c);return s.boxShadow.indexOf('245, 185, 66')>=0&&s.backgroundColor==='rgb(71, 64, 47)'&&getComputedStyle(c.querySelector('b')).color==='rgb(245, 185, 66)'})()"))
    if SHOT: pg.screenshot(path=SHOT.replace('.png','-toc.png'))
    b.close()
print(f"{sum(R)}/{len(R)} passed in {time.time()-t0:.1f}s")
sys.exit(0 if all(R) else 1)
