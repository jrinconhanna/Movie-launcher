# layer: e2e
# V4.2 piece 3 (staging 5 Dec): Chrissi's Discover > Movies. The filter menu has Show (Unwatched / Watched / All) and Group (Genres / Themes),
# opening on Genres. Themes come from Movies > 0- Collections (#Christmas: 21). Collections movies never make a genre chip, and land in Next > Movies.
# My Discover is unchanged: the plain three-option filter, no Collections movies.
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
LIB = json.load(open(ROOT + "/library.json", encoding="utf-8"))
COLL = [i["title"] for i in LIB["items"] if i.get("group") == "Collections" and i.get("category") == "Christmas"]
def init(who):
    key = "proto2" if who == "javier" else who + ":proto2"
    view = "view" if who == "javier" else who + ":view"
    return ("localStorage.setItem('ff-profile','%s');localStorage.setItem('%s', JSON.stringify({lists:{Tech:[],Playlists:[],'Docu-series':[],Series:[],Movies:[],Other:[]}}));"
            "localStorage.setItem('%s', JSON.stringify({shelf:'Movies',cat:'All',wf:'all'}));") % (who, key, view)
CH = "[...document.querySelectorAll('#chips button')].map(b=>b.textContent.replace(/\\s+/g,' ').trim().replace(/(\\D)(\\d)/,'$1 $2').replace(/  +/g,' '))"
OPT = "[...document.querySelectorAll('#wf optgroup')].map(g=>g.label+':'+[...g.querySelectorAll('option')].map(o=>o.textContent).join(','))"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def go(who):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script(init(who))
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(2500)
        pg.evaluate("()=>{var b=[...document.querySelectorAll('button,a,div')].filter(e=>e.children.length<4&&e.textContent.trim().startsWith('Discover'));(b.find(e=>e.closest('nav,.tabs,#tabs'))||b[0]).click()}"); pg.wait_for_timeout(800)
        return pg, errs
    rec("T0 the library has the 21 Christmas movies (group Collections)", len(COLL) == 21, COLL)
    pg, errs = go("chrissi")
    og = pg.evaluate(OPT)
    rec("T1 her filter menu: Show (Unwatched, Watched, All) and Group (Genres, Themes), Genres ticked", og == ["Show:Unwatched,Watched,All", "Group:Genres ✓,Themes"], og)
    ch = pg.evaluate(CH)
    rec("T2 opens on Genres: All first, no genre called Christmas or Collections", ch and ch[0].startswith("All") and not any(c.startswith(("Christmas", "Collections", "#")) for c in ch), ch[:6])
    nmov = len([i for i in LIB["items"] if i.get("group") == "Movies"])
    rec("T3 her All includes the 21 Christmas movies", ch and ch[0] == "All %d" % (nmov + 21), (ch[:1], nmov))
    pg.select_option("#wf", "g:Themes"); pg.wait_for_timeout(500)
    ch = pg.evaluate(CH); titles = pg.evaluate("[...document.querySelectorAll('#grid .card')].map(c=>c.textContent)")
    rec("T4 Group › Themes: one chip #Christmas 21, selected", ch == ["#Christmas 21"] and pg.evaluate("document.querySelector('#chips button').getAttribute('aria-pressed')") == "true", ch)
    rec("T5 #Christmas shows exactly the 21 Christmas movies", len(titles) == 21 and all(any(t in x for x in titles) for t in COLL), (len(titles), titles[:3]))
    rec("T6 the menu now ticks Themes and still shows All / Unwatched / Watched", pg.evaluate(OPT) == ["Show:Unwatched,Watched,All", "Group:Genres,Themes ✓"], pg.evaluate(OPT))
    pg.evaluate("document.querySelector('#grid .card button[aria-label=\"Add to top of Next\"]').click()"); pg.wait_for_timeout(500)
    L = pg.evaluate("JSON.parse(localStorage.getItem('proto2')||'{}')")
    rec("T7 a Christmas movie added to Next goes to her Movies list", any("0- Collections/Christmas" in x for x in (L.get("lists") or {}).get("Movies", [])), L.get("lists"))
    pg.select_option("#wf", "g:Genres"); pg.wait_for_timeout(400)
    rec("T8 back to Genres: All again", (pg.evaluate(CH) or [""])[0].startswith("All"), pg.evaluate(CH)[:3])
    rec("T9 no page errors (Chrissi)", not errs, errs); pg.close()
    pg, errs = go("javier")
    rec("T10 my filter is unchanged: three options, no groups", pg.evaluate(OPT) == [] and pg.evaluate("[...document.querySelectorAll('#wf option')].map(o=>o.value)") == ["unwatched", "watched", "all"], pg.evaluate(OPT))
    ch = pg.evaluate(CH)
    rec("T11 my Movies have no Christmas collection (All = my movies only)", ch and ch[0] == "All %d" % nmov, (ch[:1], nmov))
    rec("T12 no page errors (me)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
