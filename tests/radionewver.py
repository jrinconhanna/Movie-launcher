# layer: e2e
# 8 Dec (Javier 13:23): the "New version · tap to reload" pill shows on Radio too (above its play bar, under the video);
# a refresh while on Radio comes back to Radio, not the launcher.
import os, sys, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")).read()
NEW = re.sub(r"var BUILT = '[^']+'", "var BUILT = '2099-01-01 00:00'", SRC, count=1)
TOP = "(()=>{var b=document.getElementById('newver');if(!b)return null;var r=b.getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2),bar=document.getElementById('rfbar'),br=bar&&!bar.hidden?bar.getBoundingClientRect().top:innerHeight;return {top:e===b,above:r.bottom<=br,txt:b.textContent}})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed=K.SEED)
    pg.route("**/index.html?nv=*", lambda r: r.fulfill(status=200, content_type="text/html", body=NEW))
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1500)
    t = pg.evaluate(TOP)
    rec("N1 [staging] on Radio, a newer build shows the pill on top of Radio, above the play bar", t and t["top"] and t["above"] and "tap to reload" in t["txt"], t)
    pg.unroute("**/index.html?nv=*"); pg.evaluate("document.getElementById('newver').click()"); pg.wait_for_timeout(3500)
    rec("N2 [staging] tapping it reloads and comes back to Radio", pg.evaluate("(()=>{var o=document.getElementById('rdf');return !!o&&!o.hidden&&!!o.querySelector('.rhhero')})()"))
    pg.reload(); pg.wait_for_timeout(3500)
    rec("N3 [staging] a plain refresh on Radio stays on Radio", pg.evaluate("(()=>{var o=document.getElementById('rdf');return !!o&&!o.hidden})()"))
    pg.evaluate("document.querySelector('#rdf .rhtv').click()"); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(3500)
    rec("N4 [staging] after going back to the launcher, a refresh stays on the launcher", pg.evaluate("(()=>{var o=document.getElementById('rdf');return !o||o.hidden})()"))
    rec("N5 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.reload(); pg.wait_for_timeout(3500)
    rec("N6 [live] live since 8 Dec 21:55 (Javier’s go): a refresh on Radio stays on Radio", pg.evaluate("(()=>{var o=document.getElementById('rdf');return !!o&&!o.hidden})()"))
    rec("N7 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
