# layer: e2e
# V4.2 piece 2 (staging 5 Dec): Chrissi's per-person setting. On her profile: no Tech (Watching rows, Next chips, Discover shelf),
# no ⚡ points chip, no 📻 Radio. My profile is unchanged (and a golden screenshot of my Watching is compared in goldens.py).
import http.server, socketserver, threading, os, time, re
TECH = lambda xs: any(re.match(r"^\W*Tech\d*$", x) for x in xs)  # the Tech shelf chip, not the genre Sci-fi / Tech
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LISTS = "{lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':['i:doc|1- Business/Company Man'],Series:['i:tv|Friends'],Movies:[],Other:[]}}"
def init(who):
    key = "proto2" if who == "javier" else who + ":proto2"
    return "localStorage.setItem('ff-profile','%s');localStorage.setItem('%s', JSON.stringify(%s));" % (who, key, LISTS)
LOOK = """(()=>{var t=s=>[...document.querySelectorAll(s)].map(e=>e.textContent.trim());var l=document.querySelector('.nowlbl.nwtl');
return {rows:t('.p2list .p2r .m').concat(t('.p2list .p2r .k')), pt:l?l.getAttribute('data-pt'):null, radio:!!document.querySelector('.nowlbl .rdc'), card:t('.nowc small')}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(who, q="?staging"):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script(init(who))
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return pg, errs
    def tab(pg, name):
        pg.evaluate("n=>{var b=[...document.querySelectorAll('button,a,div')].filter(e=>e.children.length<4&&e.textContent.trim().startsWith(n));(b.find(e=>e.closest('nav,.tabs,#tabs'))||b[0]).click()}", name); pg.wait_for_timeout(700)
    pg, errs = go("chrissi"); s = pg.evaluate(LOOK)
    rec("C1 Chrissi: no Tech on Watching (card or rows)", not any("Tech" in x for x in s["rows"] + s["card"]), s)
    rec("C2 Chrissi: her series and doc are on Watching", any("Friends" in x for x in s["rows"] + s["card"]) and any("Docs" in x for x in s["rows"] + s["card"]), s)
    rec("C3 Chrissi: no ⚡ points chip", s["pt"] is None, s)
    rec("C4 Chrissi: no \U0001F4FB Radio button", not s["radio"], s)
    tab(pg, "Next"); chips = pg.evaluate("[...document.querySelectorAll('.p2chips button')].map(b=>b.textContent.replace(/\\d+/g,'').trim())")
    rec("C5 Chrissi: Next chips have no Tech", chips and not any("Tech" in c for c in chips), chips)
    tab(pg, "Discover"); sh = pg.evaluate("document.body.innerText")
    SH = "[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().top<160).map(b=>b.textContent.trim())"
    sv = pg.evaluate(SH)
    rec("C6 Chrissi: Discover shelf chips have no Tech (Movies, Series, Docs…)", any("Movies" in x for x in sv) and not TECH(sv), sv)
    rec("C7 no page errors (Chrissi)", not errs, errs); pg.close()
    pg, errs = go("javier"); s = pg.evaluate(LOOK)
    rec("C8 me: Tech still on Watching", any("Tech" in x for x in s["rows"] + s["card"]), s)
    rec("C9 me: ⚡ points chip still there", bool(s["pt"]), s)
    tab(pg, "Next"); chips = pg.evaluate("[...document.querySelectorAll('.p2chips button')].map(b=>b.textContent.replace(/\\d+/g,'').trim())")
    rec("C10 me: Next chips still start with Tech", bool(chips) and "Tech" in chips[0], chips)
    tab(pg, "Discover"); sv = pg.evaluate(SH)
    rec("C12 me: Discover still has the Tech shelf", TECH(sv), sv)
    rec("C11 no page errors (me)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
