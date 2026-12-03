# Fast area test (30 Nov): ?staging&tocrow switcher for the TOC row when it isn't playing; 'left to finish' gone on staging
# layer: e2e
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slots.py')).read().split('with sync_playwright')[0])
L2 = dict(LISTS); L2["Playlists"] = ["f:Steve Jobs/1996-1999 (Apple Comeback)"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for size, vp in [("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})]:
        pg = b.new_page(viewport=vp, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&tocrow"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.evaluate("localStorage.setItem('learndone', JSON.stringify([]))"); pg.add_init_script("window.__go=function(){}"); pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelector('.p2r[data-id=\"i:tv|Gold Rush\"]').scrollIntoView({block:'center'})"); xy = pg.evaluate("(()=>{const r=document.querySelector('.p2r[data-id=\"i:tv|Gold Rush\"] .p2v').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.mouse.click(xy[0], xy[1]); pg.wait_for_timeout(600)
        top = pg.evaluate("document.querySelector('.p2r.top')?.dataset.id")
        rec(f"T1 [{size}] the TOC row is in the list (not playing)", top == "f:TOC/GSP Series", top)
        rec(f"T2 [{size}] no 'left to finish' anywhere", not pg.evaluate("[...document.querySelectorAll('.p2nudge')].some(n=>n.offsetParent)"))
        def look():
            return pg.evaluate("(()=>{const r=document.querySelector('.p2r.top'),v=r.querySelector('.p2v'),b=getComputedStyle(r,'::before');return {bar:b.display==='none'?0:Math.round(parseFloat(b.height)), pic:Math.round(v.getBoundingClientRect().height), sh:getComputedStyle(v).boxShadow, after:getComputedStyle(v,'::after').content, prog:getComputedStyle(r.querySelector('.p2cp .cb i')).backgroundColor, track:getComputedStyle(r.querySelector('.p2cp .cb')).backgroundColor, count:getComputedStyle(r.querySelector('.p2cp')).color, left:Math.round(v.getBoundingClientRect().left), title:getComputedStyle(r.querySelector('.t')).color, edge:getComputedStyle(v,'::after').borderLeftWidth+' '+getComputedStyle(v,'::after').borderLeftColor}})()")
        res = {}
        for i, n in enumerate(["Bar", "ByPic", "Glow", "Outline", "Under", "Tag", "GlowBar", "Amber", "NoBar", "Edge", "Title"]):
            pg.click(f"#nwsw.trsw button >> nth={i}"); pg.wait_for_timeout(150); res[n] = look()
            if size == "phone": pg.evaluate("document.querySelector('.p2r.top').scrollIntoView({block:'center'})"); pg.wait_for_timeout(100); r = pg.evaluate("(()=>{const b=document.querySelector('.p2r.top').getBoundingClientRect();return [b.top,b.height]})()"); pg.screenshot(path=f"/tmp/tr_{n}.png", clip={"x": 0, "y": max(0, r[0] - 40), "width": 390, "height": r[1] + 80})
        rec(f"T3 [{size}] Bar by picture: the bar is as tall as the picture", abs(res["ByPic"]["bar"] - res["ByPic"]["pic"]) <= 2, res["ByPic"])
        rec(f"T4 [{size}] Glow / Outline: amber around the picture, no bar", res["Glow"]["bar"] == 0 and "245, 185, 66" in res["Glow"]["sh"] and "245, 185, 66" in res["Outline"]["sh"], (res["Glow"], res["Outline"]))
        rec(f"T5 [{size}] Bar under picture / TOC tag", res["Under"]["after"] != "none" and "TOC" in res["Tag"]["after"], (res["Under"], res["Tag"]))
        rec(f"T7 [{size}] Glow + bar by picture: picture-high bar and amber glow", abs(res["GlowBar"]["bar"] - res["GlowBar"]["pic"]) <= 2 and "245, 185, 66" in res["GlowBar"]["sh"], res["GlowBar"])
        rec(f"T8 [{size}] Glow + bar + amber progress: count bar turns amber", res["Amber"]["prog"] == "rgb(245, 185, 66)" and res["GlowBar"]["prog"] != "rgb(245, 185, 66)", (res["Amber"], res["GlowBar"]["prog"]))
        nb = res["NoBar"]; rec(f"T9 [{size}] Glow + amber progress, no bar: no bar, glow, amber fill + count, light amber track, picture lines up", nb["bar"] == 0 and "245, 185, 66" in nb["sh"] and nb["prog"] == "rgb(245, 185, 66)" and nb["count"] == "rgb(245, 185, 66)" and "245, 185, 66, 0.18" in nb["track"] and nb["left"] == pg.evaluate("Math.round(document.querySelectorAll('.p2list .p2v')[1].getBoundingClientRect().left)"), nb)
        ed = res["Edge"]; rec(f"T10 [{size}] Edge on picture: amber left edge inside the picture, no side bar, picture lines up", ed["bar"] == 0 and ed["edge"] == "5px rgb(245, 185, 66)" and ed["left"] == nb["left"] and ed["prog"] == "rgb(245, 185, 66)", ed)
        tt = res["Title"]; rec(f"T11 [{size}] Edge + glow + amber progress + title: title amber too", tt["title"] == "rgb(245, 185, 66)" and tt["edge"] == ed["edge"] and res["Edge"]["title"] != "rgb(245, 185, 66)", tt)
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(300)
        if pg.evaluate("document.querySelector('.p2r.top')?.dataset.id") == "f:TOC/GSP Series":
            ps = look(); rec(f"T12 [{size}] plain staging: the picked look (edge, glow, amber title + progress)", ps["bar"] == 0 and ps["edge"].startswith("5px") and ps["title"] == "rgb(245, 185, 66)", ps)
        rec(f"T6 [{size}] no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
