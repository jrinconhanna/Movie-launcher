# Fast area test (30 Nov): ?staging&toccard switcher for TOC on the Now watching card
# layer: e2e
import os; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
RETIRED = {'C1', 'C2', 'C3'}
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
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.goto(f"http://127.0.0.1:{P}/index.html?staging&toccard"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".nowc.istoc"); pg.wait_for_timeout(300)
        lk = lambda: pg.evaluate("(()=>{const c=document.querySelector('.nowc.istoc');const pgb=c.querySelector('.pg i');return {bar:getComputedStyle(c,'::before').display, title:getComputedStyle(c.querySelector('b')).color, cnt:c.querySelector('.cnt')?getComputedStyle(c.querySelector('.cnt')).color:null, prog:pgb?getComputedStyle(pgb).backgroundColor:null, sh:getComputedStyle(c).boxShadow}})()")
        R0 = {}
        for i, n in enumerate(["Bar", "TitleProg", "Title", "Outline"]):
            pg.click(f"#nwsw.tcsw button >> nth={i}"); pg.wait_for_timeout(150); R0[n] = lk()
            if size == "phone": pg.screenshot(path=f"/tmp/tc_{n}.png", clip={"x": 0, "y": 0, "width": 390, "height": 620})
        A = "rgb(245, 185, 66)"; W = "rgb(242, 241, 238)"
        rec(f"C1 [{size}] Bar (live): amber bar, red outline", R0["Bar"]["bar"] != "none" and "214, 60, 60" in R0["Bar"]["sh"], R0["Bar"])
        rec(f"C2 [{size}] Amber title + progress: no bar, red outline, amber title and count" + (" and bar" if R0["TitleProg"]["prog"] else ""), R0["TitleProg"]["bar"] == "none" and "214, 60, 60" in R0["TitleProg"]["sh"] and R0["TitleProg"]["title"] == A and R0["TitleProg"]["cnt"] == A and (R0["TitleProg"]["prog"] in (None, A)), R0["TitleProg"])
        rec(f"C3 [{size}] Amber title only: count stays grey", R0["Title"]["title"] == A and R0["Title"]["cnt"] != A, R0["Title"])
        rec(f"C4 [{size}] Amber outline instead of red", "245, 185, 66" in R0["Outline"]["sh"] and "214, 60, 60" not in R0["Outline"]["sh"], R0["Outline"])
        gap = pg.evaluate("(()=>{const c=document.querySelector('.nowc'),l=document.querySelector('.nwcar+.nowlbl,.nowc+.nowlbl');if(!l)return ['none',0];return [l.className, Math.round(l.getBoundingClientRect().top-c.getBoundingClientRect().bottom)]})()")
        rec(f"C6 [{size}] V3.6: card \u2192 line 22, like Radio (Javier's pick 26 Dec, GP26; was 26)", gap[0] == "nowlbl" and 21 <= gap[1] <= 23, gap)
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging"); pg.wait_for_selector(".nowc.istoc"); pg.wait_for_timeout(300); ps = lk()
        rec(f"C7 [{size}] plain staging: no bar, amber outline (V3.6), white title + count (WT22, 24 Dec)", ps["bar"] == "none" and "245, 185, 66" in ps["sh"] and ps["title"] == W and ps["cnt"] == W, ps)
        pg.goto(f"http://127.0.0.1:{P}/index.html"); pg.wait_for_selector(".nowc.istoc"); pg.wait_for_timeout(300)
        rec(f"C8 [{size}] live: no bar, white title (WT22, 24 Dec)", pg.evaluate("getComputedStyle(document.querySelector('.nowc.istoc'),'::before').display") == "none" and pg.evaluate("getComputedStyle(document.querySelector('.nowc.istoc b')).color") == W)
        rec(f"C5 [{size}] no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
