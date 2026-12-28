# layer: e2e
# PM25 pieces 2 and 3 (staging 25 Dec 12:26, Javier's go, My own playlist mockup v1.8): Watching plays my picks in my order and counts only those (0/3 instead of 2/20);
# the 🎁 is 10% of their minutes on Tech, 2% on what Watching calls Playlists (Javier 12:39; Steve Jobs too), and is paid when every pick is finished, next to the whole folder's own bonus; at 3/3 the card stays with ✓ and Pick more until I clear Now. Live follows the PM25 flag.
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
PA = "Steve Jobs/1996-1999 (Apple Comeback)"; A = json.load(open(ROOT + "/library.json", encoding="utf-8"))
V = [v for v in A["learn"] if v.get("trail") == PA.split("/") and not v.get("old")]; ids = [v["id"] for v in V]; N = len(V); T = [v["title"] for v in V]
MIN = [31, 21, 46, 71, 36, 16, 54, 89, 27, 51, 89, 105, 88, 73, 99, 80, 106, 7, 80, 89]; S = [7, 8, 12]  # Macworld SF, first iMac, iMac G3 = 204 min
fake = [{"Id": "g%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(MIN[i] * 60 * 1e7)} for i, v in enumerate(V)]
fake += [{"Id": "h%d" % i, "Path": "/home/javierrincon/files/Javi/" + v["key"].split("|", 1)[1], "RunTimeTicks": int(40 * 60 * 1e7)} for i, v in enumerate(A["learn"]) if v.get("trail") and v["trail"][0] != "Steve Jobs"]  # the rest: 40 min each
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
def jf(r):
    u = r.request.url; b = {"Items": fake} if "Recursive" in u else {"Id": "x", "MediaSources": [{"Id": "ms1", "MediaStreams": []}], "UserData": {"PlaybackPositionTicks": 0}} if "/Items/" in u else {}
    r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps(b))
DOC = ["i:" + x["key"] for x in A["items"] if x.get("group") == "Docs"][:1]; FID = "f:" + PA
CARD, ROW = ".nowc[data-id='%s']" % FID, ".p2list .p2r[data-id='%s']" % FID
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def start(q, done=(0, 1), now=S, w=375, h=812, lists=None, pl=None):
        ph = w < 700; c = b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph, device_scale_factor=2); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if f":{P}/" in r.request.url else r.abort()); pg.route("https://jf.test/**", jf)
        kv = {"ff-profile": "javier", "proto2": json.dumps({"lists": lists or {"Tech": [], "Playlists": [FID], "Docu-series": DOC, "Series": [], "Movies": [], "Other": []}}), "learndone": json.dumps([ids[i] for i in done]), "jf_s": json.dumps({"srv": "https://jf.test", "token": "t", "uid": "u", "name": "javierrincon"}), "jf_dev": '"ml-test"'}
        if now is not None: kv["pmlists"] = json.dumps({PA: {"now": [ids[i] for i in now], "back": [], "at": 100}})
        if pl: kv["pmlists"] = json.dumps(pl)
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;var k=%s;for(var i in k)localStorage.setItem(i,k[i])}window.__go=function(u){window.__went=u}" % json.dumps(kv)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); return c, pg, errs
    bal = lambda pg: pg.evaluate("window.__pt.bal()"); txt = lambda pg, s=CARD: pg.locator(s).first.inner_text()
    fire = lambda pg: pg.evaluate("window.__pt.fire()")
    gift = lambda pg, s=CARD: pg.evaluate("s=>{const g=document.querySelector(s+' .gf25');return g?+g.dataset.b:null}", s)
    def play(pg, end=True):
        pg.evaluate("s=>document.querySelector(s+' .go36').click()", CARD); pg.wait_for_timeout(700); ok = pg.locator("#plov video").count() == 1
        pg.evaluate("(e)=>{var v=document.querySelector('#plov video');if(!v)return;if(e)v.dispatchEvent(new Event('ended'));else document.querySelector('#plov .plx').click()}", end); pg.wait_for_timeout(700); return ok
    pop = lambda pg: pg.locator("#endpop").inner_text() if pg.locator("#endpop").count() else ""
    def manage(pg, s=CARD):
        pg.evaluate("()=>{const o=document.querySelector('#endpop');if(o)o.remove()}"); pg.locator(s).first.evaluate("w=>{var r=w.getBoundingClientRect();w.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true,clientX:r.left+60,clientY:r.top+30}))}"); pg.wait_for_timeout(200); pg.locator("#p2menu button", has_text="Manage playlist").click(); pg.wait_for_timeout(300)
    back = lambda pg: (pg.locator(".pmbk").click(), pg.wait_for_timeout(300))
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"; c, pg, errs = start(q); x = txt(pg)
        if not on: rec(nm + ": Watching unchanged until the go: first unwatched of the folder, 2/20", "2/%d" % N in x and T[2] in x and gift(pg) == 126, (x, gift(pg))); rec(nm + ": no page errors", not errs, errs); c.close(); continue
        rec(nm + ": the card shows my first pick, 0/3, 🎁 +4 (2% of 204 min)", "0/3" in x and T[7] in x and gift(pg) == 4, (x, gift(pg))); pg.screenshot(path="/tmp/pk1.png")
        ln = lambda: pg.evaluate("s=>{const p=document.querySelector(s+' .pgr .pg'),i=p.querySelector('i');return Math.round(100*i.getBoundingClientRect().width/p.getBoundingClientRect().width)}", CARD); l0 = ln()
        ok = play(pg); x = txt(pg); rec(nm + ": first pick finished: my next pick, 1/3, no bonus yet", ok and "1/3" in x and T[8] in x and bal(pg) == 0 and T[8] in pop(pg) and gift(pg) == 4, (ok, x, bal(pg), pop(pg)))
        play(pg); x = txt(pg); rec(nm + ": the line is empty at 0/3 and fills with my picks", l0 == 0 and ln() == 67, (l0, ln())); rec(nm + ": in my order: then the third, 2/3", "2/3" in x and T[12] in x, x)
        play(pg); x = txt(pg); pg.screenshot(path="/tmp/pk2.png"); rec(nm + ": all finished pays +4 ⚡", bal(pg) == 4, bal(pg)); rec(nm + ": 3/3 stays, Pick more, no gift; the popup doesn't call the folder finished", "3/3" in x and "Pick more" in x and T[12] in x and gift(pg) is None and "Last one" not in pop(pg) and "Next up" not in pop(pg) and pop(pg).count("☆") == 10, (x, pop(pg)))
        tick = pg.evaluate("s=>getComputedStyle(document.querySelector(s+' .pgr .cnt'),'::before').content", CARD); rec(nm + ": with a ✓ before 3/3", "✓" in tick, tick)
        pg.locator("#endpop .epft button").click(); pg.wait_for_timeout(500); x = txt(pg); rec(nm + ": Undo: 2/3 again and the bonus is off", "2/3" in x and bal(pg) == 0, (x, bal(pg)))
        play(pg); pg.evaluate("document.querySelector('#endpop').remove()"); pg.reload(); pg.wait_for_timeout(2500); rec(nm + ": finished again: +4 once, also after reopening", bal(pg) == 4 and "3/3" in txt(pg), (bal(pg), txt(pg)))
        pg.evaluate("s=>document.querySelector(s+' .go36').click()", CARD); pg.wait_for_timeout(400); rec(nm + ": Pick more opens Manage playlist, nothing plays", pg.locator("#pmf").count() == 1 and pg.locator("#plov").count() == 0)
        pg.locator(".pmclr").click(); pg.locator("#rfclr .y").click(); pg.wait_for_timeout(200); back(pg); x = txt(pg); rec(nm + ": Clear: the folder is back, 5/20, its own gift", "5/%d" % N in x and T[2] in x and gift(pg) == 25, (x, gift(pg)))
        manage(pg); pg.locator(".pmback .pmadd").nth(7).click(); pg.locator(".pmback .pmadd").nth(9).click(); pg.wait_for_timeout(200); back(pg); x = txt(pg); rec(nm + ": next small playlist with a used-up video: 1/2, the gift counts only the new one (+2)", "1/2" in x and T[10] in x and gift(pg) == 2, (x, gift(pg)))
        play(pg); rec(nm + ": it pays too: 6; Radio gets no 🔥 for Steve Jobs (Javier 12:45)", bal(pg) == 6 and fire(pg) == 0, (bal(pg), fire(pg))); rec(nm + ": no page errors", not errs, errs); c.close()
    c, pg, errs = start("?staging", done=[i for i in range(N) if i not in S]); play(pg); play(pg); play(pg); rec("the picks were also the folder's last ones: both bonuses, 4 + 25", bal(pg) == 29, bal(pg)); e = pop(pg)
    pg.locator("#endpop .epft button").click(); pg.wait_for_timeout(400); rec("Undo takes both off", bal(pg) == 0 and not errs, (bal(pg), errs)); c.close()
    c, pg, errs = start("?staging"); play(pg, False); rec("closing before the end counts nothing", "0/3" in txt(pg) and bal(pg) == 0, txt(pg)); manage(pg); pg.locator(".pmnow .pmdn").nth(0).click(); pg.wait_for_timeout(150); back(pg); x = txt(pg); rec("one taken out: 0/2, gift +2", "0/2" in x and T[8] in x and gift(pg) == 2, (x, gift(pg)))
    pg.evaluate("document.querySelector('#toast .undo').click()"); pg.wait_for_timeout(300); rec("Undo on Watching brings it back", "0/3" in txt(pg) and gift(pg) == 4 and not errs, (txt(pg), errs)); c.close()
    TV = "['TOC','Lean','Reforge','Steve Jobs','Playlists'].map(c=>window.__pt.tech({kind:'learn',v:{category:c}}))"
    for q, jobs in (("?staging", False), ("", not LIVE)): c, pg, errs = start(q); x = pg.evaluate(TV); rec((q or "live") + ": minutes that earn 🔥: Tech" + (" and Steve Jobs until the go" if jobs else " only, not Steve Jobs or Playlists"), x == [True, True, True, jobs, False], x); c.close()
    c, pg, errs = start("?staging", now=None); rec("nothing picked: as today, 2/20", "2/%d" % N in txt(pg) and T[2] in txt(pg) and gift(pg) == 25, txt(pg)); c.close()
    c, pg, errs = start("?staging"); xy = pg.evaluate("d=>{const v=[...document.querySelectorAll('.p2r')].find(x=>x.dataset.id===d).querySelector('.p2v'),r=v.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}", DOC[0]); pg.mouse.click(*xy); pg.wait_for_timeout(900); pg.evaluate("()=>{const x=document.querySelector('#plov .plx');if(x)x.click()}"); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(700)
    r = pg.evaluate("s=>{const w=[...document.querySelectorAll(s)].find(x=>x.getBoundingClientRect().width);return w?w.innerText:null}", ROW); g = pg.evaluate("s=>{const w=[...document.querySelectorAll(s)].find(x=>x.getBoundingClientRect().width),g=w&&w.querySelector('.gf25');return g?+g.dataset.b:null}", ROW); pg.screenshot(path="/tmp/pk3.png"); rec("the row below the top card shows my picks too: 0/3, +4", r and "0/3" in r and T[7] in r and g == 4, (r, g)); c.close()
    for pth, kind, gf, want in (("Lean/Lean Videos", "Tech", 24, (48, 48)), ("Playlists/Coaching", "Playlists", 2, (2, 0))):  # 27 Dec: SB26 is live, so Tech on time also pays 30% of the 120 min (36)
        F = "f:" + pth; CARD = ".nowc[data-id='%s']" % F; k = [v["id"] for v in A["learn"] if v.get("trail") == pth.split("/") and not v.get("old")][:3]; ls = {x: [] for x in ("Tech", "Playlists", "Docu-series", "Series", "Movies", "Other")}; ls[kind] = [F]
        c, pg, errs = start("?staging", done=(), lists=ls, pl={pth: {"now": k, "back": [], "at": 100}}); g = pg.evaluate("s=>+document.querySelector(s+' .gf25').dataset.b", CARD)
        for _ in range(3):
            pg.evaluate("s=>document.querySelector(s+' .go36').click()", CARD); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(600)
        rec("%s, 3 × 40 min: +%d ⚡, +%d 🔥 on Radio" % ((pth,) + want), g == gf and (bal(pg), fire(pg)) == want and not errs, (g, bal(pg), fire(pg), errs)); c.close()
    CARD = ".nowc[data-id='%s']" % FID
    c, pg, errs = start("?staging", w=1200, h=800); x = pg.locator(CARD).count() and txt(pg) or pg.evaluate("s=>document.querySelector(s)?.innerText", ROW); rec("Mac: the same picks, 0/3", "0/3" in x and T[7] in x and not errs, (x, errs)); pg.screenshot(path="/tmp/pk4.png"); c.close(); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
