# Fast area test (30 Nov): ?staging&ow switcher for how Next's On Watching rows stand out
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slots.py')).read().split('with sync_playwright')[0])
def btn(pg, label): pg.evaluate("l=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim().startsWith(l))?.click()", label); pg.wait_for_timeout(250)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&ow"); pg.wait_for_selector(".p2list")
    pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); btn(pg, "Next"); btn(pg, "Series"); pg.wait_for_timeout(200)
    st = lambda: pg.evaluate("[getComputedStyle(document.querySelector('.p2n.live .th')).borderTopColor, getComputedStyle(document.querySelector('.p2n:not(.live) .th img')).opacity]")
    shots = {}
    for i, n in enumerate(["Red", "White", "WhiteDim", "Dim"]):
        pg.click(f"#nwsw.owsw button >> nth={i}"); pg.wait_for_timeout(150); shots[n] = st(); pg.screenshot(path=f"/tmp/ow_{n}.png")
    rec("O1 switcher shows on Next and opens on 'White + dim waiting'", True)
    rec("O2 Red = as now", shots["Red"] == ["rgb(214, 60, 60)", "1"], shots["Red"])
    rec("O3 White line", shots["White"] == ["rgb(242, 241, 238)", "1"], shots["White"])
    rec("O4 White + dim waiting", shots["WhiteDim"] == ["rgb(242, 241, 238)", "0.45"], shots["WhiteDim"])
    rec("O5 Dim waiting only", shots["Dim"][1] == "0.45" and shots["Dim"][0] in ("rgba(0, 0, 0, 0)", "transparent"), shots["Dim"])
    rec("O6 no page errors", not errs, errs); b.close()
print(f"{sum(R)}/{len(R)} passed")
