# layer: e2e
# 18 Dec 09:19 (Javier, mockup v7.7 "v5 · Next-screen pictures"): ?stagingv5 = v3 with hero picture 240x136 (Next's x2) and row pictures 120x68 (Next's backlog)
import os, sys, time
from playwright.sync_api import sync_playwright
R = []; T0 = time.time(); P = os.environ.get("PORT", "8765")
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
M = """(()=>{var r=e=>{if(!e)return null;var b=e.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)]};return {im:r(document.querySelector('.nowc .im')),sm:r(document.querySelector('.nowc .bd>small')),go:r(document.querySelector('.nowc .go36')),rows:[...document.querySelectorAll('.p2list .p2r:not(.p2empty) .p2v')].map(r),al:[...document.querySelectorAll('.p2list .p2r:not(.p2empty)')].map(x=>{var m=x.querySelector('.m');return m?[Math.round(x.querySelector('.p2v').getBoundingClientRect().top),Math.round(m.getBoundingClientRect().top)]:null}).filter(Boolean)}})()"""
def get(b, q):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.add_init_script("localStorage.setItem('ff-profile','javier')")
    pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(3000); m = pg.evaluate(M); pg.close(); return m, errs
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    v5, e5 = get(b, "?stagingv5"); v3, e3 = get(b, "?stagingv3")
    rec("F1 [stagingv5] hero picture 240x136, left on the label's edge", v5["im"][2] == 240 and v5["im"][3] in (135, 136) and v5["im"][0] == v5["sm"][0], v5)
    rec("F2 [stagingv5] label 14px under the picture, Play full width (as v3)", v5["sm"][1] - (v5["im"][1] + v5["im"][3]) == v3["sm"][1] - (v3["im"][1] + v3["im"][3]) and v5["go"][2] == v3["go"][2], [v5, v3])
    rec("F3 [stagingv5] row pictures 120x68", bool(v5["rows"]) and all(r[2] == 120 and r[3] == 68 for r in v5["rows"]), v5["rows"])
    rec("F4 [stagingv3] unchanged: full-width hero, 129x97 rows", v3["im"][2] == v3["go"][2] and all(r[2] == 129 for r in v3["rows"]), v3)
    rec("F6 [stagingv5] row picture top on the label's top (label box + 3px for the letters)", bool(v5["al"]) and all(a[0] - a[1] == 3 for a in v5["al"]), v5["al"])
    rec("F5 no page errors", not (e5 or e3), e5 + e3)
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
