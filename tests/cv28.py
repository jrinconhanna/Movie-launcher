# layer: e2e
# CV28 (staging 28 Dec, Javier's ok 21:32): on Radio home a loaded cover is kept through every redraw (+10 s, pause, back in the app), so it never goes black. Chrome can't show the black flash itself: his iPhone is the real check.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var CV28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"businesswars": {"now": ["businesswars-0"], "back": [], "at": 5}, "lenny": {"now": ["lenny-1", "lenny-2"], "back": [], "at": 5}, "rogan": {"now": ["rogan-0"], "back": [], "at": 5}}}
MARK = "()=>{window.cvn=0;const s=document.querySelector('#rdf .rfscroll');if(window.cvo)window.cvo.disconnect();window.cvo=new MutationObserver(m=>m.forEach(x=>{if(x.addedNodes.length)window.cvn++}));window.cvo.observe(s,{childList:true});document.querySelectorAll('#rdf .rhcover img, #rdf .rhpic img').forEach(g=>g._k=g.closest('[data-show]')?g.closest('[data-show]').dataset.show:'top')}"
LOOK = "()=>[...document.querySelectorAll('#rdf .rhcover img, #rdf .rhpic img')].map(g=>{const r=g.getBoundingClientRect(),c=g.closest('.rhcover,.rhpic').getBoundingClientRect();return {kept:!!g._k,alt:g.alt,file:g.src.split('/').pop(),fills:Math.abs(r.width-c.width)<3&&Math.abs(r.height-c.height)<3}})"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = K.go(b, q, seed=SEED, top="businesswars"); pg.wait_for_timeout(600); a0 = pg.evaluate(LOOK); pg.locator("#rdf .rhplay").first.click(); pg.wait_for_timeout(900)
        for what, act in (("+10 s", lambda: pg.locator("#rfbar [aria-label='Forward 10 seconds']").click()), ("pause", lambda: pg.locator("#rdf .rhplay").first.click()), ("back in the app", lambda: pg.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))"))):
            pg.evaluate(MARK); act(); pg.wait_for_timeout(1000); x, n = pg.evaluate(LOOK), pg.evaluate("window.cvn")
            if on: rec(nm + what + ": redrawn, every cover is the same loaded picture", n > 0 and len(x) == 6 and all(k["kept"] for k in x), (n, x))
        if on:
            rec(nm + "covers look as before: same pictures, same names, filling their box", [(k["alt"], k["file"], k["fills"]) for k in x] == [(k["alt"], k["file"], k["fills"]) for k in a0] and all(k["fills"] for k in x), (a0, x))
            pg.locator("#rdf .rhslot[data-show=rogan] .rhsp").click(); pg.wait_for_timeout(1500)
            t = pg.evaluate("()=>[document.querySelector('#rdf .rhhero:not(.off) .rhcover img').src.split('/').pop(),document.querySelector('#rdf .rhslot[data-show=businesswars] .rhpic img').src.split('/').pop()]"); rec(nm + "Rogan to the top: each show has its own cover", t == ["rogan.jpg", "businesswars.jpg"], t)
        rec(nm + "no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
