# Fast area test (1 Dec, V3.2): Jellyfin sign-in kept by the launcher only (footer form), on ?staging&play
# layer: e2e
import http.server, socketserver, threading, json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
state = {"auth": [], "expired": False}
def jf(r):
    u = r.request.url
    if r.request.method == "OPTIONS": r.fulfill(status=204, headers=H); return
    if "AuthenticateByName" in u:
        b = json.loads(r.request.post_data or "{}"); state["auth"].append(b)
        if b.get("Pw") == "right": r.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({"AccessToken": "newtok", "User": {"Id": "u1", "Name": b.get("Username")}}))
        else: r.fulfill(status=401, headers=H, body="")
    elif "Recursive" in u: r.fulfill(status=401 if state["expired"] else 200, content_type="application/json", headers=H, body='{"Items":[]}')
    else: r.fulfill(status=200, content_type="application/json", headers=H, body="{}")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4000)
    fm = pg.locator("#foot form.jfin")
    rec("S1 signed out: the sign-in form shows in the footer (no test page needed)", fm.count() == 1 and "player-test" not in (pg.text_content("#foot") or ""), (pg.text_content("#foot") or "")[:200])
    fm.locator("input[name=srv]").fill("https://jf.test"); fm.locator("input[name=u]").fill("javi"); fm.locator("input[name=p]").fill("wrong"); fm.locator("button").click(); pg.wait_for_timeout(800)
    rec("S2 wrong password: says so, nothing saved", "wrong username or password" in (pg.text_content("#foot") or "") and not pg.evaluate("localStorage.getItem('jf_s')"))
    fm = pg.locator("#foot form.jfin"); fm.locator("input[name=p]").fill("right"); fm.locator("button").click(); pg.wait_for_timeout(1500)
    saved = pg.evaluate("localStorage.getItem('jf_s')") or ""
    rec("S3 right password: the sign-in key is saved and linking starts", '"token":"newtok"' in saved and "Jellyfin ✓" in (pg.text_content("#foot") or ""), (saved, (pg.text_content("#foot") or "")[:120]))
    allls = pg.evaluate("JSON.stringify(Object.assign({}, localStorage))")
    rec("S4 the password is never stored", "right" not in allls.replace('"right"', '') and '"Pw"' not in allls and ":\"right\"" not in allls, allls[:200])
    rec("S5 signed in: footer offers Sign out, no form", pg.locator("#foot form.jfin").count() == 0 and "Sign out of Jellyfin" in (pg.text_content("#foot") or ""))
    state["expired"] = True; pg.reload(); pg.wait_for_timeout(4000)
    rec("S6 expired sign-in: the form comes back", pg.locator("#foot form.jfin").count() == 1 and "Jellyfin · Sign in" in (pg.text_content("#foot") or ""), (pg.text_content("#foot") or "")[:160])
    state["expired"] = False
    pg.reload(); pg.wait_for_timeout(4000); pg.evaluate("document.querySelectorAll('#foot details').forEach(d=>d.open=true)"); so = pg.locator("#foot a, #foot button", has_text="Sign out of Jellyfin"); so.count() and so.first.click(); pg.wait_for_timeout(500)
    rec("S7 Sign out removes the key and shows the form", not pg.evaluate("localStorage.getItem('jf_s')") and pg.locator("#foot form.jfin").count() == 1)
    rec("S8 no page errors", not errs, errs); pg.close()
    LIVE = "var SO26 = true" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for q, on in (("?staging", True), ("", LIVE)):  # 26 Dec (SO26): on the phone the link sits on the Settings line, next to Jellyfin ✓
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
        pg.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;localStorage.setItem('jf_s', JSON.stringify({srv:'https://jf.test',token:'t',uid:'u1',name:'javi'}))}")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4000); pg.evaluate("document.querySelector('#foot > details.set18').open=true"); pg.wait_for_timeout(1700)
        if os.environ.get("SHOT") and on: pg.evaluate("window.scrollTo(0,1e6)"); pg.wait_for_timeout(400); pg.screenshot(path=os.environ["SHOT"])
        ft = pg.text_content("#foot") or ""; nm = q or "live"
        rec(f"S14 [{nm}] Settings line: " + ("Jellyfin ✓ · Sign out of Jellyfin · Credits, inside the screen" if on else "unchanged until the go"), (("Jellyfin ✓ · Sign out of Jellyfin · " in ft) == on) and pg.evaluate("document.documentElement.scrollWidth") <= 390, ft[:220])
        rec(f"S15 [{nm}] no page errors", not errs, errs); pg.close()
    pg = b.new_page(viewport={"width": 1280, "height": 900}); pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(3500)
    rec("S9 live, signed out: the sign-in form shows there too", pg.locator("form.jfin").count() == 1); pg.close()
    # loading screen while titles link to Jellyfin
    held = []
    def slow(r):
        if "Recursive" in r.request.url: held.append(r)
        else: jf(r)
    for case in ("ready", "hang"):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", slow); held.clear()
        pg.add_init_script("localStorage.setItem('jf_s', JSON.stringify({srv:'https://jf.test',token:'t',uid:'u1',name:'javi'}));")
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(2500)
        if case == "ready":
            rec("S10 while getting ready: blurred screen with a loading circle in front", pg.evaluate("!!document.querySelector('#jfwait .jfsp') && getComputedStyle(document.getElementById('jfwait')).backdropFilter.indexOf('blur')>=0"))
            for r in held: r.fulfill(status=200, content_type="application/json", headers=H, body='{"Items":[]}')
            pg.wait_for_timeout(800)
            rec("S11 ready: the blur goes away", not pg.evaluate("!!document.getElementById('jfwait')"))
        else:
            pg.wait_for_timeout(8500)
            rec("S12 Jellyfin doesn't answer: the blur lifts after about 10 s", not pg.evaluate("!!document.getElementById('jfwait')"))
        rec(f"S13 [{case}] no page errors", not errs, errs); pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844}); pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(2500)
    rec("S14 not signed in: no blur (the sign-in form shows instead)", not pg.evaluate("!!document.getElementById('jfwait')")); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
