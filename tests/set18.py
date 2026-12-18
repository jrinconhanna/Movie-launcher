# Fast area test (18 Dec): footer = one 'Settings' fold, Library checks gone (ST18, staging)
# layer: e2e
import http.server, socketserver, threading, os, time, json
from playwright.sync_api import sync_playwright
T0 = time.time(); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, stg in [("?staging", True), ("", False)]:
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort())
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(1500)
        g = pg.evaluate("""(()=>{var f=document.getElementById('foot'),d=f.querySelector(':scope > details.set18');return {set:!!d,sum:d?d.querySelector('summary').textContent:'',open:d?d.open:null,form:!!(d&&d.querySelector('form.jfin')),fs:!!(d&&d.querySelector('.fset')),jf:d?(d.querySelector('.jf18w')||{}).textContent:'',lib:[...f.querySelectorAll('details.libchk')].filter(x=>!x.classList.contains('set18')).length,toc:f.querySelectorAll('details.tocheck').length,jfst:f.querySelectorAll('details.jfst').length,top:[...f.children].length}})()""")
        if True:  # 18 Dec 15:38 ST18 live: live = staging
            rec("S1 staging: one Settings fold, nothing else in the footer", g["set"] and g["sum"] == "Settings" and g["top"] == 1 and g["lib"] == 0 and g["toc"] == 0 and g["jfst"] == 0, g)
            rec("S2 staging: version, Light, Credits line inside", g["fs"], g)
            rec("S3 staging: Jellyfin signed out → fold opens by itself with the sign-in form", g["open"] and g["form"] and "Sign in" in (g["jf"] or ""), g)
            pg.evaluate("localStorage.setItem('jf_s', JSON.stringify({srv:'https://x.invalid',token:'t',uid:'u',name:'J'}))"); pg.reload(); pg.wait_for_timeout(1500)
            g2 = pg.evaluate("(()=>{var d=document.querySelector('#foot > details.set18');return {open:d.open,form:!!d.querySelector('form.jfin'),jf:(d.querySelector('.jf18w')||{}).textContent}})()")
            rec("S4 staging: signed in → fold stays closed, no form", (not g2["open"]) and not g2["form"], g2)
            w = pg.query_selector('#whopick button')
            if w: w.click(); pg.wait_for_timeout(500)
            pg.click("#foot > details.set18 > summary"); pg.wait_for_timeout(150)
            rec("S5 staging: tap Settings opens it", pg.evaluate("document.querySelector('#foot > details.set18').open"))
            pg.click("#foot > details.set18 > summary"); pg.wait_for_timeout(600); pg.evaluate("window.scrollTo(0,300)"); pg.wait_for_timeout(300); y0 = pg.evaluate("scrollY")
            pg.click("#foot > details.set18 > summary"); pg.wait_for_timeout(900)
            vis = pg.evaluate("(()=>{var d=document.querySelector('#foot > details.set18'),r=d.getBoundingClientRect(),f=document.getElementById('foot');var t=innerHeight;document.querySelectorAll('body *').forEach(e=>{if(e.offsetHeight&&getComputedStyle(e).position==='fixed'){var q=e.getBoundingClientRect();if(q.bottom>=innerHeight-160&&q.top>innerHeight/2&&q.top<t)t=q.top}});return d.open && r.top>=0 && r.bottom<=t-6})()")
            rec("S10 staging: opening Settings scrolls all of it into view", vis)
            pg.click("#foot > details.set18 > summary"); pg.wait_for_timeout(900)
            rec("S11 staging: closing Settings goes back to where you were", abs(pg.evaluate("scrollY") - y0) <= 2, (y0, pg.evaluate("scrollY")))
            pg.click("#foot > details.set18 > summary"); pg.wait_for_timeout(600)
            st = pg.evaluate("(()=>{var d=document.querySelector('#foot > details.set18'),c=getComputedStyle(d);return [c.borderTopWidth,c.backgroundColor,getComputedStyle(d.querySelector('summary')).fontWeight]})()")
            rec("S8 staging: Settings has no box and isn't bold", st[0] == "0px" and st[1] in ("rgba(0, 0, 0, 0)", "transparent") and st[2] == "400", st)
            pg.evaluate("window.scrollTo(0,1e6)"); pg.wait_for_timeout(1700)
            gap = pg.evaluate("(()=>{var f=document.getElementById('foot'),b=f.getBoundingClientRect().bottom-parseFloat(getComputedStyle(f).paddingBottom),t=innerHeight;document.querySelectorAll('body *').forEach(e=>{if(e.offsetHeight&&getComputedStyle(e).position==='fixed'){var r=e.getBoundingClientRect();if(r.bottom>=innerHeight-160&&r.top>innerHeight/2&&r.top<t)t=r.top}});return Math.round(t-b)})()")
            rec("S9 staging: scrolled to the end, Settings sits 8–20px above the bottom bars", 8 <= gap <= 20, gap)
        else:
            rec("S6 live unchanged: no Settings fold", not g["set"], g)
        rec(f"S7 no page errors ({q or 'live'})", not errs, errs); pg.close()
print(f"{sum(R)}/{len(R)} passed in {time.time()-T0:.1f}s")
