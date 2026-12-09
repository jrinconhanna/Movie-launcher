# layer: e2e
__file__=__import__('os').path.abspath(__file__) if '__file__' in dir() else '/home/claude/movie-launcher/tests/tocsw.py'  # Fast area test (30 Nov): ?staging&toc colour switcher for the TOC line
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for size, vp in [("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})]:
        pg = b.new_page(viewport=vp, device_scale_factor=2); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&toc"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(400)
        col = lambda: pg.evaluate("getComputedStyle(document.querySelector('.nowc.istoc'),'::before').backgroundColor")
        c0 = col(); pg.keyboard.press("ArrowRight"); pg.keyboard.press("ArrowRight"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(100)
        rec(f"K1 [{size}] switcher shows; → changes the TOC line colour (Gold)", pg.evaluate("document.querySelector('#tocsw span').textContent")=="Gold" and col()!=c0, (c0,col()))
        pg.click("#tocsw button >> nth=7"); rec(f"K2 [{size}] tapping a swatch picks it", pg.evaluate("document.querySelector('#tocsw span').textContent")=="Blue")
        pg.reload(); pg.wait_for_selector(".p2list"); rec(f"K3 [{size}] the pick survives a reload", pg.evaluate("document.querySelector('#tocsw span').textContent")=="Blue")
        if size=="phone": pg.screenshot(path="/tmp/toc.png")
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_selector(".p2list"); rec(f"K4 [{size}] plain staging: no switcher; TOC line is amber, 4px", not pg.evaluate("document.getElementById('tocsw')") and pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.nowc.istoc'),'::before');return c.backgroundColor+' '+c.width})()")=="rgb(245, 185, 66) 4px", pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.nowc.istoc'),'::before');return c.backgroundColor+' '+c.width})()"))
        pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_selector(".p2list"); rec(f"K6 [{size}] live (30 Nov): no bar on the TOC card", pg.evaluate("getComputedStyle(document.querySelector('.nowc.istoc'),'::before').display") == "none")
        rec(f"K5 [{size}] no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
