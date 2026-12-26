# layer: e2e
# V3.7.3 fix (staging 9 Dec, Javier's screenshots 19:08-19:18): while locked, Now watching skips a locked row (shows the first open one,
# e.g. the TOC talk) and the locked movie drops into the list; the bottom mini player locks with the card; grey goes on pictures only
# (a filter on whole rows broke the fixed top and bottom bars on iPhone). Live: unchanged until the go.
import http.server, socketserver, threading, os, time, json, datetime
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIB = json.load(open(ROOT + "/library.json", encoding="utf-8"))
MV = "1- Making it/The Social Reckoning (2026).mp4"; MID = "i:movie|" + MV
TM = [i["tmdb"] for i in LIB["items"] if i["key"] == "movie|" + MV][0]
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": ["i:doc|2- Sports/2- Tennis/(--) Singles/Djokovic - The wolf in winter (2026).mp4"], "Series": ["i:tv|Rick and Morty"], "Movies": [MID], "Other": []}}
TODAY = datetime.date.today().isoformat()
SEL = """(()=>{var h=document.querySelector('.nowc'),b=document.getElementById('nowbot'),r=document.querySelector('.p2list .p2r.pllk');
 return {hero:h?h.dataset.id:null,heroLk:h?h.classList.contains('pllk'):null,rows:[].map.call(document.querySelectorAll('.p2list .p2r[data-id]'),function(e){return e.dataset.id}),
 bot:b?b.querySelector('.rfbt').textContent:null,botLk:b?b.querySelector('.in').classList.contains('pllk'):null,rowF:r?getComputedStyle(r).filter:null,picF:r?getComputedStyle(r.querySelector('.p2v,.th,.im')||r).filter:null}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def open_(q, fun):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2',%s);localStorage.setItem('lastplay',JSON.stringify({k:'i:m%s',at:Date.now(),w:1}));localStorage.setItem('ptlog',%s);" % (json.dumps(json.dumps(L)), TM, json.dumps(json.dumps({"dX": {TODAY: {"f": fun * 60}}}))))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500); return pg, errs
    pg, errs = open_("?staging", 44); c = pg.evaluate(SEL)
    rec("F1 [staging] locked: Now watching shows the first open row (TOC), not the locked movie I played last", c["hero"] == "f:TOC/GSP Series" and c["heroLk"] is False, c)
    rec("F2 [staging] the locked movie drops into the list, grey + 🔒", MID in c["rows"], c["rows"])
    rec("F3 [staging] grey on pictures only, no filter on the whole row (iPhone fixed bars)", c["rowF"] == "none" and "grayscale" in (c["picF"] or ""), c)
    pg.mouse.wheel(0, 900); pg.wait_for_timeout(600); c = pg.evaluate(SEL)
    rec("F4 [staging] the bottom mini player shows the open card and isn't locked", c["bot"] and "Social Reckoning" not in c["bot"] and c["botLk"] is False, c)
    rec("F5 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = open_("?staging", 0); c = pg.evaluate(SEL)
    rec("F6 [staging] not locked: the movie I played last stays on Now watching", c["hero"] == MID and c["heroLk"] is False, c); pg.close()
    pg, errs = open_("", 44); c = pg.evaluate(SEL)
    rec("F7 [live] live since 10 Dec: Now watching skips the locked movie, grey on pictures only", c["hero"] == "f:TOC/GSP Series" and c["heroLk"] is False and c["rowF"] == "none", c)
    rec("F8 [live] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
