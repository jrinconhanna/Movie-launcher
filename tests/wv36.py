# Fast area test (3 Dec, staging): Watching look (wv36) from mockup v1.15 — white Now watching + Play button, quieter TOC row, thin step progress, same labels top and below
# layer: e2e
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
    pg.evaluate("l=>{const d=JSON.parse(localStorage.getItem('proto2')||'{}'); d.lists=l; localStorage.setItem('proto2', JSON.stringify(d)); localStorage.removeItem('lastplay');}", LISTS); pg.add_init_script("window.__go=function(){}"); pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent='.conn{display:none!important}';document.head.appendChild(st)})")
    pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"]').scrollIntoView({block:'center'})"); xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Rick and Morty\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700)
    pg.keyboard.press("Escape"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    ev = lambda js: pg.evaluate(js)
    rec("W0 wv36 class on", ev("document.documentElement.classList.contains('wv36')"))
    rec("W1 Now watching label is white, 15px, with a triangle", ev("(function(){var l=document.querySelector('.nowlbl.nwtl');if(!l)return 'nolabel';var s=getComputedStyle(l),b=getComputedStyle(l,'::before');return s.fontSize==='15px'&&s.color.indexOf('214, 60, 60')<0&&b.clipPath.indexOf('polygon')===0})()"))
    rec("W2 12px between the label and the card (from the line itself; the pinned bar's padding, V3-Fix2 item 5, not counted)", ev("(function(){var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc');return Math.round(c.getBoundingClientRect().top-l.getBoundingClientRect().bottom+parseFloat(getComputedStyle(l).paddingBottom))})()") == 12, ev("(function(){var l=document.querySelector('.nowlbl.nwtl'),c=document.querySelector('.nowc');return c.getBoundingClientRect().top-l.getBoundingClientRect().bottom})()"))
    rec("W3 card: white outline, lighter background, no round play icon", ev("(function(){var c=document.querySelector('.nowc'),s=getComputedStyle(c);return s.boxShadow.indexOf('240, 238, 233')>=0&&s.backgroundColor==='rgb(56, 56, 61)'&&getComputedStyle(c.querySelector('.npl')).display==='none'})()"))
    go = ev("(function(){var g=document.querySelector('.nowc .go36');return g?g.textContent:null})()")
    rec("W4 Play button on the card (9 Dec: Radio pill, drawn triangle, 'Play · time')", bool(go) and go.strip().startswith("Play"), go)
    rec("W5 card label starts with the area word (like the rows; 9 Dec: small caps on top, 700)", ev("(function(){var k=document.querySelector('.nowc small .km');return !!k&&/\\S/.test(k.textContent)&&getComputedStyle(k).fontWeight==='700'})()"))
    rec("W6 time shows on the card picture at most once (7 Dec, V3-Fix2 item 8: minutes are back on the picture next to the episode)", ev("(function(){var g=document.querySelector('.nowc .go36'),t=(g.textContent.split(' \\u00b7 ')[1]||'');if(!t)return true;return [...document.querySelectorAll('.nowc .im .lenb')].filter(function(e){return e.textContent===t}).length<=1})()"))
    rec("W7 row area labels in the small-caps label line (9 Dec: 700, like the rest of the line)", ev("[...document.querySelectorAll('.p2r:not(.p2empty) .m .km')].every(function(e){return getComputedStyle(e).fontWeight==='700'})"))
    rec("W8 TOC row: amber background, no amber edge", ev("(function(){var r=document.querySelector('.p2r.top');if(!r)return 'notoc';return getComputedStyle(r).backgroundColor.indexOf('245, 185, 66')>=0&&getComputedStyle(r.querySelector('.p2v'),'::after').display==='none'})()"))
    rec("W9 progress bars are 2px and stepped", ev("(function(){var b=[...document.querySelectorAll('.p2cp .cb, .nowc .pg')];return b.length>0&&b.every(function(e){return e.getBoundingClientRect().height===2})&&document.querySelectorAll('.st36').length>0})()"))
    open0 = ev("(function(){var d=document.querySelector('details.libchk');return d?d.open:'none'})()"); form0 = ev("!!document.querySelector('details.libchk form.jfin')")
    rec("W12 Library checks starts closed (open only while the Jellyfin sign-in form shows)", open0 == 'none' or open0 is form0, [open0, form0])

    rec("W11 no page errors", not errs, errs[:2])
    if SHOT: pg.screenshot(path=SHOT)
    pg.evaluate("localStorage.setItem('lastplay', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('lastplay')),{k:'f:TOC/GSP Series'})))")
    pg.evaluate("document.querySelector('.p2r.top .p2v').scrollIntoView({block:'center'})"); xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r.top .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(700); pg.keyboard.press("Escape"); pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    rec("W14 TOC on the card: amber outline + glow, amber-tinted card, white title (WT22, 24 Dec)", ev("(function(){var c=document.querySelector('.nowc.istoc');if(!c)return 'notoc';var s=getComputedStyle(c);return s.boxShadow.indexOf('245, 185, 66')>=0&&s.backgroundColor==='rgb(71, 64, 47)'&&getComputedStyle(c.querySelector('b')).color==='rgb(242, 241, 238)'})()"), ev("(function(){var c=document.querySelector('.nowc.istoc');return c?[getComputedStyle(c).boxShadow,getComputedStyle(c).backgroundColor,getComputedStyle(c.querySelector('b')).color]:null})()"))
    if SHOT: pg.screenshot(path=SHOT.replace('.png','-toc.png'))
    pg.evaluate("window.scrollTo(0,0)")
    # batch 2 (3 Dec): alignment + three tabs + chips
    TXT = "(e=>{const r=document.createRange();r.selectNodeContents(e);const c=[...r.getClientRects()];return c.length?Math.round(c[0].left):null})"
    rec("W15 NOW WATCHING text starts at the card's edge, 14pt (no triangle, V-Fix1 live 4 Dec)", ev("(%s)(document.querySelector('.nowlbl.nwtl'))" % TXT) == 14)
    rec("W16 card to the line below is 22 (26 Dec, GP26; was 26)", ev("(function(){var c=document.querySelector('.nowc'),l=document.querySelector('.nwcar+.nowlbl,.nowc+.nowlbl:not(.nwtl)');return l?Math.round(l.getBoundingClientRect().top-c.getBoundingClientRect().bottom):0})()") == 22)
    rec("W17 row counts end 54pt from the right edge (18 Dec: Radio tile rows)", ev("[...document.querySelectorAll('.p2cp > :last-child')].filter(function(e){return e.getBoundingClientRect().right<innerWidth}).every(function(e){return Math.abs(e.getBoundingClientRect().right-(innerWidth-54))<=1})") is True)
    rec("W18 picture chips 8pt from the corner (the card: 9pt inside its outline)", ev("[...document.querySelectorAll('.p2v .bpair, .p2v > .badge:not(.epb), .nowc .im .nbp, .nowc .im > .lenb')].every(function(e){var a=e.getBoundingClientRect(),p=e.closest('.p2v,.im').getBoundingClientRect();var n=e.closest('.nowc')?9:8;return Math.round(p.right-a.right)===n&&Math.round(p.bottom-a.bottom)===n})") is True)
    rec("W19 bottom tab highlight starts at 14pt", ev("Math.round(document.querySelector('#top button').getBoundingClientRect().left)") == 14)
    W = ev("innerWidth"); pg.evaluate("window.scrollTo(0,900)"); pg.wait_for_timeout(500)
    nb = ev("(function(){var b=document.querySelector('#nowbot.show:not(.rb19) .in');if(!b)return null;var a=b.getBoundingClientRect(),t=b.querySelector('.th').getBoundingClientRect(),p=b.querySelector('.pl').getBoundingClientRect();return [Math.round(a.left),Math.round(a.right),Math.round(t.left),Math.round(p.right)]})()")
    rec("W20 old mini bar on the grid (14pt margins, thumb at 28, play 28 from the right); the Radio-style bar (RB19, staging) is checked in rb19.py", nb is None or nb == [14, W-14, 28, W-28], nb)
    pg.evaluate("window.scrollTo(0,0)")
    for tab in ["Next", "Discover"]:
        pg.evaluate("t=>sessionStorage.setItem('mlTop',t)", tab); pg.reload(); pg.wait_for_timeout(1500)
        if tab == "Next":
            rec("W21 Next: chip toolbar has a line under it", ev("getComputedStyle(document.querySelector('.p2chips')).borderBottomWidth") == "1px")
            rec("W22 Next: NOW WATCHING on a white panel, text at 19pt (9 Dec: Radio box spacing), 12 below the toolbar", ev("(function(){var l=document.querySelector('.p2sep.nwtl');return getComputedStyle(l).backgroundColor==='rgba(240, 238, 233, 0.1)'&&(%s)(l)===19&&Math.round(l.getBoundingClientRect().top-document.querySelector('.p2chips').getBoundingClientRect().bottom)===12})()" % TXT) is True)
            up = ev("(function(){var u=document.querySelector('.p2sep:not(.nwtl)');return u?[(%s)(u),getComputedStyle(u,'::before').content]:'none'})()" % TXT)
            rec("W23 Next: UP NEXT text at 28pt with the list icon", up == 'none' or up[0] == 28, up)
            rec("W24 Next: only the selected chip shows its count", ev("[...document.querySelectorAll('.p2chips button')].every(function(b){var s=b.querySelector('small');return !s||(getComputedStyle(s).display==='none')===(b.getAttribute('aria-pressed')!=='true')})") is True)
        else:
            rec("W25 Discover: category emoji, count only on the selected one", ev("[...document.querySelectorAll('#tabs button')].every(function(b){var n=b.querySelector('.n');return !!b.querySelector('.em36')&&(!n||(getComputedStyle(n).display==='none')===(b.getAttribute('aria-selected')!=='true'))})") is True)
            rec("W26 Discover: filter is an icon", ev("Math.round(document.querySelector('#wf').getBoundingClientRect().width)") == 38)
            rec("W27 Discover: 12 from the line to the grid", ev("Math.round(document.querySelector('#grid .card').getBoundingClientRect().top-document.querySelector('header').getBoundingClientRect().bottom)") == 12)
            pg.evaluate("window.scrollTo(0,600)"); pg.wait_for_timeout(300)
            rec("W28 Discover: category row scrolls away, filter row stays pinned", ev("document.querySelector('#tabs').getBoundingClientRect().bottom<=0&&document.querySelector('#crow').getBoundingClientRect().top>=0&&document.querySelector('#crow').getBoundingClientRect().top<14") is True)
            pg.evaluate("window.scrollTo(0,0)"); pg.evaluate("[...document.querySelectorAll('#tabs button')].find(b=>/Series/.test(b.textContent)).click()"); pg.wait_for_timeout(900)
            sc = ev("[...document.querySelectorAll('#chips button')].map(function(b){return (b.querySelector('.em36')?'e':'')+b.textContent})")
            rec("W29 Discover: Series genres with small emoji", any('Comedy' in x for x in sc) and any('Sci-fi' in x for x in sc), sc)
    # 3 Dec: a season that ends with nothing more in the library keeps its last episode and 10/10
    # 4 Dec: the real library now has seasons 6-7, so this check uses its own copy where Rick and Morty ends at S5 E10, fully watched
    import json as _j; _L = _j.load(open(ROOT + "/library.json", encoding="utf-8")); _r = [x for x in _L["items"] if x["title"] == "Rick and Morty"][0]; _r.update({"next_ep": None, "status": "watched", "progress": [30, 30], "files": 30}); _B = _j.dumps(_L)
    pg.route("**/library.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=_B))
    pg.evaluate("localStorage.setItem('jfnext2', JSON.stringify({'tv|Rick and Morty': {f: [5, 10], fin: 1}}))"); pg.evaluate("t=>sessionStorage.setItem('mlTop',t)", "Watching"); pg.reload(); pg.wait_for_timeout(1500)
    fin = ev("(function(){var t=[...document.querySelectorAll('.p2r, .nowc')].find(function(e){return /Rick and Morty/.test(e.textContent)});if(!t)return null;return t.textContent})()")
    rec("W30 finished season shows its last episode and 10/10, not Episode 30 of 30", bool(fin) and 'Rickmurai Jack' in fin and '10/10' in fin and 'Episode 30' not in fin and '30/30' not in fin, (fin or '')[:120])
    pg.evaluate("localStorage.removeItem('jfnext2')")
    # 3 Dec: Next rows like Watching (one label line, thin steps + count at the end, TOC focus in amber)
    pg.evaluate("l=>{const d=JSON.parse(localStorage.getItem('proto2')||'{}'); d.chip='Tech'; localStorage.setItem('proto2', JSON.stringify(d));}", None); pg.evaluate("t=>sessionStorage.setItem('mlTop',t)", "Next"); pg.reload(); pg.wait_for_timeout(1500)
    nx = ev("(function(){var r=[...document.querySelectorAll('.p2n')];return r.map(function(e){var c=e.querySelector('.sg36 .cnt');return {lb:!!e.querySelector('.lb36'),st:e.querySelector('.st')?getComputedStyle(e.querySelector('.st')).display:'',cnt:c?Math.round(c.getBoundingClientRect().right):null,toc:e.classList.contains('toc36'),col:getComputedStyle(e.querySelector('.nm')).color}})})()")
    rec("W31 Next rows: one label line, count at the end on the 28pt edge (32pt inside the NOW WATCHING box, 9 Dec)", len(nx) > 0 and all(x['lb'] and x['st'] == 'none' for x in nx) and all(x['cnt'] in (None, W-28, W-32) for x in nx), nx[:3])
    rec("W32 Next: the TOC focus course is amber", any(x['toc'] and x['col'] == 'rgb(245, 185, 66)' for x in nx), [x for x in nx if x['toc']])
    # 3 Dec: bottom menu stands out
    mb = ev("(function(){var t=document.querySelector('#top'),s=getComputedStyle(t),b=t.querySelector('button[aria-selected=true]');return [s.backgroundColor,s.boxShadow.indexOf('rgba(0, 0, 0, 0.55)')>=0,b?getComputedStyle(b).backgroundColor:null]})()")
    rec("W33 bottom menu: lighter bar, shadow, brighter selected tab", mb[0] == 'rgb(28, 28, 32)' and mb[1] and mb[2] == 'rgb(58, 58, 64)', mb)
    rec("W11b no page errors after the tab checks", not errs, errs[:2])
    b.close()
print(f"{sum(R)}/{len(R)} passed in {time.time()-t0:.1f}s")
sys.exit(0 if all(R) else 1)
