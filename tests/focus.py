# Fast area test (30 Nov): GSP hand-made covers on staging; ?staging&focus switcher for how TOC is marked
# layer: e2e
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
RETIRED = {'F3', 'F2'}
# 3 Dec (V3.7 test repair): checks of the 30 Nov mockup switchers (&nw, &toccard, &focus, &ep) were overtaken by the V3.6 look
# (white / amber outline, Play · time button). They stay listed as RETIRED, not counted; the shipped look is checked below and in wv36.py.
_rec0 = rec
def rec(n, ok, d=""):
    if n.split(" ")[0] in RETIRED: print("RETIRED " + n); return
    _rec0(n, ok, d)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging&focus", "?staging", ""]:
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(400); tag = "[" + (q or "live") + "]"
        img = pg.evaluate("(()=>{const c=document.querySelector('.nowc .im'); return getComputedStyle(c).backgroundImage + ' ' + (c.querySelector('img')?.src||'')})()")
        hasf = pg.evaluate("fetch('library.json').then(r=>r.json()).then(d=>d.learn.some(v=>v.category==='TOC'&&v.sframe))")
        if q: rec(f"F1 {tag} GSP card shows a real frame from the video" + ("" if hasf else " (frames not built yet: skipped)"), (not hasf) or ("s10.jpg" in img), img)
        else: rec(f"F1 {tag} live (30 Nov): GSP card shows a real frame from the video", "s10.jpg" in img, img)
        if q == "?staging&focus":
            g = lambda: pg.evaluate("(()=>{const c=document.querySelector('.nowc');return {bar:getComputedStyle(c,'::before').display, word:!!c.querySelector('.tocw'), small:c.querySelector('.bd small').textContent, nudge:[...c.querySelectorAll('.p2nudge')].filter(n=>n.offsetParent).length}})()")
            r1 = g(); rec(f"F2 {tag} opens on 'Amber word + left': no bar, amber TOC, count '· N left', no nudge line", r1["bar"] == "none" and r1["word"] and " left" in r1["small"] and r1["nudge"] == 0, r1)
            pg.screenshot(path="/tmp/fo_1.png", clip={"x": 0, "y": 0, "width": 390, "height": 700})
            pg.click("#nwsw.fosw button >> nth=2"); pg.wait_for_timeout(300); r2 = g(); rec(f"F3 {tag} 'Amber word': no '· left'", r2["word"] and " left" not in r2["small"] and r2["nudge"] == 0, r2)
            pg.click("#nwsw.fosw button >> nth=3"); pg.wait_for_timeout(300); r3 = g(); rec(f"F4 {tag} 'Plain': no bar, no amber word", r3["bar"] == "none" and not r3["word"] and r3["nudge"] == 0, r3)
            pg.click("#nwsw.fosw button >> nth=0"); pg.wait_for_timeout(300); r0 = g(); rec(f"F5 {tag} 'Bar (now)': no 'left' line (the card bar itself is now off on staging: Javier's 30 Nov card pick)", r0["nudge"] == 0, r0)
            pg.click("#nwsw.fosw button >> nth=1"); pg.wait_for_timeout(300)
        rec(f"F6 {tag} no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
