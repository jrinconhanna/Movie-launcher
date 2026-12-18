# layer: e2e
"""18 Dec live (WV18): phone Watching = v3: card picture full width on top inside the box, title max 2 lines, rows 129x97.
Live and staging the same; desktop unchanged. Previous best: commit 9b04609.
Run: python3 tests/rt17.py"""
import http.server, os, socketserver, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)[:300]))
M = """(function(){var c=document.querySelector('.nowc'),i=c&&c.querySelector('.im'),g=c&&c.querySelector('.pgr'),p=c&&c.querySelector('.go36'),r=document.querySelector('.p2list .p2r:not(.p2empty) .p2v');
 function b(e){if(!e)return null;var x=e.getBoundingClientRect();return [Math.round(x.left),Math.round(x.top),Math.round(x.width),Math.round(x.height),Math.round(x.bottom)]}
 return {im:b(i),pg:b(g),go:b(p),row:b(r),card:b(c),rf:(r&&r.querySelector('img'))?getComputedStyle(r.querySelector('img')).filter:null,ry:(function(){var q=document.querySelector('.p2list .p2r:not(.p2empty)'),m=q&&q.querySelector('.m'),w=q&&q.querySelector('.wrd');return q?[!!(m&&m.querySelector('.yr23')),w?getComputedStyle(w).display:null]:null})()}})()"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME)
    def run(vp, q, title=False):
        pg = br.new_page(viewport=vp); pg.route("**/api.trakt.tv/**", lambda r: r.abort())
        pg.goto(f"http://127.0.0.1:{PORT}/index.html{q}"); pg.wait_for_timeout(1800)
        w = pg.query_selector('#whopick button')
        if w: w.click(); pg.wait_for_timeout(1200)
        if title: pg.evaluate("var b=document.querySelector('.nowc .bd>b');b.textContent='Managing People - Communication and Team Building in a Long Session'"); pg.wait_for_timeout(200)
        m = pg.evaluate(M)
        if title: m["tl"] = pg.evaluate("(()=>{var b=document.querySelector('.nowc .bd>b');return [b.scrollHeight,b.clientHeight,parseFloat(getComputedStyle(b).lineHeight)||26]})()")
        pg.close(); return m
    for lab, q in (("live", ""), ("staging", "?staging")):
        s = run({"width": 390, "height": 844}, q)
        if True:  # 18 Dec 10:15 (Javier, mockup v7.8): picture flush with the card's top and sides (FT18, live 10:19)
            rec(f"T1 phone {lab}: card picture flush with the card's top and sides, 16:9", s["im"] and s["im"][0] == s["card"][0] and s["im"][1] == s["card"][1] and s["im"][2] == s["card"][2] and abs(s["im"][3] - round(s["im"][2] * 9 / 16)) <= 1, (s["im"], s["card"]))
            rec(f"T2 phone {lab}: label and Play stay 14px in from the card", s["go"][0] - s["card"][0] == 14, (s["go"], s["card"]))
        rec(f"T3 phone {lab}: Play is under the progress", s["go"][1] > s["pg"][1], (s["go"], s["pg"]))
        if lab == "live": rec(f"T4 phone {lab}: row picture is 129x97", s["row"] and s["row"][2:4] == [129, 97], s["row"])
        else: rec(f"T4 phone {lab}: row picture is 100x67 (3:2, RP18, mockup v8.5)", s["row"] and s["row"][2:4] == [100, 67], s["row"])
        rec(f"T7 phone {lab}: row year " + ("on its own line" if lab == "live" else "in the label, no year line (RP18)"), s["ry"] == ([False, "block"] if lab == "live" else [True, "none"]), s["ry"])
        rec(f"T6 phone {lab}: row pictures " + ("full brightness" if lab == "live" else "dimmed to 70% (RP18)"), s["rf"] in ((None, "none") if lab == "live" else ("brightness(0.7)",)), s["rf"])
        t = run({"width": 390, "height": 844}, q, title=True)
        rec(f"T5 phone {lab}: a long card title stops at 2 lines", t["tl"][0] > t["tl"][1] and t["tl"][1] <= 2 * t["tl"][2] + 2, t["tl"])
    d = run({"width": 1280, "height": 900}, "")
    rec("T7 desktop live: card unchanged (big picture)", d["im"] and d["im"][2] > 300, d["im"])
    br.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
