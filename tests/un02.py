# layer: e2e
# UN02 (staging 2 Jan 2027, Javier's go 02:10): books in Library › Up Next can be dragged by the lines, like Radio; the order is saved on Whatbox; Rules of Flow says My notes. Live follows the flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time(); LIVE = "var UN02 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"books": {"rules-of-flow": {"done": 27, "got": 198, "from": "2027-01-01", "at": 5}}}
names = lambda pg: pg.evaluate("[...document.querySelectorAll('#lbf .lbr h2')].map(e=>e.textContent.split(':')[0])")
CC, WA = "Critical Chain Project Management", "WA"
def lib(b, q, seed=SEED, tab="next"):
    pg, errs = K.go(b, q, seed=seed, fresh=True); pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(200); x = pg.locator(".nowlbl .rdc").bounding_box()
    pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500); pg.locator("#lbf nav [data-tab=%s]" % tab).click(); pg.wait_for_timeout(250); return pg, errs
def finger(pg, i, dy, grip=True, wait=0, shot=None, x=None):  # a real touch, through Chrome's own input
    e = pg.locator("#lbf .lbr").nth(i); r = (e.locator(".rfgrip") if grip else e.locator("h2")).bounding_box(); X, Y = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2; c = pg.context.new_cdp_session(pg)
    t = lambda k, y: c.send("Input.dispatchTouchEvent", {"type": k, "touchPoints": [] if k == "touchEnd" else [{"x": X, "y": y}]})
    t("touchStart", Y); pg.wait_for_timeout(wait)
    for s in range(1, 9): t("touchMove", Y + dy * s / 8); pg.wait_for_timeout(12)
    st = pg.evaluate("[!document.getElementById('unline').hidden, document.querySelectorAll('#lbf > .lbr').length]"); shot and pg.screenshot(path=shot); t("touchEnd", 0); pg.wait_for_timeout(200); return st
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ("?staging", ""):
        nm = (q or "live") + ": "; pg, errs = lib(b, q)
        if not (q or LIVE):
            rec(nm + "unchanged: no lines, same order, Explore Chapters 1 to 5", names(pg) == [CC, WA] and pg.locator("#lbf .rfgrip").count() == 0); pg.locator("#lbf nav [data-tab=read]").click(); pg.wait_for_timeout(200); rec(nm + "Read unchanged", "Explore Chapters 1 to 5" in pg.locator("#lbf .lbs").inner_text() and not errs, errs); pg.close(); continue
        rec(nm + "lines on both books, order as before", names(pg) == [CC, WA] and pg.locator("#lbf .rfgrip:visible").count() == 2, names(pg)); g = pg.locator("#lbf .rfgrip").first.bounding_box(); rec(nm + "the lines are easy to grab", g["width"] >= 44 and g["height"] >= 90, g); pg.screenshot(path="/tmp/un1.png")
        st = finger(pg, 0, 150, shot="/tmp/un2.png"); s = K.ST["s"]["books"]; rec(nm + "finger on the lines: lifts, amber line, lands below", st == [True, 1] and names(pg) == [WA, CC], (st, names(pg)))
        rec(nm + "saved on Whatbox, points untouched", [s.get("up-next-" + k, {}).get("done") for k in ("project-harmony", "critical-chain-pm")] == [0, 1] and s["rules-of-flow"]["got"] == 198, s)
        finger(pg, 1, -150); rec(nm + "and back up", names(pg) == [CC, WA], names(pg)); st = finger(pg, 0, 20); rec(nm + "a small move changes nothing", names(pg) == [CC, WA] and not st[0], st)
        finger(pg, 0, 150, grip=False); rec(nm + "a quick swipe on the book doesn't move it", names(pg) == [CC, WA]); finger(pg, 0, 170, grip=False, wait=450); rec(nm + "press and hold moves it", names(pg) == [WA, CC], names(pg))
        S2 = {"books": dict(K.ST["s"]["books"])}; h = pg.evaluate("document.querySelectorAll('#unline:not([hidden])').length+document.querySelectorAll('#lbf > .lbr').length"); rec(nm + "nothing left on the screen, nothing wider, no errors", h == 0 and pg.evaluate("document.documentElement.scrollWidth") <= 390 and not errs, (h, errs))
        pg.locator("#lbf nav [data-tab=read]").click(); pg.wait_for_timeout(200); t = pg.locator("#lbf .lbs").inner_text(); rec(nm + "Rules of Flow: My notes, no lines in Read", "My notes" in t and "Chapters 1 to 5" not in t and pg.locator("#lbf .rfgrip").count() == 0, t); pg.screenshot(path="/tmp/un3.png"); pg.close()
        pg, errs = lib(b, q, seed=S2); rec(nm + "the other device opens with the same order", names(pg) == [WA, CC], names(pg))
        r = pg.locator("#lbf .lbr").nth(1).locator(".rfgrip").bounding_box(); pg.mouse.move(r["x"] + 12, r["y"] + 50); pg.mouse.down(); pg.mouse.move(r["x"] + 12, r["y"] - 90, steps=8); pg.mouse.up(); pg.wait_for_timeout(150); rec(nm + "mouse on the Mac", names(pg) == [CC, WA] and not errs, (names(pg), errs)); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
