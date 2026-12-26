# layer: e2e
# LD26 (staging 26 Dec, Javier's go 22:17, Movies Bugs 7): when the library doesn't download, the page says so and tries again by itself; "isn't built yet" only when the file is missing. Live follows the flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var LD26 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TXT = "(document.querySelector('#grid .empty')||{}).textContent||''"; UP = "document.querySelectorAll('.nowc').length>0"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def page(q, mode):
        st = {"mode": mode, "n": 0}; pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        def f(r):
            if "127.0.0.1" not in r.request.url: return r.abort()
            if "/library.json" in r.request.url and r.request.method == "GET":
                st["n"] += 1
                if st["mode"] == "down": return r.abort()
                if st["mode"] == "404": return r.fulfill(status=404, body="")
                if st["mode"] == "half": return r.fulfill(status=200, content_type="application/json", body='{"items":[')
            r.continue_()
        pg.route("**/*", f); pg.add_init_script("localStorage.setItem('ff-profile','javier')"); pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(2000); return pg, st, errs
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"
        for mode in ("down", "half"):
            pg, st, errs = page(q, mode); t = pg.evaluate(TXT); rec(f"F1 [{nm}] {'no connection' if mode == 'down' else 'a cut-off download'}: " + ("says it couldn't load, tap to retry" if on else "unchanged until the go"), ("Couldn\u2019t load the library" in t and "Tap to retry" in t) if on else "built yet" in t, t)
            if on:
                bx = pg.evaluate("(()=>{var r=document.getElementById('ldfail').getBoundingClientRect();return [r.width,(r.left+r.right)/2]})()"); rec(f"F9 [{nm}] the message is wide and centred", bx[0] > 300 and abs(bx[1] - 195) < 3, bx)
                if os.environ.get("SHOT") and mode == "down": pg.screenshot(path=os.environ["SHOT"])
                pg.locator("#ldfail").click(); pg.wait_for_timeout(800); rec(f"F2 [{nm}] a tap that fails again shows the message again", "Tap to retry" in pg.evaluate(TXT) and st["n"] == 2, [pg.evaluate(TXT), st]); st["mode"] = "ok"
                pg.locator("#ldfail").click(); pg.wait_for_timeout(1500); rec(f"F3 [{nm}] a tap that works shows Watching", pg.evaluate(UP) and not pg.evaluate(TXT) and not errs, errs)
            pg.close()
        if on:
            pg, st, errs = page(q, "down"); st["mode"] = "ok"; pg.evaluate("window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(1500); rec(f"F4 [{nm}] the connection comes back: loads by itself", pg.evaluate(UP) and st["n"] == 2, st)
            pg.evaluate("window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(800); rec(f"F5 [{nm}] once loaded it doesn't download again", st["n"] == 2, st); pg.close()
            pg, st, errs = page(q, "down"); st["mode"] = "ok"; pg.wait_for_timeout(10500); rec(f"F6 [{nm}] a weak connection: tries again by itself after 10 s", pg.evaluate(UP) and st["n"] == 2, st); pg.close()
        pg, st, errs = page(q, "404"); rec(f"F7 [{nm}] a missing file still says it isn't built yet", "built yet" in pg.evaluate(TXT)); pg.close()
        pg, st, errs = page(q, "ok"); rec(f"F8 [{nm}] a normal load: Watching, one download, no errors", pg.evaluate(UP) and st["n"] == 1 and not errs, [st, errs]); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
