# layer: e2e
# Radio (staging 21 Dec, Javier: "nothing ever moves until I clear it"): an episode alone in Now that plays to its end stays in Now, marked
# played, and Backlog doesn't move. Live keeps the 10 Dec rule (1/1 rolls on) until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "NM21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, lab, stay in (("?staging", "staging", True), ("", "live", LIVE)):
        pg, errs = K.go(b, q, seed={"sl": {"lenny": {"now": ["lenny-0"], "back": ["lenny-1", "lenny-2"], "at": 5}}}, top="lenny")
        pg.evaluate("document.querySelector('#rdf .rhcover[data-show=lenny]').click()"); pg.wait_for_timeout(400)
        pg.locator("#rdf .rfrow[data-id='lenny-0'] .rfplay").click(); pg.wait_for_timeout(1500)
        pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.duration-4})()"); pg.wait_for_timeout(6500)
        L = K.ST["s"]["sl"]["lenny"]; pl = K.ST["s"]["played"].get("lenny-0", {}).get("on")
        rec(f"N1 [{lab}] the only episode in Now finishes: " + ("it stays, marked played, Backlog the same" if stay else "live rolls on (10 Dec rule)"), pl and ((L["now"], L["back"]) == ((["lenny-0"], ["lenny-1", "lenny-2"]) if stay else (["lenny-1"], ["lenny-2"]))), [L, pl])
        if stay: rec(f"N2 [{lab}] the page shows it as played, 1/1", pg.evaluate("document.getElementById('rfcount').textContent") == "1/1" and pg.evaluate("!!document.querySelector('#rfnowbox .rfpl')"))
        rec(f"N3 [{lab}] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
