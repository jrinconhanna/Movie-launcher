# layer: e2e
# 24 Dec 00:30 (Javier): Lenny on Radio looks like TOC on Watching (row and top card), glow included; Founders keeps the normal look. Live follows LT24.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
ON = "var LT24 = true" in open(os.path.join(K.ROOT, "index.html")).read(); R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"sl": {"lenny": {"now": ["lenny-1", "lenny-2", "lenny-0"], "back": [], "at": 5}}, "played": {"lenny-1": {"on": True, "at": 6}}, "lists": {"now": [K.STAR[1][0], K.STAR[0][0]], "back": [], "at": 5}}
Y = "rgb(245, 185, 66)"; W = "rgb(242, 241, 238)"
S = """(sel)=>{const c=document.querySelector('#rdf '+sel),g=getComputedStyle;if(!c)return null;const s=g(c),q=(x)=>{const e=c.querySelector(x);return e?g(e):null},r=x=>{const b=x.getBoundingClientRect();return [b.left,b.top,b.width,b.height].map(v=>Math.round(v))};const gl=[...document.querySelectorAll('#rdf .lt24g')].filter(e=>!e.hidden);
return {sh:s.boxShadow,b:s.borderTopWidth+' '+s.borderTopColor,bg:s.backgroundColor,t:(q('.rhslt')||q('h1')).color,n:(q('.rhplc')||q('.rhcount')).color,d:[...(c.querySelector('.rhpl>div')||c.querySelector('.rhcount').previousElementSibling).children].map(e=>g(e).backgroundColor),box:r(c),glow:gl.map(e=>[r(e),g(e).boxShadow]).concat(c.classList.contains('rhslot')&&s.boxShadow!=='none'?[[r(c),s.boxShadow]]:[]),w:document.querySelector('#rdf .rfscroll').scrollWidth,hd:g(document.querySelector('#rdf .rhhdr')).backgroundColor}}"""
def slide(pg, car, i): pg.evaluate("([c,i])=>{const g=document.querySelector('#rdf '+c+' .rhpg');g.scrollLeft=i?g.children[1].offsetLeft-g.children[0].offsetLeft:0}", [car, i]); pg.wait_for_timeout(500)
near = lambda a, b: all(abs(x - y) <= 1 for x, y in zip(a, b))
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", ON)):
        nm = q or "live"; pg, errs = K.go(b, q, seed=SEED, top="businesswars"); pg.wait_for_timeout(500)
        a = pg.evaluate(S, ".rhslot[data-show=lenny]"); f = pg.evaluate(S, ".rhslot[data-show=founders]")
        if on:
            rec(nm + ": Lenny's row has TOC's outline, tint, yellow title and count", a["b"] == "2px rgba(245, 185, 66, 0.45)" and a["bg"] == "rgba(245, 185, 66, 0.09)" and a["t"] == Y and a["n"] == Y, a)
            rec(nm + ": dashes yellow, the unplayed ones faint", a["d"] == [Y, "rgba(245, 185, 66, 0.18)", "rgba(245, 185, 66, 0.18)"], a["d"])
            rec(nm + ": soft glow exactly round the row", len(a["glow"]) == 1 and near(a["glow"][0][0], a["box"]) and "24px 2px" in a["glow"][0][1] and a["w"] <= 390, [a["glow"], a["box"]])
            rec(nm + ": Founders keeps the normal look", f["t"] != Y and "245" not in f["bg"], f)
            pg.screenshot(path="/tmp/lt_row.png"); slide(pg, ".rhrcar", 1); g1 = pg.evaluate(S, ".rhslot[data-show=founders]")["glow"]; slide(pg, ".rhrcar", 0); g2 = pg.evaluate(S, ".rhslot[data-show=lenny]")["glow"]
            rec(nm + ": the glow goes on Founders and comes back on Lenny", g1 == [] and len(g2) == 1, [g1, g2])
            pg.locator("#rdf .rhslot[data-show=lenny] .rhslt").click(); pg.wait_for_timeout(500); o = pg.evaluate(S, ".rhslot[data-show=lenny]")
            rec(nm + ": opened, the glow grows with the row", o["box"][3] > a["box"][3] + 20 and near(o["glow"][0][0], o["box"]), [o["glow"], o["box"]])
        else: rec(nm + ": flag off, Lenny's row as before", a["t"] != Y and a["glow"] == [], a)
        rec(nm + ": no page errors", not errs, errs); pg.close()
        pg, errs = K.go(b, q, seed=SEED, top="lenny"); pg.wait_for_timeout(500); h = pg.evaluate(S, ".rhhero[data-show=lenny]")
        if on:
            rec(nm + ": Lenny on top has TOC's yellow outline, olive card, white title, dashes and count", h["b"].endswith("rgba(245, 185, 66, 0.85)") and h["bg"] == "rgb(71, 64, 47)" and h["t"] == W and h["n"] == W and h["d"] == [W, "rgba(242, 241, 238, 0.22)", "rgba(242, 241, 238, 0.22)"], h)
            rec(nm + ": the wide glow is on the card itself (MS24, like Movies), and not cut by the title line", h["glow"] == [] and "44px 4px" in h["sh"] and h["hd"] == "rgba(0, 0, 0, 0)" and h["w"] <= 390, h)
            pg.screenshot(path="/tmp/lt_top.png"); slide(pg, ".rhcar", 1); f = pg.evaluate(S, ".rhhero[data-show=founders]")
            rec(nm + ": swiped to Founders: no glow, normal card", f["glow"] == [] and f["sh"] == "none" and f["bg"] == "rgb(58, 58, 62)", f)
        else: rec(nm + ": flag off, Lenny's card as before", h["bg"] == "rgb(58, 58, 62)" and h["glow"] == [], h)
        rec(nm + ": no page errors (top)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
