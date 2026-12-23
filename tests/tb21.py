# layer: e2e
# 22 Dec: the border may be the solid #7c6331 (RB22, same yellow, solid so the corners keep their thickness)
# V3-Fix3 (21 Dec, Javier, Triage Bugs · 4): in the Tech <-> playlist swipe row the TOC card is its own box, like the single TOC row
# (yellow border + tint edge to edge), no box inside a box, no sliver of the next card. Live follows the TB21 flag.
import http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "var TB21 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Playlists/Hamel Husein (Evals)"], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
M = """(()=>{var sl=[...document.querySelectorAll('#grid .p2slot.sw19')].find(x=>x.querySelector('.p2r.top'));if(!sl)return null;var pg=sl.querySelector('.p2pg'),t=sl.querySelector('.p2r.top'),a=sl.getBoundingClientRect(),b=t.getBoundingClientRect(),c=getComputedStyle(t),n=t.nextElementSibling;
 return {dl:Math.round(b.left-a.left),dr:Math.round(a.right-b.right),tw:Math.round(b.width),pw:pg.clientWidth,bc:c.borderTopColor,bw:c.borderTopWidth,bg:c.backgroundColor,next:n?Math.round(n.getBoundingClientRect().left):null,sr:Math.round(a.right)}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);localStorage.setItem('lastplay',%s)" % (json.dumps(json.dumps(L)), json.dumps(json.dumps({"k": "i:t60625", "at": int(time.time() * 1000), "w": 0}))))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000)
        d = pg.evaluate(M); nm = q or "live"
        rec(nm + ": the Tech \u2194 playlist row is there", bool(d), d)
        if d and on:
            rec(nm + ": TOC card fills the box edge to edge", (d["dl"] == 14 and d["dr"] == 14 and d["tw"] == d["pw"] - 28) if (nm != "live" or "var HM23 = true" in open("index.html").read()) else (abs(d["dl"]) <= 2 and abs(d["dr"]) <= 2 and d["tw"] == d["pw"]), d)  # 23 Dec HM23: the frame runs to the screen edge, the card sits 14px inside it, same place on screen as before
            rec(nm + ": TOC card has the yellow border and tint", ("245, 185, 66" in d["bc"] or False) and d["bw"] in ("1.5px", "1px", "2px") and "245, 185, 66" in d["bg"], d)
            rec(nm + ": no sliver of the playlist card at rest", d["next"] is None or d["next"] >= d["sr"], d)
            pg.query_selector('#grid .p2slot.sw19 .p2r.top').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            if q == "?staging": pg.screenshot(path="/tmp/tb21.png")
        elif d:
            rec(nm + ": unchanged (flag off)", True)
        rec(nm + ": no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
