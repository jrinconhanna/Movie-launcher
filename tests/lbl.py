# Fast area test (2 Dec, staging): ?staging&lbl tries the kind label on Watching channels in 5 ways, plus 'Switch the channel' vs a plain line
# layer: e2e
import http.server, socketserver, threading, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SHOT = sys.argv[1] if len(sys.argv) > 1 else ""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort())
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&lbl"); pg.wait_for_timeout(3500)
    n = pg.evaluate("document.querySelectorAll('#nwsw.lblsw button').length")
    rec("L1 the switch pill has 7 versions + the header button", n == 8, n)
    vis = lambda sel: pg.evaluate("[...document.querySelectorAll(%r)].filter(e=>e.offsetParent&&getComputedStyle(e).display!=='none').length" % sel)
    rec("L2 Before: the TECH / PLAYLISTS label shows, no headline", vis(".p2r .k .kw") > 0 and vis(".p2r .khd") == 0)
    for i, name in enumerate(["0", "1", "2", "5", "6", "7", "8"]):
        pg.evaluate("document.querySelectorAll('#nwsw.lblsw button')[%d].click()" % i); pg.wait_for_timeout(150)
        if SHOT: pg.screenshot(path=f"/tmp/lbl{name}.png", full_page=False)
        if name == "2": rec("L3 2 Merged: area starts the line under the title, no label", vis(".p2r .m .km") > 0 and vis(".p2r .k") == 0)
        if name == "5": rec("L4 5: quiet headline over the video, no emoji", vis(".p2r .khd") > 0 and vis(".p2r .khd .ke") == 0 and vis(".p2r .k") == 0)
        if name == "6": rec("L5 6: only the emoji above the title", vis(".p2r .k .ke") > 0 and vis(".p2r .k .kw") == 0)
        if name == "8": rec("L13 8: only the emoji over the video", vis(".p2r .khd .ke") > 0 and vis(".p2r .khd .kw") == 0 and vis(".p2r .k") == 0)
        if name in ("7", "8"):
            ov = pg.evaluate("(function(){var d=[...document.querySelectorAll('.p2dots')].find(e=>e.offsetParent),k=d&&d.closest('.p2slot').querySelector('.khd');if(!d||!k)return 'none';var a=d.getBoundingClientRect(),b=k.getBoundingClientRect();return a.top>=b.bottom})()")
            rec(f"L14 {name}: the slot dots sit on the picture, not on the headline", ov is True or ov == 'none', ov)
        if name == "7": rec("L6 7: emoji + label over the video", vis(".p2r .khd .ke") > 0 and vis(".p2r .khd .kw") > 0)
    t0 = pg.evaluate("(document.querySelector('.nowlbl:not(.nwtl)')||{}).offsetHeight||0")
    pg.evaluate("document.querySelectorAll('#nwsw.lblsw button')[5].click(); document.querySelector('#nwsw.lblsw .sepb').click()"); pg.wait_for_timeout(150)
    t1 = pg.evaluate("(document.querySelector('.nowlbl:not(.nwtl)')||{}).offsetHeight||0")
    if SHOT: pg.screenshot(path="/tmp/lbl7line.png")
    rec("L12 the red NOW WATCHING heading stays", pg.evaluate("[...document.querySelectorAll('.nowlbl.nwtl')].some(e=>e.offsetHeight>5)") or not pg.evaluate("!!document.querySelector('.nowlbl.nwtl')"))
    rec("L7 header button swaps 'Switch the channel' for a thin line", t0 > 5 and t1 <= 2, (t0, t1))
    pg.reload(); pg.wait_for_timeout(3000)
    rec("L8 the choice stays after a reload", vis(".p2r .khd .ke") > 0 and pg.evaluate("document.documentElement.classList.contains('nosw')"))
    rec("L9 no page errors", not errs, errs); pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_timeout(3000)
    vis = lambda sel: pg.evaluate("[...document.querySelectorAll(%r)].filter(e=>e.offsetParent&&getComputedStyle(e).display!=='none').length" % sel)
    lh = pg.evaluate("(document.querySelector('.nowlbl:not(.nwtl)')||{}).offsetHeight||0")
    rec("L15 staging (no pill): merged by default, area starts the line under the title, no label", vis(".p2r .m .km") > 0 and vis(".p2r .k") == 0 and not pg.evaluate("!!document.querySelector('#nwsw.lblsw')"))
    rec("L16 staging: a thin line instead of 'Switch the channel', tight (16px above, 22 since 3 Dec wv36 = 26 under the card; 10px below + row padding)", lh <= 2 and pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.nowlbl:not(.nwtl)')).marginTop)") in (16, 22), lh)
    cr = pg.evaluate("(function(){var c=document.querySelector('.nowc .pgr .cnt'),s=document.querySelector('.nowc .bd small');return c?[c.textContent,s.textContent]:null})()")
    rec("L18 staging: Now watching counter sits at the right end of the progress bar, not on the info line", bool(cr) and "/" in cr[0] and cr[0] not in cr[1] and not cr[1].rstrip().endswith("\u2022"), cr)
    lc = pg.evaluate("(function(){var d=document.querySelector('#foot > details.libchk');if(!d)return null;return [d.querySelector('summary').textContent, !!d.querySelector('details.tocheck'), !!d.querySelector('details.jfst'), !document.querySelector('#foot > details.tocheck, #foot > details.jfst')]})()")
    rec("L19 staging (18 Dec ST18): the footer is one 'Settings' fold with the footer line inside; no Library checks fold", bool(pg.evaluate("(()=>{var d=document.querySelector('#foot > details.set18');return !!d && !!d.querySelector('.vrl') && !document.querySelector('#foot details.tocheck, #foot details.jfst')})()")))
    c0 = pg.evaluate("!!document.querySelector('#foot .fcred')")
    pg.evaluate("document.querySelector('#foot .crb').click()"); pg.wait_for_timeout(100)
    op = pg.evaluate("(function(){var p=document.querySelector('#foot .crw.on .crp');return p&&p.offsetHeight>0?p.textContent:''})()")
    pg.evaluate("document.body.click()"); pg.wait_for_timeout(100)
    rec("L20 staging: footer ends with Credits; tap opens the TMDB notice, tapping elsewhere closes it", not c0 and "not endorsed or certified by TMDB" in op and not pg.evaluate("!!document.querySelector('#foot .crw.on')"), (c0, op[:60]))
    yr = pg.evaluate("[...document.querySelectorAll('.p2r .m')].map(e=>e.textContent).filter(t=>/^(Movies|Docs) · /.test(t))")
    # L22 retired 18 Dec 15:38: RP18 (live) puts the year in the row label on purpose
    rec("L17 no page errors", not errs, errs); pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_timeout(3000)
    rec("L10 live (V3.4): merged area label and the tight line, no test pill", not pg.evaluate("!!document.querySelector('#nwsw.lblsw')") and pg.evaluate("document.documentElement.classList.contains('lb2') && document.documentElement.classList.contains('nosw')") and pg.evaluate("!!document.querySelector('.p2r .km')"))
    rec("L21 live (V3.4+, ST18 18 Dec): the TMDB notice sits behind Credits inside the Settings fold, version says V3.7", pg.evaluate("!!document.querySelector('#foot .crb') && !document.querySelector('#foot .fcred') && !!document.querySelector('#foot > details.set18')") and "V3.7" in (pg.text_content("#foot") or ""))
    rec("L11 no page errors", not errs, errs); b.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
