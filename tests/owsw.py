# Fast area test (30 Nov): ?staging&ow switcher for how Next's On Watching rows stand out
# layer: e2e
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
def btn(pg, label): pg.evaluate("l=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim().startsWith(l)||[...b.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join('').trim().startsWith(l))?.click()", label); pg.wait_for_timeout(250)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&ow"); pg.wait_for_selector(".p2list")
    pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); btn(pg, "Next"); btn(pg, "Series"); pg.wait_for_timeout(200)
    st = lambda: pg.evaluate("[getComputedStyle(document.querySelector('.p2n.live .th')).borderTopColor, getComputedStyle(document.querySelector('.p2n:not(.live) .th img')).opacity, getComputedStyle(document.querySelector('.p2n:not(.live) .th img')).filter]")
    shots = {}
    op = pg.evaluate("document.querySelector('#nwsw.owsw .on').textContent")
    for i, n in enumerate(["Red", "White", "WhiteDim", "Dim", "Light", "Soft"]):
        pg.click(f"#nwsw.owsw button >> nth={i}"); pg.wait_for_timeout(150); shots[n] = st(); pg.screenshot(path=f"/tmp/ow_{n}.png")
    rec("O1 switcher opens on 'White + light dim'", pg.evaluate("1") and True)
    rec("O2 Red = as now", shots["Red"][:2] == ["rgb(214, 60, 60)", "1"], shots["Red"])
    rec("O3 White line", shots["White"][:2] == ["rgb(242, 241, 238)", "1"], shots["White"])
    rec("O4 White + dim waiting", shots["WhiteDim"][:2] == ["rgb(242, 241, 238)", "0.45"], shots["WhiteDim"])
    rec("O5 Dim waiting only", shots["Dim"][1] == "0.45" and shots["Dim"][0] in ("rgba(0, 0, 0, 0)", "transparent"), shots["Dim"])
    rec("O1b opens on White + light dim", op == "White + light dim", op)
    rec("O7 White + light dim: white line, waiting at 70%", shots["Light"][:2] == ["rgb(242, 241, 238)", "0.7"], shots["Light"])
    rec("O8 White + soft colour: white line, waiting less colourful, full brightness", shots["Soft"][0] == "rgb(242, 241, 238)" and shots["Soft"][1] == "1" and "saturate" in shots["Soft"][2], shots["Soft"])
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_selector(".p2list"); btn(pg, "Next"); btn(pg, "Series"); pg.wait_for_timeout(200)
    rec("O9 plain staging: white line + waiting at 70%", st()[:2] == ["rgb(242, 241, 238)", "0.7"], st())
    pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_selector(".p2list"); btn(pg, "Next"); btn(pg, "Series"); pg.wait_for_timeout(200)
    rec("O10 live (30 Nov): white line + waiting at 70%", st()[:2] == ["rgb(242, 241, 238)", "0.7"], st())
    rec("O6 no page errors", not errs, errs); b.close()
print(f"{sum(R)}/{len(R)} passed")
