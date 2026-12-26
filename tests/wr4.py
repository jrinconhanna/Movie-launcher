# layer: e2e
# V3-Fix2 item 10 piece 4 (staging 9 Dec, Javier): the date under each Watching title, hero and rows: talks "Mon YYYY" (library
# year/month), series the next episode's air year (eps file), docs and movies the release year; nothing when unknown (GSP). Same gaps on
# the hero and rows: label to title 4px, title to date 3px. Live since 9 Dec 13:1x.
import http.server, socketserver, threading, os, time, json
import libpin  # 26 Dec: a few series pinned, so the test does not change with what Javier watches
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
INIT = "localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2', %s);localStorage.setItem('lastplay', %s);localStorage.setItem('learndone', %s);" % (json.dumps(json.dumps(L)), json.dumps(json.dumps({"k": "v:t:a8fe949099ae", "at": int(time.time() * 1000), "w": 0})), json.dumps(json.dumps(['GSP Series:%d' % i for i in range(1, 7)] + ['t:1ac21ea3b4ed', 't:7ae14eda806b'])))
CHK = """(()=>{var o={};document.querySelectorAll('.p2list .p2r[data-id]').forEach(function(r){var d=r.querySelector('.wrd'),t=r.querySelector('.t'),m=r.querySelector('.m');o[(t||{}).textContent]={d:d?d.textContent:null,g1:m&&t?Math.round(t.getBoundingClientRect().top-m.getBoundingClientRect().bottom):null,g2:d&&t?Math.round(d.getBoundingClientRect().top-t.getBoundingClientRect().bottom):null}});
 var n=document.querySelector('.nowc'),hd=n&&n.querySelector('.wrd'),hb=n&&n.querySelector('.bd>b'),hs=n&&n.querySelector('.bd>small');
 return {rows:o,hero:hd?hd.textContent:null,hg1:hs&&hb?Math.round(hb.getBoundingClientRect().top-hs.getBoundingClientRect().bottom):null,hg2:hd&&hb?Math.round(hd.getBoundingClientRect().top-hb.getBoundingClientRect().bottom):null}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
        libpin.pin(pg); pg.add_init_script(INIT); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4500)
        c = pg.evaluate(CHK); rows = c["rows"]; g = lambda k: next((v for t, v in rows.items() if t and t.startswith(k)), {})
        gsp = pg.evaluate("(()=>{var e=[...document.querySelectorAll('.nowc[data-id=\"f:TOC/GSP Series\"],.p2r[data-id=\"f:TOC/GSP Series\"]')][0];return e?e.textContent:''})()")
        if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
            rec("D1 [staging] series: the next episode's air year (Rick S6 E2 = 2022)", g("Rick: A Mort").get("d") == "2022", rows)
            rec("D2 [staging] docs and movies: release year (Djokovic 2026, The Social Reckoning 2026)", g("Novak").get("d") == "2026" and g("The Social").get("d") == "2026", rows)
            rec("D3 [staging] GSP: the course year from data/courses.json (1999, since 9 Dec 11:0x)", "1999" in gsp, gsp)
            rec("D4 [staging] the card opens on GSP and shows the course year (25 Dec, SP25: a fresh open starts on TOC)", c["hero"] == "1999", c["hero"])
            rec("D5 [staging] same gaps hero and rows: label to title 4px, title to date 3px (hero date sits in the label since 18 Dec, WV18)", c["hg1"] == 4 and (c["hg2"] in (None, 3) or c["hg2"] < 0) and all(v["g1"] == 4 and (v["g2"] in (None, 3) or v["g2"] < 0) for v in rows.values()), c)
        else:
            rec("D6 [live] unchanged: no date lines", c["hero"] is None and all(v["d"] is None for v in rows.values()), c)
        rec(f"D7 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
