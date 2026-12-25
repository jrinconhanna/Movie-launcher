# layer: e2e
# PM25 (staging 25 Dec 09:26, Javier; My own playlist mockup v1.3, piece 1): hold a playlist on Watching -> Manage playlist -> its own page: Now, Backlog, All. Watching still plays the folder in order. Live follows the PM25 flag.
import http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var PM25 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
A = json.load(open(ROOT + "/library.json", encoding="utf-8")); PA = "Lean/Lean Videos"; V = [v for v in A["learn"] if v.get("trail") == PA.split("/") and not v.get("old")]; N = len(V)
LS = {"Tech": ["f:" + PA], "Playlists": ["f:Playlists/Coaching"], "Docu-series": ["i:" + x["key"] for x in A["items"] if x.get("group") == "Docs"][:1], "Series": [], "Movies": [], "Other": []}
MENU = "[...document.querySelectorAll('#p2menu button')].map(b=>b.textContent)"
ST = "()=>({h:document.querySelector('#pmf h1')?.textContent,sub:document.querySelector('#pmf .pmcard p')?.textContent,tabs:[...document.querySelectorAll('#pmf nav button')].map(b=>b.textContent.trim()),on:document.querySelector('#pmf nav [aria-pressed=true]')?.className,now:[...document.querySelectorAll('.pmnow .pmrow b')].map(b=>b.textContent),back:[...document.querySelectorAll('.pmback .pmrow b')].map(b=>b.textContent),feed:document.querySelectorAll('.pmfeed .pmrow').length,cnt:document.querySelector('.pmh span')?.textContent})"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, w=375, h=812, done=(), pl=None):
        ph = w < 700; c = b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort())
        kv = {"ff-profile": "javier", "proto2": json.dumps({"lists": LS}), "learndone": json.dumps(list(done))}; kv.update({"pmlists": json.dumps(pl)} if pl else {})
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(u){window.__went=u}" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500); return c, pg, errs
    def hold(c, pg, sel): pg.locator(sel).first.evaluate("w=>{var r=w.getBoundingClientRect();w.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+60,clientY:r.top+30}))}"); pg.wait_for_timeout(250); return pg.evaluate(MENU)  # the same popup a hold opens
    def drag(c, pg, a, to, dy=6):
        r = pg.locator(a).bounding_box(); t = pg.locator(to).bounding_box(); cd = c.new_cdp_session(pg); x, y = r["x"] + 15, r["y"] + 20; ty = t["y"] + dy; f = lambda k, Y: cd.send("Input.dispatchTouchEvent", {"type": k, "touchPoints": [] if k == "touchEnd" else [{"x": x, "y": Y}]})
        f("touchStart", y); [f("touchMove", y + (ty - y) * i / 6) for i in range(1, 7)]; f("touchEnd", 0); pg.wait_for_timeout(500)
    c, pg, errs = start("?staging"); hero0 = pg.inner_text(".nowc"); m = hold(c, pg, ".nowc")
    rec("hero: Manage playlist sits just above Open folder", m[-2:] == ["☰ Manage playlist", "↗ Open folder"], m); pg.mouse.click(5, 5); pg.wait_for_timeout(200)
    docs = pg.evaluate("[...document.querySelectorAll('.p2r')].findIndex(x=>/^DOCS/m.test(x.innerText))"); m = hold(c, pg, f".p2r >> nth={docs}"); rec("a film has no Manage playlist", m and not any("Manage" in t for t in m), (docs, m)); pg.mouse.click(5, 5); pg.wait_for_timeout(200)
    hold(c, pg, ".nowc"); pg.locator("#p2menu button", has_text="Manage playlist").tap(); pg.wait_for_timeout(500); x = pg.evaluate(ST)
    rec(f"opens the playlist's page on All: its {N} videos only", x["h"] == "Lean" and x["sub"] == "Tech · Lean Videos" and x["tabs"] == ["Now 0", f"All {N}"] and x["feed"] == N and x["on"] == "pma", x); pg.screenshot(path="/tmp/pm1.png")
    g = pg.evaluate("()=>{var r=document.querySelector('#top').getBoundingClientRect(),e=document.elementFromPoint(60,r.top+20),s=document.querySelector('#pmf .pmsc');s.scrollTop=1e5;var l=[...document.querySelectorAll('.pmfeed .pmrow')].pop().getBoundingClientRect(),n=document.querySelector('#nowbot').getBoundingClientRect(),o=[!!e.closest('#top'),l.bottom<=n.top,document.documentElement.scrollWidth];s.scrollTop=0;return o}"); rec("the bottom menu stays usable, the last video isn't hidden behind it", g == [True, True, 375], g)
    pg.fill(".pmse input", "kata"); pg.wait_for_timeout(200); x = pg.evaluate(ST); rec("search keeps only the matches", x["feed"] == sum("kata" in v["title"].lower() for v in V) > 0, x); pg.fill(".pmse input", ""); pg.wait_for_timeout(200)
    for i in (0, 1, 2): pg.locator("button.pmadd").nth(0).tap(); pg.wait_for_timeout(120)
    em = pg.evaluate("[...document.querySelectorAll('.pmfeed .pmrow')].slice(0,4).map(r=>[/in Backlog/.test(r.innerText),!!r.querySelector('button.pmadd')])"); rec("→ adds to Backlog and the arrow goes", em == [[True, False]] * 3 + [[False, True]], em)
    pg.locator(".pmn").tap(); pg.wait_for_timeout(200); T = [v["title"] for v in V[:3]]; x = pg.evaluate(ST); rec("Now is empty, Backlog has the 3 in order", x["now"] == [] and x["back"] == T, x)
    drag(c, pg, ".pmback .pmrow >> nth=1 >> .pmgr", ".pmnow .pmdash", 20); drag(c, pg, ".pmback .pmrow >> nth=0 >> .pmgr", ".pmnow .pmrow >> nth=0", 8); x = pg.evaluate(ST); cl = pg.evaluate("[...document.querySelectorAll('.pmnow b')].slice(1).map(x=>getComputedStyle(x).color)"); rec("only the next video is gold", cl == ["rgb(242, 178, 51)", "rgb(242, 242, 240)"], cl); rec("dragging the lines moves them to Now, in the order I drop them", x["now"] == [T[0], T[1]] and x["back"] == [T[2]] and x["cnt"] == "0/2", x); pg.screenshot(path="/tmp/pm2.png")
    pg.locator(".pmback .pmtt").tap(); pg.wait_for_timeout(250); o = pg.evaluate("[!!document.querySelector('.pmds'),!!document.querySelector('.pmrm')]"); pg.locator(".pmrm").tap(); pg.wait_for_timeout(250); x = pg.evaluate(ST); rec("tapping a title shows the description and ✕, which removes it", o == [True, True] and x["back"] == [], (o, x))
    pg.locator("#toast .undo").tap(); pg.wait_for_timeout(200); rec("Undo brings it back", pg.evaluate(ST)["back"] == [T[2]])
    pg.locator(".pmbk").tap(); pg.wait_for_timeout(300); rec("back on Watching, which hasn't changed", pg.locator("#pmf").count() == 0 and pg.inner_text(".nowc") == hero0 and pg.evaluate("getComputedStyle(document.body).position") == "static")
    pg.reload(); pg.wait_for_timeout(2500); hold(c, pg, ".nowc"); pg.locator("#p2menu button", has_text="Manage playlist").tap(); pg.wait_for_timeout(400); x = pg.evaluate(ST); rec("after reopening the app my picks are there, on Now", x["on"] == "pmn" and x["now"] == T[:2] and x["back"] == [T[2]], x)
    pg.locator(".pmclr").tap(); pg.wait_for_timeout(200); q = pg.inner_text("#rfclr"); pg.locator("#rfclr .no").tap(); k = pg.evaluate(ST)["now"]; pg.locator(".pmclr").tap(); pg.locator("#rfclr .y").tap(); pg.wait_for_timeout(200); x = pg.evaluate(ST); rec("Clear asks first, then empties Now only", "2 of 2 videos aren" in q and k == T[:2] and x["now"] == [] and x["back"] == [T[2]], (q, x))
    pg.locator("#top button", has_text="Next").tap(); pg.wait_for_timeout(400); rec("a tap on the bottom menu leaves the page", pg.locator("#pmf").count() == 0); rec("no page errors", not errs, errs); c.close()
    ids = [v["id"] for v in V]; c, pg, errs = start("?staging", done=[ids[0]], pl={PA: {"now": ids[:2], "back": [], "at": 100}}); hold(c, pg, ".nowc"); pg.locator("#p2menu button", has_text="Manage playlist").tap(); pg.wait_for_timeout(400); x = pg.evaluate(ST); f = pg.evaluate("document.querySelector('.pmnow .pmrow').className+document.querySelector('.pmnow em').textContent"); rec("a finished video stays in Now with a ✓", x["cnt"] == "1/2" and "fin" in f and "✓ Watched" in f, (x, f)); c.close()
    # two devices, one Trakt list: the newest change per playlist wins; the app that is live today carries the picks along too
    box = {"desc": None}
    def trakt(r):
        q = r.request; u = q.url.split("api.trakt.tv")[1].split("?")[0]; H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*"}
        if q.method == "OPTIONS": return r.fulfill(status=204, headers=H)
        if u == "/users/me/lists" and q.method == "GET": return r.fulfill(status=200, headers=H, content_type="application/json", body=json.dumps([{"name": box["name"], "description": box["desc"], "ids": {"trakt": 77}}] if box["desc"] else []))
        if u.startswith("/users/me/lists") and q.method in ("POST", "PUT") and "/items" not in u: j = json.loads(q.post_data); box["desc"] = j["description"]; box["name"] = j["name"]; return r.fulfill(status=200, headers=H, content_type="application/json", body=json.dumps({"ids": {"trakt": 77}}))
        r.fulfill(status=200, headers=H, content_type="application/json", body="[]" if q.method == "GET" else "{}")
    def dev(q, pl=None):
        c = b.new_context(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else trakt(r) if "api.trakt.tv" in r.request.url else r.abort())
        kv = {"ff-profile": "javier", "proto2": json.dumps({"lists": LS}), "trakt-token": json.dumps({"access_token": "T", "refresh_token": "R", "created_at": int(time.time()), "expires_in": 7776000})}; kv.update({"pmlists": json.dumps(pl)} if pl else {})
        pg.add_init_script("var k=%s;for(var i in k)localStorage.setItem(i,k[i])" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(5000); return c, pg, errs
    L = lambda pg: json.loads(pg.evaluate("localStorage.pmlists||'{}'")).get(PA, {}); inbox = lambda: json.loads(box["desc"].split("\n", 1)[1]).get("PL", {}).get(PA, {})
    c, pg, e1 = dev("?staging", {PA: {"now": ids[:2], "back": [], "at": 100}}); s1 = inbox(); c.close()
    c, pg, e2 = dev("?staging"); s2 = L(pg); c.close(); c, pg, e3 = dev(""); s3 = (L(pg), inbox()); c.close()
    c, pg, e4 = dev("?staging", {PA: {"now": ids[2:3], "back": [], "at": 200}}); s4 = (L(pg), inbox()); c.close(); c, pg, e5 = dev("?staging", {PA: {"now": ids[:1], "back": [], "at": 150}}); s5 = L(pg); c.close()
    rec("my picks are saved with my lists and reach the other device", s1.get("now") == ids[:2] and s2.get("now") == ids[:2], (s1, s2)); rec("today's live app doesn't lose them", s3[0].get("now") == ids[:2] == s3[1].get("now"), s3)
    rec("the newest change wins on both", s4[0].get("now") == ids[2:3] == s4[1].get("now") and s5.get("now") == ids[2:3] and not any((e1, e2, e3, e4, e5)), (s4, s5, e1, e2, e3, e4, e5))
    c, pg, errs = start("", pl={PA: {"now": ids[:2], "back": [], "at": 100}}); m = hold(c, pg, ".nowc"); rec("[live] " + ("has it too" if LIVE else "the popup is unchanged until the go"), any("Manage" in t for t in m) == LIVE and m[-1] == "↗ Open folder" and not errs, (m, errs)); c.close()
    c, pg, errs = start("?staging", 1200, 800); pg.evaluate("(()=>{var w=document.querySelector('.nowc'),r=w.getBoundingClientRect();w.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+60,clientY:r.top+30}))})()"); pg.wait_for_timeout(200); pg.locator("#p2menu button", has_text="Manage playlist").click(); pg.wait_for_timeout(400); x = pg.evaluate(ST); pg.screenshot(path="/tmp/pm3.png"); pg.keyboard.press("Escape"); pg.wait_for_timeout(200); rec("Mac: right-click, same page, Esc closes", x["feed"] == N and pg.locator("#pmf").count() == 0 and not errs, (x, errs)); c.close(); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
