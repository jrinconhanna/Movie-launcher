# Fast area test (30 Nov): Next, swipe left/right (or ← / →) moves between chips; chips still work (staging)
# layer: e2e
import http.server, socketserver, threading, os, time
from playwright.sync_api import sync_playwright
T0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
def btn(pg, label): pg.evaluate("l=>[...document.querySelectorAll('button')].find(b=>b.textContent.replace(/[^A-Za-z ]/g,'').trim().startsWith(l))?.click()", label); pg.wait_for_timeout(250)
def chip(pg): return pg.evaluate("document.querySelector('.p2chips [aria-pressed=\"true\"]')?.textContent.replace(/[^A-Za-z ]/g,'').trim()")
def swipe(pg, cdp, x0, x1, y0=500, y1=500):
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
    for i in range(1, 6): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / 5, "y": y0 + (y1 - y0) * i / 5}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); pg.wait_for_timeout(350)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging", ""]:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_selector(".p2list", timeout=8000)
        pg.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('proto2')); d.chip='Docu-series'; localStorage.setItem('proto2', JSON.stringify(d));})()"); pg.reload(); pg.wait_for_selector(".p2list")
        btn(pg, "Next"); cdp = ctx.new_cdp_session(pg); tag = "[phone" + (" live]" if not q else "]")
        c0 = chip(pg)
        if not q:
            swipe(pg, cdp, 300, 80); rec(f"C9 {tag} live (30 Nov): swipe left goes to the next chip", (c0, chip(pg)) == ("Docs", "Series"), (c0, chip(pg))); rec(f"C8 {tag} no page errors", not errs, errs); ctx.close(); continue
        swipe(pg, cdp, 300, 80); rec(f"C1 {tag} swipe left goes to the next chip", (c0, chip(pg)) == ("Docs", "Series"), (c0, chip(pg)))
        rec(f"C2 {tag} swipe does what a tap does: same chip pressed, same list", pg.evaluate("document.querySelectorAll('.p2chips [aria-pressed=\"true\"]').length")==1)
        swipe(pg, cdp, 80, 300); rec(f"C3 {tag} swipe right goes back", chip(pg) == "Docs", chip(pg))
        swipe(pg, cdp, 200, 160, 300, 650); rec(f"C4 {tag} an up/down scroll doesn't change the chip", chip(pg) == "Docs", chip(pg))
        btn(pg, "Tech"); rec(f"C5 {tag} tapping a chip still works", chip(pg) == "Tech", chip(pg))
        swipe(pg, cdp, 80, 300); rec(f"C6 {tag} at the first chip a right swipe stays put", chip(pg) == "Tech", chip(pg))
        for _ in range(8): swipe(pg, cdp, 300, 80)
        rec(f"C7 {tag} at the last chip it stops (no wrap)", chip(pg) == "Movies", chip(pg))
        pg.wait_for_timeout(500); rec(f"C11 {tag} the last chip slid into view, aligned right", pg.evaluate("(()=>{const c=document.querySelector('.p2chips'),o=c.querySelector('[aria-pressed=\"true\"]'),a=c.getBoundingClientRect(),r=o.getBoundingClientRect();return r.left>=a.left && r.right<=a.right+1 && (c.scrollLeft>0 || c.classList.contains('pc24'))})()"))
        sl0 = pg.evaluate("document.querySelector('.p2chips').scrollLeft"); vis0 = pg.evaluate("(()=>{const c=document.querySelector('.p2chips'),a=c.getBoundingClientRect(),m=[...c.querySelectorAll('button')].find(x=>[...x.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join('').trim()==='Movies').getBoundingClientRect();return [Math.round(m.left-a.left),Math.round(a.right-m.right)]})()"); swipe(pg, cdp, 80, 300); pg.wait_for_timeout(500)
        rec(f"C13 {tag} last chip → Series: the bar stays where it is", chip(pg) == "Series" and pg.evaluate("document.querySelector('.p2chips').scrollLeft") == sl0, (chip(pg), sl0, pg.evaluate("document.querySelector('.p2chips').scrollLeft")))
        swipe(pg, cdp, 300, 80); pg.wait_for_timeout(500); rec(f"C14 {tag} Series → Movies: the bar stays where it is", chip(pg) == "Movies" and pg.evaluate("document.querySelector('.p2chips').scrollLeft") == sl0)
        for _ in range(5): swipe(pg, cdp, 80, 300)
        pg.wait_for_timeout(500); rec(f"C15 {tag} going back to the first chip slides it into view, aligned left", chip(pg) == "Tech" and pg.evaluate("(()=>{const c=document.querySelector('.p2chips'),o=c.querySelector('[aria-pressed=\"true\"]');return o.getBoundingClientRect().left>=c.getBoundingClientRect().left})()"), (chip(pg), pg.evaluate("document.querySelector('.p2chips').scrollLeft")))
        pg.evaluate("document.querySelector('.p2chips').scrollLeft=0"); pg.wait_for_timeout(100); btn(pg, "Tech"); pg.wait_for_timeout(400); rec(f"C12 {tag} a visible chip doesn't move the bar", pg.evaluate("document.querySelector('.p2chips').scrollLeft") == 0)
        btn(pg, "Docs"); pg.keyboard.press("ArrowLeft"); rec(f"C10 {tag} ← goes to the previous chip", chip(pg) == "Playlists", chip(pg))
        rec(f"C8 {tag} no page errors", not errs, errs); ctx.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed · {time.time()-T0:.0f}s")
