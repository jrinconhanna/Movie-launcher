# layer: e2e
# 18 Dec (Javier): Radio's bottom bar gets back / forward 10 s (like Watching mockup v8.8) and, when paused or not loaded,
# shows position / length instead of "resume at". Staging only (RS19).
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
PLAYF = "i=>document.querySelectorAll('#rfnowbox .rfrow .rfplay')[i].click()"
def founders(pg): pg.evaluate("document.querySelector('#rdf .rhcover').click()"); pg.wait_for_timeout(400)
AT = "document.getElementById('radioAudio').currentTime"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", fresh=True); founders(pg)
    pg.evaluate(PLAYF, 0); pg.wait_for_timeout(2500)
    vis = pg.evaluate("[...document.querySelectorAll('#rfbar .rfs10')].map(x=>!x.hidden&&x.getBoundingClientRect().width>0)")
    rec("K1 staging: back and forward 10 s show in the bar", vis == [True, True], vis)
    pg.evaluate("document.getElementById('radioAudio').currentTime=30"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelectorAll('#rfbar .rfs10')[1].click()"); pg.wait_for_timeout(400); t1 = pg.evaluate(AT)
    rec("K2 forward 10 s: 30 → 40", 39.5 <= t1 <= 41.5, t1)
    pg.evaluate("document.querySelectorAll('#rfbar .rfs10')[0].click()"); pg.wait_for_timeout(400); t2 = pg.evaluate(AT)
    rec("K3 back 10 s: 40 → 30", 29.5 <= t2 <= 31.5, t2)
    pg.evaluate("document.querySelector('#rfbar .rfpp').click()"); pg.wait_for_timeout(800)
    lab = pg.evaluate("document.querySelector('#rfbar .rfbs').textContent")
    rec("K4 paused: the bar shows numbers (position / length), not 'resume at'", " / " in lab and "resume" not in lab, lab)
    rec("K5 no page errors", not errs, errs); pg.close()
    s1 = K.ST["s"]
    pg, errs = K.go(b, "?staging", seed=s1); founders(pg); pg.wait_for_timeout(600)
    lab = pg.evaluate("(document.querySelector('#rfbar:not([hidden]) .rfbs')||{}).textContent||''")
    rec("K6 fresh visit, nothing loaded: numbers, not 'resume at'", (not lab) or ("resume" not in lab), lab)
    pg.close()
    pg, errs = K.go(b, "", seed=s1); founders(pg); pg.wait_for_timeout(600)
    h = pg.evaluate("[...document.querySelectorAll('#rfbar .rfs10')].map(x=>!x.hidden)")
    rec("K7 live (RS19 live 18 Dec 15:38): the 10 s buttons are there", h == [True, True], h)
    rec("K8 live: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
