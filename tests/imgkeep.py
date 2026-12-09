# layer: e2e
# 9 Dec fix (Javier's recording): on Next, switching chips, pictures no longer go blank for a moment: pictures are loaded up front,
# kept and reused (the same loaded picture comes back), no lazy loading on Next. Live since 9 Dec 13:1x.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
MARK = "()=>{var i=0;document.querySelectorAll('.p2list img').forEach(function(g){g._k=++i;});return i}"
BACK = """()=>{document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft',bubbles:true}));document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));var a=[...document.querySelectorAll('.p2list img')];return {n:a.length,reused:a.filter(g=>g._k).length,ready:a.filter(g=>g.complete&&g.naturalWidth>0).length,lazy:a.filter(g=>g.loading==='lazy').length}}"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.add_init_script(K.init("javier")); pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(3500)
        pg.evaluate("()=>{var b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&/^Next\\d*$/.test(x.textContent.trim()))[0];if(b)b.click();}"); pg.wait_for_timeout(800)
        pg.evaluate("(c)=>{var b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&x.textContent.replace(/\\d+/g,'').trim().endsWith(c))[0];if(b)b.click();}", "Docs"); pg.wait_for_timeout(3000)
        n = pg.evaluate(MARK); c = pg.evaluate(BACK)
        if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
            rec("P1 [staging] back on a chip, its pictures are the same loaded pictures (reused, ready at once)", n > 0 and c["reused"] == c["n"] and c["ready"] == c["n"], c)
            rec("P2 [staging] no lazy loading on Next", c["lazy"] == 0, c)
        else:
            rec("P3 [live] unchanged: pictures are rebuilt (lazy)", c["reused"] == 0, c)
        rec(f"P4 [{lab}] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
