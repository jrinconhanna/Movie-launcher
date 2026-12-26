# layer: e2e
# TK26 (staging 28 Nov, live 26 Dec on Javier's go 21:54): a refresh keeps the tab; a fresh open starts on Watching.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ON = "(()=>{var b=document.querySelector('#top button.on,#top button[aria-selected=true],#top button[aria-current]');return b?b.textContent.trim():null})()"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ("?staging", ""):
        for tab in ("Next", "Discover", "Watching"):
            pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort()); pg.add_init_script("localStorage.setItem('ff-profile','javier')")
            pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(2500); first = pg.evaluate(ON)
            pg.locator("#top button", has_text=tab).first.click(); pg.wait_for_timeout(400); pg.reload(); pg.wait_for_timeout(2500); now = pg.evaluate(ON)
            rec(f"T1 [{q or 'live'}] {tab}: a refresh comes back to it; a fresh open starts on Watching", now and tab in now and first and "Watching" in first and not errs, [first, now, errs]); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
