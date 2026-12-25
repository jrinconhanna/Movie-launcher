# layer: e2e
# SP25 (staging 25 Dec 17:05, Javier's go): play a Steve Jobs video, close it: the top card stays on Steve Jobs (it jumped to TOC, TD20 20 Dec). It holds when the page redraws;
# swiping back to TOC stays on TOC; a fresh open starts on TOC; playing TOC shows TOC. Live follows the SP25 flag.
import http.server, socketserver, threading, os, json, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "SP25 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(); A = json.load(open(ROOT + "/library.json", encoding="utf-8"))
PA = "Steve Jobs/1996-1999 (Apple Comeback)"; F, T = "f:" + PA, "f:TOC/GSP Series"
V = [v for v in A["learn"] if v.get("trail") == PA.split("/") and not v.get("old")]; G = [v for v in A["learn"] if v.get("trail") == ["TOC", "GSP Series"] and not v.get("old")]; DOC = ["i:" + x["key"] for x in A["items"] if x.get("group") == "Docs"][:1]
fake = [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(3240 * 1e7)} for i, v in enumerate(V + G)]; H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url; b = {"Items": fake} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "m", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
SEE = "()=>[...document.querySelectorAll('.nowc')].filter(c=>{const r=c.getBoundingClientRect(),m=r.x+r.width/2;return m>0&&m<innerWidth}).map(c=>c.dataset.id)"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        c = b.new_context(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ff-profile": "javier", "proto2": json.dumps({"lists": {"Tech": [T], "Playlists": [F], "Docu-series": DOC, "Series": [], "Movies": [], "Other": []}}), "learndone": json.dumps([v["id"] for v in V[:2] + G[:7]]), "pmlists": json.dumps({PA: {"now": [V[i]["id"] for i in (6, 7, 8)], "back": [], "at": 9}}), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"m"', "lastplay": json.dumps({"k": "v:" + G[7]["id"], "at": 5, "w": 0})}
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(){}" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); nm = q or "live"
        def play(i):
            pg.evaluate("id=>{const c=document.querySelector(`.nowc[data-id='${id}']`);c.scrollIntoView({inline:'start',block:'nearest'});c.querySelector('.go36').click()}", i); pg.wait_for_timeout(900); ok = pg.locator("#plov").count() == 1; pg.evaluate("document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(900); return ok
        rec(nm + ": opens on TOC", pg.evaluate(SEE) == [T], pg.evaluate(SEE)); ok = play(F); s = pg.evaluate(SEE)
        if not on: rec("live: unchanged until the go, TOC after Steve Jobs", ok and s == [T], (ok, s)); rec("live: no page errors", not errs, errs); c.close(); continue
        rec(nm + ": Steve Jobs played and closed: the card stays on Steve Jobs", ok and s == [F], (ok, s)); pg.screenshot(path="/tmp/sp25.png")
        pg.evaluate("()=>[...document.querySelectorAll('#top button')].find(b=>/Next/.test(b.textContent)).click()"); pg.wait_for_timeout(400); pg.evaluate("()=>[...document.querySelectorAll('#top button')].find(b=>/Watching/.test(b.textContent)).click()"); pg.wait_for_timeout(700); s = pg.evaluate(SEE); rec(nm + ": to Next and back: still Steve Jobs", s == [F], s)
        rec(nm + ": TOC is still one swipe to the left", pg.evaluate("()=>[...document.querySelectorAll('.nowc')].map(c=>c.dataset.id)") == [T, F])
        cd = c.new_cdp_session(pg); y = pg.evaluate("()=>document.querySelector('.nwcar .p2pg').getBoundingClientRect().y+120"); cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 40, "y": y}]})
        for k in range(1, 13): cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 40 + 280 * k / 12, "y": y}]}); pg.wait_for_timeout(16)
        cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); pg.wait_for_timeout(1000); a = pg.evaluate(SEE)
        pg.evaluate("()=>[...document.querySelectorAll('#top button')].find(b=>/Next/.test(b.textContent)).click()"); pg.wait_for_timeout(300); pg.evaluate("()=>[...document.querySelectorAll('#top button')].find(b=>/Watching/.test(b.textContent)).click()"); pg.wait_for_timeout(700); s = pg.evaluate(SEE); rec(nm + ": swiped back to TOC by hand: it stays on TOC", a == [T] and s == [T], (a, s))
        play(F); s = pg.evaluate(SEE); rec(nm + ": Steve Jobs again: Steve Jobs again", s == [F], s); pg.reload(); pg.wait_for_timeout(3000); s = pg.evaluate(SEE); rec(nm + ": the app opened fresh: TOC first", s == [T], s)
        play(T); s = pg.evaluate(SEE); rec(nm + ": TOC played and closed: TOC", s == [T], s); rec(nm + ": no page errors", not errs, errs); c.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
