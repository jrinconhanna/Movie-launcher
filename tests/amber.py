# layer: e2e
# V3.7.1 fix (staging 4 Dec): only a Tech channel (TOC, Reforge, Juran...) gets the amber focus look, on the card, the rows and Next.
# With no Tech channel on Watching, nothing is amber.
import http.server, socketserver, threading, os, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
def lists(tech, pl):
    return "localStorage.setItem('proto2', JSON.stringify({lists:{Tech:%s,Playlists:%s,'Docu-series':[],Series:['i:tv|Rick and Morty'],Movies:[],Other:[]}}));" % (tech, pl)
AMB = "(()=>{var c=document.querySelector('.nowc');return {card:c?c.className.includes('istoc'):null, cardText:c?c.innerText.split('\\n')[0]:'', top:[...document.querySelectorAll('.p2r.top')].map(r=>r.innerText.split('\\n').slice(0,2).join(' '))}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(tech, pl, q="?staging"):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script(lists(tech, pl))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    pg, errs = go("[]", "[]")
    a = pg.evaluate(AMB); rec("A1 no Tech on Watching: the Rick and Morty card is not amber", a["card"] is False, a)
    rec("A2 no Tech: no row is amber", a["top"] == [], a); rec("A3 no page errors", not errs, errs); pg.close()
    pg, errs = go("[]", "['f:Steve Jobs/1996-1999 (Apple Comeback)']")
    a = pg.evaluate(AMB); rec("A4 a Playlists channel first (Steve Jobs): not amber", a["card"] is False and a["top"] == [], a); pg.close()
    pg, errs = go("['f:Lean/Joseph Juran/Juran on Quality Planning']", "[]")
    a = pg.evaluate(AMB); rec("A5 a Tech channel that isn't TOC (Juran) gets the amber focus look", a["card"] is True or len(a["top"]) == 1, a); pg.close()
    pg, errs = go("['f:TOC/GSP Series']", "[]")
    a = pg.evaluate(AMB); rec("A6 TOC still gets the amber focus look", a["card"] is True or len(a["top"]) == 1, a); rec("A7 no page errors", not errs, errs); pg.close()
    pg, errs = go("[]", "[]", "")
    a = pg.evaluate(AMB); rec("A8 live: no Tech on Watching, the card is not amber", a["card"] is False and a["top"] == [], a); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
