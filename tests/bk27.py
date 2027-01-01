# layer: e2e
# BK27 (staging 27 Dec, Javier's go 01:21, mockup Chapter read v1.3): the tick on Library's book finishes the goal (5 chapters), after a Yes; saved on Whatbox, the same on a second device. Live follows the BK27 flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
K.OLDBOOK = True  # Rules of Flow in Reading, see the kit
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var BK27 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); Z = "\U0001F4A5"
def lib(b, q, day, seed=K.SEED, keep=False):
    old = K.ST["s"]; pg, errs = K.go(b, q, seed=seed, fresh=True)
    if keep: K.ST["s"] = old
    pg.clock.set_fixed_time(day); opn(pg); return pg, errs
def opn(pg):
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(200); x = pg.locator(".nowlbl .rdc").bounding_box()
    pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500)
S = """()=>{const q=s=>document.querySelector('#lbf '+s),L=[...document.querySelectorAll('#lbf .lbbar i')],g=q('.lbg');return [q('.lbpt').textContent,q('.lbbar span').textContent,L.map(e=>e.className||'-').join(''),q('.lbt p').textContent,g?g.dataset.b+'|'+g.dataset.f:'']}"""
bar = lambda d, on=True: "d" * (-(-d // 5)) + ("a" if d < 27 else "") + "-" * (5 - d // 5) if on else "d" * d + "a" + "-" * (26 - d)  # one slot per goal of 5; live before the go: one per chapter
def tick(pg, yes=True): pg.locator("#lbf .lbck").click(); t = pg.locator("#rfclrt").inner_text(); pg.locator("#rfclr " + (".y" if yes else ".no")).click(); pg.wait_for_timeout(350); return t
toast = lambda pg: pg.locator("#toast").inner_text() if pg.locator("#toast").is_visible() else ""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = lib(b, q, "2026-12-28T10:00:00"); a = pg.evaluate(S)
        rec(nm + "starts at 5/27, 45 points, +45 by 29 Dec", a == [Z + " 45", "5/27", bar(5, on), "About 2\u00bd hours left", "+45 %s by 29 Dec|+30 %s after" % (Z, Z)], a)
        if not on: rec(nm + "no tick", pg.locator("#lbf .lbck").count() == 0 and not errs, errs); pg.close(); continue
        r = pg.evaluate("['.lbg','.lbck','.lbck svg'].map(s=>{const r=document.querySelector('#lbf '+s).getBoundingClientRect();return [r.x,r.width,r.height]})"); rec(nm + "the tick has the gift's size and column", r[0] == r[1] == r[2], r)
        w = pg.evaluate("[...document.querySelectorAll('#lbf .lbbar i')].map(e=>e.getBoundingClientRect().width)"); rec(nm + "six slots: five the same width, the last (2 chapters) shorter", len(w) == 6 and max(w[:5]) - min(w[:5]) < .1 and abs(w[5] / w[0] - .4) < .02, w)
        pg.screenshot(path="/tmp/bk1.png"); n0 = len(K.ST["puts"]); t = tick(pg, False); rec(nm + "it asks; No changes nothing and saves nothing", t == "Finished chapters 6 to 10?" and pg.evaluate(S) == a and pg.locator("#rfclr").count() == 0 and len(K.ST["puts"]) == n0, t)
        pg.locator("#lbf .lbck").click(); pg.screenshot(path="/tmp/bk2.png"); pg.mouse.click(10, 780); o1 = pg.locator("#rfclr").count(); pg.locator("#lbf .lbck").click(); pg.keyboard.press("Escape"); rec(nm + "a tap outside or Escape closes it", o1 == 0 and pg.locator("#rfclr").count() == 0 and pg.evaluate(S) == a)
        tick(pg); c = pg.evaluate(S); m = toast(pg); pg.screenshot(path="/tmp/bk3.png")
        rec(nm + "Yes: 1 to 10 solid, 11 to 15 in squares, +45, the next goal by 30 Dec", c == [Z + " 90", "10/27", bar(10), "About 2 hours left", "+45 %s by 30 Dec|+30 %s after" % (Z, Z)] and "Chapters 6 to 10 read" in m and "+45" in m, (c, m))
        s = (K.ST["s"].get("books") or {}).get("rules-of-flow"); rec(nm + "saved on Whatbox", s and [s["done"], s["got"], s["from"]] == [10, 90, "2026-12-28"], s)
        z = pg.evaluate("(()=>{const r=document.querySelector('#toast').getBoundingClientRect(),n=document.querySelector('#lbf nav').getBoundingClientRect();return [r.bottom<=n.top,r.left>=0&&r.right<=innerWidth,document.elementFromPoint(r.left+20,r.top+10).id]})()"); rec(nm + "the message shows above the tabs", z == [True, True, "toast"], z)
        pg.locator("#toast .undo").click(); pg.wait_for_timeout(300); s = K.ST["s"]["books"]["rules-of-flow"]; rec(nm + "Undo: back to where it was, also on Whatbox", pg.evaluate(S) == a and [s["done"], s["got"], s["from"]] == [5, 45, "2026-12-27"], (pg.evaluate(S), s))
        tick(pg); p2, e2 = lib(b, q, "2026-12-28T11:00:00", keep=True); c2 = p2.evaluate(S); rec(nm + "a second device shows 10/27 and 90", c2[:3] == [Z + " 90", "10/27", bar(10)], c2)
        p2.clock.set_fixed_time("2027-01-04T10:00:00"); t = tick(p2); c2 = p2.evaluate(S); rec(nm + "late: +30 only, new days from then", t == "Finished chapters 11 to 15?" and c2[0] == Z + " 120" and c2[1] == "15/27" and c2[4].startswith("+45 %s by 6 Jan" % Z), (t, c2))
        pg.clock.set_fixed_time("2027-01-04T10:01:00"); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(500); c = pg.evaluate(S); rec(nm + "coming back to the first device brings it up to date", c[:2] == [Z + " 120", "15/27"], c)
        t = [tick(pg) for _ in range(3)]; c = pg.evaluate(S); rec(nm + "to the end: 26 and 27 pay +18, 27/27, no tick or gift left", t[2] == "Finished chapters 26 and 27?" and c[:4] == [Z + " 228", "27/27", bar(27), "Read"] and "+18" in toast(pg) and pg.locator("#lbf .lbck,#lbf .lbg").count() == 0, (t, c))
        pg.locator("#lbf nav [data-tab=next]").click(); rec(nm + "Up Next has no tick, nothing wider than the phone, no page errors", pg.locator("#lbf .lbck").count() == 0 and pg.evaluate("document.documentElement.scrollWidth") <= 390 and not errs + e2, errs + e2); pg.close(); p2.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
