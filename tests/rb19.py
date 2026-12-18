# layer: e2e
# 18 Dec (Javier's go): Watching's bottom bar like Radio's: always there on Watching, Next and Discover; line + handle, round Play,
# title, position / length. Staging only (RB19); live keeps the old bar that slides up when the card scrolls away.
import http.server, socketserver, threading, os, time, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LISTS = {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}
INIT = "localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2', %s);" % json.dumps(json.dumps({"lists": LISTS}))
BAR = """(()=>{var b=document.getElementById('nowbot');if(!b)return null;var r=b.getBoundingClientRect(),c=getComputedStyle(b);return {rb:b.classList.contains('rb19'),vis:c.opacity==='1'&&r.top<innerHeight&&r.height>30,t:(b.querySelector('.rfbt')||b.querySelector('b')||{}).textContent,pp:!!b.querySelector('.rfpp'),sk:!!b.querySelector('.rfsk'),th:!!b.querySelector('.th')}})()"""
def tab(pg, name):
    pg.evaluate("n=>{var b=[...document.querySelectorAll('#top button')].find(x=>x.textContent.trim().startsWith(n));if(b)b.click()}", name); pg.wait_for_timeout(700)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script(INIT); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        w = pg.evaluate(BAR)
        if True:  # 18 Dec 15:38 RB19 live: live = staging
            rec("B1 staging Watching: Radio-style bar shows at once, no scrolling (line, handle, round Play, title, no picture)", bool(w) and w["rb"] and w["vis"] and w["pp"] and w["sk"] and not w["th"] and bool(w["t"]), w)
            tab(pg, "Next"); n = pg.evaluate(BAR); rec("B2 staging Next: the bar stays", bool(n) and n["vis"] and n["t"] == w["t"], n)
            tab(pg, "Discover"); d = pg.evaluate(BAR); rec("B3 staging Discover: the bar stays", bool(d) and d["vis"] and d["t"] == w["t"], d)
            tab(pg, "Watching"); pg.evaluate("window.scrollTo(0,1e6)"); pg.wait_for_timeout(1700)
            gap = pg.evaluate("(()=>{var s=document.querySelector('#foot > details.set18'),b=document.getElementById('nowbot');return Math.round(b.getBoundingClientRect().top - s.getBoundingClientRect().bottom)})()")
            rec("B4 staging: scrolled to the end, Settings sits just above the bar (not behind it)", 4 <= gap <= 24, gap)
        else:
            rec("B5 live unchanged: old bar, hidden until the card scrolls away", (w is None) or (not w["rb"] and not w["vis"]), w)
        rec(f"B6 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
