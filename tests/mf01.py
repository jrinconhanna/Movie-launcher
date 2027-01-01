# layer: e2e
# MF01 (staging 1 Jan 2027, Javier's go 14:42): Mastering Flow in Reading, Rules of Flow in Read with the days it took. Live follows the MF01 flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time(); Z = "\U0001F4A5"
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var MF01 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
def lib(b, q, last="2027-01-01", day="2027-01-01T15:00:00"):
    pg, errs = K.go(b, q, seed={"books": {"rules-of-flow": {"done": 27, "got": 198, "from": last, "at": 5}}}, fresh=True); pg.clock.set_fixed_time(day)
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(200); x = pg.locator(".nowlbl .rdc").bounding_box()
    pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(600); return pg, errs
txt = lambda pg: pg.locator("#lbf .lbs").inner_text()
tab = lambda pg, k: (pg.locator("#lbf nav [data-tab=%s]" % k).click(), pg.wait_for_timeout(250))
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = lib(b, q); t = txt(pg)
        if not on:
            rec(nm + "unchanged, Rules of Flow 27/27 in Reading", "Rules of Flow" in t and "27/27" in t and "Mastering" not in t and not errs, t); tab(pg, "read"); rec(nm + "Read unchanged", "Rules" not in txt(pg)); pg.close(); continue
        g = pg.evaluate("(()=>{const e=document.querySelector('#lbf .lbg');return e.dataset.b+'|'+e.dataset.f})()")
        rec(nm + "Mastering Flow alone in Reading, 0/11, 2\u00bd hours, points kept", "Mastering Flow" in t and "RAMI GOLDRATT, AJAI KAPOOR" in t.upper() and "0/11" in t and "About 2\u00bd hours left" in t and Z + " 198" in t and "Rules" not in t, t)
        rec(nm + "first goal: +105 by 3 Jan, +70 after", g == "+105 %s by 3 Jan|+70 %s after" % (Z, Z), g)
        r = pg.evaluate("['.lbg','.lbck'].map(s=>{const r=document.querySelector('#lbf '+s).getBoundingClientRect();return [r.x,r.width]})"); rec(nm + "the tick sits under the gift, no Explore", r[0] == r[1] and pg.locator("#lbf .lbc a").count() == 0, r)
        rec(nm + "its cover loads", pg.evaluate("document.querySelector('#lbf img').naturalWidth>200")); pg.screenshot(path="/tmp/mf1.png")
        seen = []
        for _ in range(3): pg.locator("#lbf .lbck").click(); seen.append(pg.locator("#rfclrt").inner_text()); pg.locator("#rfclr .y").click(); pg.wait_for_timeout(350); seen.append(pg.locator("#lbf .lbpt").inner_text())
        s = K.ST["s"]["books"]; rec(nm + "goals 1 to 5, 6 to 10, 11; +105, +105, +21; saved on Whatbox, Rules of Flow's save untouched", seen == ["Finished chapters 1 to 5?", Z + " 303", "Finished chapters 6 to 10?", Z + " 408", "Finished chapter 11?", Z + " 429"] and s["mastering-flow"]["done"] == 11 and s["rules-of-flow"]["got"] == 198 and "11/11" in txt(pg), (seen, s))
        tab(pg, "next"); rec(nm + "Up Next unchanged", "Critical Chain Project Management" in txt(pg) and "Explore Chapter 1" in txt(pg) and "0/11" in txt(pg), txt(pg))
        tab(pg, "read"); t = txt(pg); a = pg.evaluate("[...document.querySelectorAll('#lbf .lbr a')].map(a=>a.textContent+' '+a.href)")
        rec(nm + "Read: Rules of Flow first, in 7 days, 27/27, its cheatbook; Critical Chain as it was", t.index("Rules of Flow") < t.index("Critical Chain") and "Read in 7 days" in t and "27/27" in t and "89 highlights" in t and a == ["Explore Chapters 1 to 5 https://claude.ai/artifact/VjsjnzfUVwUN2WjDRZqVSa"], (t, a))
        rec(nm + "nothing wider than the phone, no page errors", pg.evaluate("document.documentElement.scrollWidth") <= 390 and not errs, errs); pg.screenshot(path="/tmp/mf2.png"); pg.close()
        pg, errs = lib(b, q, last="2026-12-30"); tab(pg, "read"); rec(nm + "last tick on 30 Dec: in 5 days, not counted to today", "Read in 5 days" in txt(pg), txt(pg)); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
