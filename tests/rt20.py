# layer: e2e
# 18 Dec 09:13 (Javier, mockup v7.6) + 09:19: ?stagingv4 = v3 reordered: label, title, progress, Play, then the picture
import os, sys, time
from playwright.sync_api import sync_playwright
R = []; T0 = time.time(); P = os.environ.get("PORT", "8765")
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
M = """(()=>{var c=document.querySelector('.nowc');if(!c)return null;var f=s=>{var e=c.querySelector(s);if(!e)return null;var r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]};return {sm:f('.bd>small'),b:f('.bd>b'),im:f('.im'),pgr:f('.bd>.pgr'),go:f('.bd>.go36')}})()"""
def get(b, q, w=390):
    pg = b.new_page(viewport={"width": w, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script("localStorage.setItem('ff-profile','javier')")
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); m = pg.evaluate(M); pg.close(); return m, errs
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    v4, e4 = get(b, "?stagingv4"); v3, e3 = get(b, "?stagingv3"); lv, el = get(b, "")
    rec("V1 [stagingv4] label, title, progress, Play, then picture", v4["sm"][3] <= v4["b"][1] < v4["b"][3] < v4["pgr"][1] < v4["go"][1] < v4["go"][3] < v4["im"][1], v4)
    rec("V2 [stagingv4] Play to picture 14px", v4["im"][1] - v4["go"][3] == 14, v4["im"][1] - v4["go"][3])
    rec("V3 [stagingv4] picture full width, same edges as label and Play", v4["im"][0] == v4["sm"][0] == v4["go"][0] and v4["im"][2] == v4["go"][2], v4)
    rec("V4 [stagingv4] title to progress and progress to Play spaced as in v3", v4["pgr"][1] - v4["b"][3] == v3["pgr"][1] - v3["b"][3] and v4["go"][1] - v4["pgr"][3] == v3["go"][1] - v3["pgr"][3], [v4, v3])
    rec("V5 [stagingv3] unchanged: picture still on top", v3["im"][1] < v3["sm"][1], v3)
    rec("V6 [live] unchanged: label under the picture", lv["im"][3] < lv["sm"][1], lv)
    rec("V7 no page errors", not (e4 or e3 or el), e4 + e3 + el)
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
