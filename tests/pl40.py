# layer: e2e
# V3.7.3 (staging 9 Dec, Javier; mockup v1 options 1 + 5): points lock. At ⚡ −40 Fun (movies, series, non-Business docs) pauses until
# the balance is back to 0: grey cards with a 🔒 on Watching, Next and Discover, a tap shows why and plays nothing, the ⚡ chip turns red.
# Tech, Playlists and Business docs stay open. Javier's profile only. Live since 9 Dec 17:0x on Javier's go.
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
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Steve Jobs/1996-1999 (Apple Comeback)"], "Docu-series": ["i:doc|2- Sports/2- Tennis/(--) Singles/Djokovic - The wolf in winter (2026).mp4"], "Series": ["i:tv|Rick and Morty"], "Movies": ["i:movie|1- Making it/The Social Reckoning (2026).mp4"], "Other": []}}
TODAY = datetime.date.today().isoformat()
def init(fun_min, lock=None, who="javier"):
    log = {"tdev": {TODAY: {"g": 0, "gf": 0, "f": fun_min * 60}}}
    s = "localStorage.setItem('ff-profile','%s');localStorage.setItem('proto2', %s);localStorage.setItem('ptlog', %s);" % (who, json.dumps(json.dumps(L)), json.dumps(json.dumps(log)))
    if lock is not None: s += "localStorage.setItem('ptlock','%s');" % lock
    if who == "chrissi": s = s.replace("localStorage.setItem('proto2'", "localStorage.setItem('chrissi:proto2'").replace("localStorage.setItem('ptlog'", "localStorage.setItem('chrissi:ptlog'").replace("localStorage.setItem('ptlock'", "localStorage.setItem('chrissi:ptlock'")
    return s
ST = """(()=>{var o={};document.querySelectorAll('.p2list .p2r[data-id]').forEach(function(r){o[r.dataset.id.split('/').pop()]=r.classList.contains('pllk')});
 var l=document.querySelector('.nowlbl.nwtl'),n=document.querySelector('.nowc');return {pl:document.documentElement.classList.contains('pl40'),rows:o,hero:n?n.classList.contains('pllk'):null,chip:l?l.getAttribute('data-pt'):null,
 car:[].map.call(document.querySelectorAll('.nwcar .nowc'),function(e){return [e.dataset.id,e.classList.contains('pllk')]}),
 red:l?getComputedStyle(l,'::after').color:null}})()"""
FUN = ("Djokovic - The wolf in winter (2026).mp4", "i:tv|Rick and Morty", "The Social Reckoning (2026).mp4")
GROW = ("GSP Series", "1996-1999 (Apple Comeback)")
def open_pl(c): return any(GROW[1] in (i or "") and not lk for i, lk in c["car"])  # 20 Dec (V7.2): the playlist is the 2nd card of the Tech swipe
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def open_(q, ini):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        pg.add_init_script(ini); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500); return pg, errs
    # staging, balance −42
    pg, errs = open_("?staging", init(42)); c = pg.evaluate(ST); rows = c["rows"]
    rec("P1 [staging] at ⚡ −42 the lock is on and the chip shows −42", c["pl"] and c["chip"] and "-42" in c["chip"], c)
    rec("P2 [staging] Fun rows grey + 🔒: tennis doc, series, movie", all(rows.get(k) for k in FUN), rows)
    rec("P3 [staging] Growth stays open: Tech hero and the playlist beside it", c["hero"] is False and open_pl(c), c)
    rec("P4 [staging] the ⚡ chip turns red", c["red"] == "rgb(255, 107, 94)", c["red"])
    pg.locator(".p2list .p2r.pllk").first.click(); pg.wait_for_timeout(400)
    t = pg.evaluate("(()=>{var t=document.getElementById('toast');return t&&!t.hidden?t.textContent:''})()")
    rec("P5 [staging] a tap on a locked card says why and plays nothing", "Locked at" in t and not pg.evaluate("!!document.getElementById('plov')"), t)
    rec("P6 [staging] the lock is saved on this device", pg.evaluate("localStorage.getItem('javier:oclock')||localStorage.getItem('oclock')||localStorage.getItem('javier:ptlock')||localStorage.getItem('ptlock')") == "1")
    pg.click("text=Next >> nth=-1"); pg.wait_for_timeout(1200)
    try: pg.click(".p2chips button:has-text('Movies')", timeout=3000); pg.wait_for_timeout(800)
    except Exception: pass
    nx = pg.evaluate("(()=>{var a=[].map.call(document.querySelectorAll('.p2list .p2n[data-id]'),function(e){return e.classList.contains('pllk')});return a})()")
    rec("P7 [staging] Next: movies grey + 🔒", len(nx) > 0 and all(nx), nx)
    (lambda q: q.first.click() if q.count() and q.first.is_visible() else None)(pg.locator(".p2par button:text-is('Tech')"))  # PC24 (24 Dec): on the phone the Tech chip sits under its parent
    pg.click(".p2chips button:has-text('Tech')"); pg.wait_for_timeout(800)
    nt = pg.evaluate("[].map.call(document.querySelectorAll('.p2list .p2n[data-id]'),function(e){return e.classList.contains('pllk')})")
    rec("P8 [staging] Next: Tech stays open", len(nt) > 0 and not any(nt), nt)
    pg.click("text=Discover >> nth=-1"); pg.wait_for_timeout(1500)
    dc = pg.evaluate("[document.querySelectorAll('.card').length, document.querySelectorAll('.card.pllk').length]")
    rec("P9 [staging] Discover: Fun cards grey + 🔒", dc[1] > 0, dc)
    rec("P10 [staging] no page errors", not errs, errs); pg.close()
    # holds between −40 and 0, opens at 0
    pg, errs = open_("?staging", init(20, "1")); c = pg.evaluate(ST)
    rec("P11 [staging] once locked, ⚡ −20 keeps the lock", c["pl"] and all(c["rows"].get(k) for k in FUN), c)
    pg.close()
    pg, errs = open_("?staging", init(20, "0")); c = pg.evaluate(ST)
    rec("P12 [staging] never locked, ⚡ −20 stays open", not c["pl"] and not any(c["rows"].values()), c)
    pg.close()
    pg, errs = open_("?staging", init(0, "1")); c = pg.evaluate(ST)
    rec("P13 [staging] back at ⚡ 0 the lock lifts", not c["pl"] and not any(c["rows"].values()), c)
    pg.close()
    # Chrissi: no points, no lock
    pg, errs = open_("?staging", init(42, None, "chrissi")); c = pg.evaluate(ST)
    rec("P14 [staging] Chrissi: no lock", not c["pl"] and not any(c["rows"].values()), c)
    rec("P15 [staging] Chrissi: no page errors", not errs, errs); pg.close()
    # live unchanged
    pg, errs = open_("", init(42)); c = pg.evaluate(ST)
    rec("P16 [live] live since 9 Dec 17:0x (Javier's go): at ⚡ −42 Fun locks, Growth open, chip red", c["pl"] and all(c["rows"].get(k) for k in FUN) and c["hero"] is False and open_pl(c) and c["red"] == "rgb(255, 107, 94)", c)
    rec("P17 [live] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
