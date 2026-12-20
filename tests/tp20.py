# layer: e2e
# V7.2 (20 Dec, Javier, mockup v1.1): Tech and Playlists share one slot on Watching. Piece 1: as a row (another kind on top),
# Tech left, playlist right, ◐ after the label, no separate Playlist row. Live follows the TP20 flag. Chrissi unchanged.
import http.server, socketserver, threading, os, json, time, re
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE_ON = "TP20 = true" in open(os.path.join(ROOT, "index.html")).read()
L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": ["f:Playlists/Hamel Husein (Evals)"], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
def go(b, q, lp=None, who="javier"):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
    key = "proto2" if who == "javier" else who + ":proto2"
    init = "localStorage.setItem('ff-profile','%s');localStorage.setItem('%s',%s);" % (who, key, json.dumps(json.dumps(L)))
    if lp: init += "localStorage.setItem('lastplay',%s);" % json.dumps(json.dumps({"k": lp, "at": int(time.time() * 1000), "w": 0}))
    pg.add_init_script(init); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3500); return pg, errs
S = """(()=>{var g=document.getElementById('grid'),rows=[...g.querySelectorAll('.p2r')].map(r=>({id:r.dataset.id,pair:!!r.closest('.p2pg'),hc:r.classList.contains('hcl')?'l':r.classList.contains('hcr')?'r':''}));
  var pg=[...g.querySelectorAll('.p2pg')].map(p=>[...p.children].map(c=>c.dataset.id));return {rows:rows,pairs:pg,hero:(g.querySelector('.nowc .bd')||{}).textContent||''}})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE_ON)):
        nm = q or "live"
        pg, errs = go(b, q, lp="i:t60625")
        d = pg.evaluate(S); tp = ["f:TOC/GSP Series", "f:Playlists/Hamel Husein (Evals)"]
        if on:
            rec(nm + ": series on top: Tech and the playlist are one swipe slot, Tech first", tp in d["pairs"], d)
            hc = {r["id"]: r["hc"] for r in d["rows"]}
            rec(nm + ": ◐ marks on both (left half on Tech, right half on the playlist)", hc.get(tp[0]) == "l" and hc.get(tp[1]) == "r", d["rows"])
            rec(nm + ": no separate Playlist row", sum(1 for r in d["rows"] if r["id"] == tp[1]) == 1, d["rows"])
            mk = pg.evaluate("(()=>{var r=document.querySelector('#grid .p2r.hcl .m');return r?getComputedStyle(r,'::after').content:''})()")
            rec(nm + ": the ◐ draws after the visible label", mk not in ("", "none"), mk)
        else:
            rec(nm + ": Tech and the playlist stay two rows (flag off)", not any(tp == x for x in d["pairs"]), d)
        rec(nm + ": series on top: no page errors", not errs, errs)
        if q == "?staging": pg.screenshot(path="/tmp/tp20.png")
        pg.close()
        pg, errs = go(b, q)
        d = pg.evaluate(S)
        C = """(()=>{var c=document.querySelector('#grid .nwcar .p2pg');if(!c)return null;var K=[...c.children];var n=Math.round(c.scrollLeft/Math.max(1,c.clientWidth));return {ids:K.map(x=>x.dataset.id),hc:K.map(x=>x.classList.contains('hcl')?'l':x.classList.contains('hcr')?'r':''),n:n}})()"""
        c = pg.evaluate(C)
        if on:
            rec(nm + ": Tech on top: the card swipes Tech → playlist, Tech left, ◐ halves", bool(c) and c["ids"] == tp and c["hc"] == ["l", "r"] and c["n"] == 0, c)
            rec(nm + ": Tech on top: no separate Playlist row", not any(r["id"] == tp[1] for r in d["rows"]), d["rows"])
        else:
            rec(nm + ": Tech on top: the playlist stays a row (flag off)", any(r["id"] == tp[1] for r in d["rows"]), d["rows"])
        rec(nm + ": Tech on top: no page errors", not errs, errs); pg.close()
        if on:
            pg, errs = go(b, q, lp="v:t:1a6cdf0dcdfd")
            c = pg.evaluate(C); d = pg.evaluate(S)
            TD = q == "?staging" or "var TD20 = true" in open(os.path.join(ROOT, "index.html")).read()
            rec(nm + (": playlist played last: the card still opens on TOC, Tech left (20 Dec, Bugs · 3)" if TD else ": playlist played last: the card opens on the playlist, Tech still left"), bool(c) and c["ids"] == tp and c["n"] == (0 if TD else 1), c)
            rec(nm + ": playlist played last: no separate Tech row", not any(r["id"] == tp[0] for r in d["rows"]), d["rows"])
            if q == "?staging": pg.screenshot(path="/tmp/tp20b.png")
            rec(nm + ": playlist played last: no page errors", not errs, errs); pg.close()
    pg, errs = go(b, "?staging", who="chrissi")
    d = pg.evaluate(S)
    rec("staging: Chrissi (no Tech): the playlist shows on its own (card or plain row), no Tech pair", ("Hamel" in d["hero"] or any(r["id"] == "f:Playlists/Hamel Husein (Evals)" and r["hc"] == "" for r in d["rows"])) and not any("f:Playlists/Hamel Husein (Evals)" in x for x in d["pairs"]), d)
    rec("staging: Chrissi: no page errors", not errs, errs); pg.close(); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
