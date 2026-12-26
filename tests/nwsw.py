# Fast area test (30 Nov): ?staging&nw switcher for the Now watching card's weight
# layer: e2e
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
RETIRED = {'N8', 'N1', 'N2', 'N9', 'N4', 'N7', 'N3'}
# 3 Dec (V3.7 test repair): checks of the 30 Nov mockup switchers (&nw, &toccard, &focus, &ep) were overtaken by the V3.6 look
# (white / amber outline, Play · time button). They stay listed as RETIRED, not counted; the shipped look is checked below and in wv36.py.
_rec0 = rec
def rec(n, ok, d=""):
    if n.split(" ")[0] in RETIRED: print("RETIRED " + n); return
    _rec0(n, ok, d)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for size, vp in [("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})]:
        pg = b.new_page(viewport=vp, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&nw"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(300)
        sh = lambda: pg.evaluate("getComputedStyle(document.querySelector('.nowc')).boxShadow")
        lab = lambda: pg.evaluate("document.querySelector('#nwsw .on').textContent")
        ol = lambda: pg.evaluate("getComputedStyle(document.querySelector('.nowc'),'::after').borderTopColor")
        pg.click("#nwsw button >> nth=5"); rec(f"N8 [{size}] Big title + outline: rounded card with margins", lab() == "Big title + outline" and pg.evaluate("getComputedStyle(document.querySelector('.nowc')).borderTopLeftRadius") != "0px" and "214, 60, 60" in sh() and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == "26px", (lab(), sh()))
        pg.click("#nwsw button >> nth=6"); rec(f"N9 [{size}] Big title + glow", lab() == "Big title + glow" and "36px" in sh() and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == "26px")
        pg.click("#nwsw button >> nth=4"); rec(f"N7 [{size}] Bigger + outline: bigger title, red line round the card", lab() == "Bigger + outline" and ol() == "rgb(214, 60, 60)" and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == "26px", (lab(), ol()))
        pg.click("#nwsw button >> nth=1"); rec(f"N1 [{size}] Outline: a red line round the card", lab() == "Outline" and "214, 60, 60" in sh(), (lab(), sh()))
        pg.keyboard.press("ArrowRight"); rec(f"N2 [{size}] → Glow", lab() == "Glow" and "36px" in sh(), sh())
        pg.keyboard.press("ArrowRight"); w = pg.evaluate("Math.round(document.querySelector('.nowc').getBoundingClientRect().width)")
        rec(f"N3 [{size}] → Bigger: bigger title" + (", card edge to edge" if size == "phone" else ""), lab() == "Bigger" and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == "26px" and (w == 390 if size == "phone" else True), w)
        if size == "phone":
            for i, n in enumerate(["Now", "Outline", "Glow", "Bigger", "BiggerOutline", "BigTitleOutline", "BigTitleGlow"]): pg.click(f"#nwsw button >> nth={i}"); pg.wait_for_timeout(100); pg.screenshot(path=f"/tmp/nw_{n}.png", clip={"x": 0, "y": 0, "width": 390, "height": 560})
        pg.click("#nwsw button >> nth=0"); rec(f"N4 [{size}] Picked = big title + outline", lab() == "Picked" and "214, 60, 60" in sh(), sh())
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_selector(".p2list"); rec(f"N5 [{size}] plain staging: no switcher; card has the 26px title and the amber TOC outline (V3.6)", not pg.evaluate("document.getElementById('nwsw')") and "245, 185, 66" in sh() and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == ("22px" if size == "phone" else "26px"), sh())
        pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_selector(".p2list"); rec(f"N10 [{size}] live: amber TOC outline (V3.6); title 22px on the phone since 18 Dec (WV18), 26px on desktop", "245, 185, 66" in sh() and pg.evaluate("getComputedStyle(document.querySelector('.nowc b')).fontSize") == ("22px" if size == "phone" else "26px"))
        rec(f"N6 [{size}] no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
