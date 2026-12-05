# layer: e2e
# V4.2 piece 1 (staging 4 Dec): who's watching picker; each person's storage space; footer switch. Logic is in tests/unit/profiles.test.js.
import os; os.environ['FF_NO_PROFILE'] = '1'
import http.server, socketserver, threading, time, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
RAW = "(k=>Storage.prototype.__proto__ && Object.getOwnPropertyDescriptor ? null : null)"
def raw(pg):  # every key really stored, bypassing the profile layer
    return pg.evaluate("(()=>{var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);o[k]=1}return Object.keys(o).sort()})()")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    # Javier's existing data on this device (as on his phone today)
    # 5 Dec (V4.2 live): his data is written as the old app wrote it (plain keys, before any page code), not through the page after the picker shows
    ctx.add_init_script("if(!sessionStorage.getItem('seeded')){Storage.prototype.setItem.call(localStorage,'ownrate', JSON.stringify({'v:x':7}));Storage.prototype.setItem.call(localStorage,'jf_s', JSON.stringify({srv:'https://jf.test',token:'JAVI'}));sessionStorage.setItem('seeded','1')}")
    pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(1500)
    rec("W1 live (V4.2 live 5 Dec): first open shows Who's watching? too", pg.locator("#whopick").count() == 1)
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(2500)
    rec("W2 staging, first open: Who's watching? with Javier and Chrissi", pg.locator("#whopick").count() == 1 and pg.locator("#whopick button").all_inner_texts() == ["Javier", "Chrissi"], pg.locator("#whopick button").all_inner_texts())
    pg.locator("#whopick button", has_text="Chrissi").click(); pg.wait_for_timeout(2500)
    rec("W3 picking Chrissi: picker gone, the device remembers her", pg.locator("#whopick").count() == 0 and pg.evaluate("window.FFProfile") == "chrissi")
    rec("W4 on her profile, Javier's Jellyfin sign-in and ratings can't be read", pg.evaluate("localStorage.getItem('jf_s')") is None and pg.evaluate("localStorage.getItem('ownrate')") is None)
    pg.evaluate("localStorage.setItem('ownrate', JSON.stringify({'v:y':9}))")
    ks = raw(pg)
    rec("W5 what she saves goes into her own space (chrissi:...), Javier's stays as it was", "chrissi:ownrate" in ks and pg.evaluate("Storage.prototype.getItem.call(localStorage,'ff-profile')") == "chrissi", ks)
    pg.reload(); pg.wait_for_timeout(2500)
    rec("W6 after a reload: still Chrissi, no picker", pg.locator("#whopick").count() == 0 and pg.evaluate("window.FFProfile") == "chrissi")
    foot = pg.locator("#foot .who42")
    rec("W7 footer says Who's watching · Chrissi", foot.count() == 1 and foot.inner_text() == "Who’s watching · Chrissi", foot.all_inner_texts())
    foot.click(); pg.wait_for_timeout(2500)
    rec("W8 tapping it brings the picker back", pg.locator("#whopick").count() == 1)
    pg.locator("#whopick button", has_text="Javier").click(); pg.wait_for_timeout(2500)
    rec("W9 picking Javier: his own data is there, untouched (rating 7, his Jellyfin sign-in)", json.loads(pg.evaluate("localStorage.getItem('ownrate')") or "{}") == {"v:x": 7} and "JAVI" in (pg.evaluate("localStorage.getItem('jf_s')") or ""))
    pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(1500)
    rec("W10 live still reads Javier's data as before", json.loads(pg.evaluate("localStorage.getItem('ownrate')") or "{}") == {"v:x": 7})
    rec("W11 no page errors", not errs, errs)
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
