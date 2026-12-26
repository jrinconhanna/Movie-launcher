# layer: e2e
# RW15 (staging 7 Dec): Radio's 🔥 This week popup uses the same box as Watching's ⚡ one (title, ✕, lined rows, dim behind),
# Growth and Fun only, no explaining sentence, under the 🔥 chip. Live keeps the old popup until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
BOX = "(sel)=>{var b=document.querySelector(sel);if(!b)return null;var c=getComputedStyle(b),t=b.querySelector(':scope > b'),r=b.getBoundingClientRect();return {bg:c.backgroundColor,rad:c.borderTopLeftRadius,pad:c.padding,tf:t?getComputedStyle(t).fontSize:'',rows:[...b.querySelectorAll('.ptr')].map(x=>x.innerText.replace(/\\s+/g,' ')),rf:b.querySelector('.ptr')?getComputedStyle(b.querySelector('.ptr')).fontSize:'',line:b.querySelector('.ptr')?getComputedStyle(b.querySelector('.ptr')).borderTopStyle:'',x:!!b.querySelector('.ptx'),txt:b.innerText,top:r.top,left:r.left,right:r.right}}"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for lab, q in (("staging", "?staging"), ("live", "")):
        pg, errs = K.go(b, q, seed=K.SEED)
        if lab == "live": pg.evaluate("document.querySelector('.nowlbl .rdc') && document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1500)
        pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300)
        if lab == "staging":
            rb = pg.evaluate("(" + BOX + ")('#rhweek .ptp')"); ch = pg.evaluate("(()=>{var r=document.querySelector('#rdf .rhfire').getBoundingClientRect();return {b:r.bottom,l:r.left}})()")
            pg.evaluate("document.querySelector('#rhweek .rhwx').click()"); pg.evaluate("document.getElementById('rdf').hidden=true"); pg.wait_for_timeout(200)
            pg.evaluate("window.__pt.pop()"); pg.wait_for_timeout(300); mb = pg.evaluate("(" + BOX + ")('#ptpop .ptp')")
            same = rb and mb and all(rb[k] == mb[k] for k in ("bg", "rad", "pad", "tf", "rf", "line", "x"))
            rec("W1 [staging] Radio's popup has Watching's box: colour, corners, padding, title and row size, lined rows, ✕", same, [rb, mb])
            rec("W2 [staging] rows are Tech (podcasts and videos together, OT24), Tech-Chill, Chill, minutes on the right", rb and [r.rsplit(" ", 2)[0] for r in rb["rows"]] == ["Tech", "Tech-Chill", "Chill"] and all(r.endswith(" min") for r in rb["rows"]), rb)
            rec("W3 [staging] no explaining sentence", rb and "earns" not in rb["txt"] and "🔥" not in rb["txt"].replace("\U0001F525 earned", ""), rb and rb["txt"])
            rec("W4 [staging] it opens right under the 🔥 chip, inside the screen", rb and 0 <= rb["top"] - ch["b"] <= 12 and rb["left"] >= 12 and rb["right"] <= pg.viewport_size["width"] - 12, [rb, ch])
            pg.evaluate("document.querySelector('#ptpop').click()")
            pg.evaluate("document.getElementById('rdf').hidden=false;document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300)
            pg.mouse.click(5, pg.viewport_size["height"] - 5); pg.wait_for_timeout(200)
            rec("W5 [staging] tapping outside closes it", not pg.evaluate("!!document.getElementById('rhweek')"))
        else:
            t = pg.evaluate("(document.querySelector('#rhweek .ptp')||{}).innerText||''")
            rec("W6 [live] live has the new popup too (RW15 live 7 Dec 12:3x): Watching's box, no sentence", "This week" in t and "earns" not in t, t)
        rec(f"W7 [{lab}] no page errors", not errs, errs); pg.close()
    TD = __import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
    pg, errs = K.go(b, "?staging", seed={"pts": {"phone": {TD: {"g": 0, "f": 3800}}}}, fresh=True)
    pg.evaluate("localStorage.removeItem('firezero')"); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.nowlbl .rdc') && document.querySelector('#rdf') && document.querySelector('#rdf').hidden && document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
    ch = pg.evaluate("document.querySelector('#rdf .rhfire').textContent")
    rec("W8 [staging] a new device counts the minutes already heard this week (LK26, 26 Dec; was: starts at 0): 63 fun minutes, the chip shows −63", ch == "\U0001F525 -63", ch)
    rec("W9 [staging] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
