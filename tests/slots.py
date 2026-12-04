# Fast area test (30 Nov): Watching slots, one per kind; Docu and Series flip sideways to a 2nd slot (staging)
# layer: e2e
import http.server, socketserver, threading, os, time, json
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
LISTS = {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"],
  "Docu-series": ["i:doc|5- Japan/Begin Japanology (2000)", "i:doc|2- Sports/2- Tennis/(--) Singles/Djokovic - The wolf in winter (2026).mp4"],
  "Series": ["i:tv|Murder She Wrote", "i:tv|Gold Rush", "i:tv|X-Files"], "Movies": [], "Other": []}
SEED = "l=>{const d=JSON.parse(localStorage.getItem('proto2')||'{}'); d.lists=l; localStorage.setItem('proto2', JSON.stringify(d)); localStorage.removeItem('lastplay');}"
def ids(pg, sel): return pg.evaluate("s=>[...document.querySelectorAll(s)].map(e=>e.dataset.id)", sel)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging", ""]:
      for size, vp in ([("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})] if q else [("phone", {"width": 390, "height": 844})]):
        tag = f"[{size}{' live' if not q else ''}]"
        pg = b.new_page(viewport=vp, has_touch=size == "phone"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script("window.__go=function(){}")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_selector(".p2list", timeout=8000)
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list", timeout=8000); pg.wait_for_timeout(300)
        if not q:
            rec(f"S9 {tag} live (30 Nov): slots on, Movie shows its empty slot", pg.evaluate("!!document.querySelector('.p2slot') && !!document.querySelector('.p2empty')"))
            rec(f"S8 {tag} no page errors", not errs, errs); pg.close(); continue
        bd = pg.evaluate("[...document.querySelectorAll('.p2r')].filter(r=>/Steve Jobs|GSP/.test(r.textContent)).map(r=>(r.querySelector('.badge')||{}).textContent||'')")
        rec(f"S10 {tag} staging (1 Dec): folder pictures show just the position (7), E7 for TOC; no 7/20", bd and all("/" not in x for x in bd) and all(x.isdigit() or x.startswith("E") for x in bd if x), bd)
        now = pg.evaluate("document.querySelector('.nowc b')?.textContent")
        rec(f"S1 {tag} Docu and Series each sit in one slot row with 2 pages", ids(pg, ".p2slot .p2r") == LISTS["Docu-series"] + LISTS["Series"][:2], ids(pg, ".p2slot .p2r"))
        rec(f"S2 {tag} each slot has 2 dots, the first lit", pg.evaluate("[...document.querySelectorAll('.p2dots')].map(d=>d.children.length+':'+[...d.children].findIndex(i=>i.className==='on'))") == ["2:0", "2:0"])
        rows = pg.evaluate("[...document.querySelectorAll('.p2list > *')].map(e=>e.className.split(' ')[0])")
        rec(f"S3 {tag} one row per kind, Movie shows an empty slot", rows[-1] == "p2r" and pg.evaluate("document.querySelector('.p2list > :last-child').classList.contains('p2empty') && document.querySelector('.p2empty').textContent.includes('Movie')") , rows)
        pg.evaluate("document.querySelectorAll('.p2slot')[1].querySelector('.p2pg').scrollTo({left:99999})"); pg.wait_for_timeout(400)
        rec(f"S4 {tag} flipping the Series slot lights the 2nd dot", pg.evaluate("[...document.querySelectorAll('.p2dots')[1].children].map(i=>i.className)") == ["", "on"])
        if size == "desktop":
            pg.evaluate("document.querySelectorAll('.p2slot')[0].scrollIntoView({block:'center'})"); pg.hover(".p2slot >> nth=0"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(500)
            rec(f"S5 {tag} → over the Docu slot flips it", pg.evaluate("[...document.querySelectorAll('.p2dots')[0].children].map(i=>i.className)") == ["", "on"])
        pg.evaluate("document.querySelector('.p2r[data-id=\"i:tv|Gold Rush\"]').scrollIntoView({block:'center',inline:'nearest'})"); pg.wait_for_timeout(300)
        pg.evaluate("(()=>{const e=document.querySelector('.p2r[data-id=\"i:tv|Gold Rush\"] .p2v');const r=e.getBoundingClientRect();window.__xy=[r.x+r.width/2,r.y+r.height/2]})()")
        xy = pg.evaluate("window.__xy"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(500)
        L = pg.evaluate("JSON.parse(localStorage.getItem('proto2')).lists.Series")
        rec(f"S6 {tag} playing the 2nd slot moves it in front (saved)", L[:2] == ["i:tv|Gold Rush", "i:tv|Murder She Wrote"], L)
        rec(f"S7 {tag} Now watching shows it; the other series sits next to it on top (V-Fix1, 4 Dec), not in the rows", "Million Dollar" in (pg.evaluate("document.querySelector('.nowc b')?.textContent") or "") and "i:tv|Murder She Wrote" in ids(pg, ".nwcar .nowc") and "i:tv|Murder She Wrote" not in ids(pg, ".p2list .p2r"), (pg.evaluate("document.querySelector('.nowc b')?.textContent"), ids(pg, ".p2list .p2r")))
        if size == "phone": pg.screenshot(path="/tmp/slots_phone.png", full_page=True)
        rec(f"S8 {tag} no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed · {time.time()-T0:.0f}s")
