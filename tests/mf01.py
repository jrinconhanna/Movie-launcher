# layer: e2e
# CH01 (staging 1 Jan 21:14): one goal per chapter, due by the next day; live keeps the six goals until the flag flips.
# MF01 (staging 1 Jan 2027, Javier's go 14:42): Mastering Flow in Reading, Rules of Flow in Read with the days it took. Live follows the MF01 flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time(); Z = "\U0001F4A5"
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var MF01 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
UNLIVE = "var UN02 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
CHLIVE = "var CH01 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
SIX = dict(line="2\u00bd", days=3, wait="in 3 days", pg=(36, 39, 35, 44, 23, 34), pay=[("s 1 and 2", 38, 25), ("s 3 and 4", 39, 26), ("s 5 and 6", 36, 24), ("s 7 and 8", 50, 33), (" 9", 26, 17), ("s 10 and 11", 36, 24)])
CHAP = dict(line="3\u00bd", days=2, wait="by the next day", pg=(15, 21, 20, 19, 14, 21, 21, 23, 23, 22, 12), pay=[(" %d" % (i + 1), a, c) for i, (a, c) in enumerate(((23, 8), (30, 10), (29, 10), (27, 9), (18, 6), (32, 11), (32, 11), (38, 13), (36, 12), (33, 11), (17, 6)))])
def lib(b, q, last="2027-01-01", day="2027-01-01T15:00:00", seed=None):
    pg, errs = K.go(b, q, seed=seed or {"books": {"rules-of-flow": {"done": 27, "got": 198, "from": last, "at": 5}}}, fresh=True); pg.clock.set_fixed_time(day)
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
        C = CHAP if q or CHLIVE else SIX; A, L = C["pay"][0][1:]; N = C["days"]; due = "%d Jan" % N
        H = "(()=>{const q=s=>document.querySelector('#lbf '+s),g=q('.lbg');return [q('.lbt p').textContent,document.querySelectorAll('#lbf .lbbar i.a').length,document.querySelectorAll('#lbf .lbck').length,document.querySelectorAll('#lbf .lbst').length,g.dataset.b+'|'+g.dataset.f]})()"
        h0 = ["About %s hours" % C["line"], 0, 0, 1, "+%d %s %s|+%d %s after" % (A, Z, C["wait"], L, Z)]; h1 = ["About %s hours left \u00b7 Day 1" % C["line"], 1, 1, 0, "+%d %s by %s|+%d %s after" % (A, Z, due, L, Z)]
        h = pg.evaluate(H); rec(nm + "waits for Start reading: no tick, no squares, the gift " + C["wait"], h == h0 and "mastering-flow-start" not in K.ST["s"]["books"], h); pg.screenshot(path="/tmp/mf0.png")
        pg.locator("#lbf .lbst").click(); pg.wait_for_timeout(350); h = pg.evaluate(H); m = pg.locator("#toast").inner_text(); rec(nm + "Start: Day 1, the tick, its date, a message with Undo, saved on Whatbox", h == h1 and "first goal by " + due in m and K.ST["s"]["books"]["mastering-flow-start"]["done"] == 1, (h, m)); pg.screenshot(path="/tmp/mf00.png")
        pg.locator("#toast .undo").click(); pg.wait_for_timeout(350); h = pg.evaluate(H); rec(nm + "Undo: waits again, also on Whatbox", h == h0 and K.ST["s"]["books"]["mastering-flow-start"]["done"] == 0, h)
        pg.locator("#lbf .lbst").click(); pg.wait_for_timeout(350); t = txt(pg)
        g = pg.evaluate("(()=>{const e=document.querySelector('#lbf .lbg');return e.dataset.b+'|'+e.dataset.f})()")
        rec(nm + "Mastering Flow alone in Reading, 0/11, its hours, points kept", "Mastering Flow" in t and "RAMI GOLDRATT, AJAI KAPOOR" in t.upper() and "0/11" in t and "About %s hours left \u00b7 Day 1" % C["line"] in t and Z + " 198" in t and "Rules" not in t, t)
        rec(nm + "first goal: +%d by %s, +%d after" % (A, due, L), g == h1[4], g)
        r = pg.evaluate("['.lbg','.lbck'].map(s=>{const r=document.querySelector('#lbf '+s).getBoundingClientRect();return [r.x,r.width]})"); rec(nm + "the tick sits under the gift, no Explore", r[0] == r[1] and pg.locator("#lbf .lbc a").count() == 0, r)
        rec(nm + "its cover loads", pg.evaluate("document.querySelector('#lbf img').naturalWidth>200")); pg.screenshot(path="/tmp/mf1.png")
        w = pg.evaluate("[...document.querySelectorAll('#lbf .lbbar i')].map(e=>e.getBoundingClientRect().width)"); u = sum(w) / 211; rec(nm + "%d pieces as wide as their pages" % len(C["pg"]), len(w) == len(C["pg"]) and all(abs(a / u - c) < .6 for a, c in zip(w, C["pg"])), [round(a / u, 1) for a in w])
        seen = []
        for _ in C["pay"]: pg.locator("#lbf .lbck").click(); seen.append(pg.locator("#rfclrt").inner_text()); pg.locator("#rfclr .y").click(); pg.wait_for_timeout(350); seen.append(pg.locator("#lbf .lbpt").inner_text())
        want = []; n = 198
        for a, c, _l in C["pay"]: n += c; want += ["Finished chapter%s?" % a, "%s %d" % (Z, n)]
        s = K.ST["s"]["books"]; rec(nm + "%d goals, +%d in all in time;" % (len(C["pay"]), n - 198) + " saved on Whatbox, Rules of Flow's save untouched", seen == want and s["mastering-flow"]["done"] == 11 and s["rules-of-flow"]["got"] == 198 and "11/11" in txt(pg) and "Read in 1 day" in txt(pg), (seen, s))
        tab(pg, "next"); t = txt(pg); pg.wait_for_timeout(400); pg.screenshot(path="/tmp/mf3.png"); rec(nm + "Up Next: Critical Chain Project Management as it was, then WA with 183 pages, its cover and no bar", "Explore Chapter 1" in t and "0/11" in t and -1 < t.find("Critical Chain Project Management") < t.find("WA: Project Management by Harmony") and "YUJI KISHIRA" in t.upper() and "183 pages" in t and "0/0" not in t and pg.evaluate("[document.querySelectorAll('#lbf .lbr').length,document.querySelectorAll('#lbf .lbbar').length,[...document.querySelectorAll('#lbf img')].every(i=>i.naturalWidth>200)].join()") == "2,1,true", t)
        tab(pg, "read"); t = txt(pg); a = pg.evaluate("[...document.querySelectorAll('#lbf .lbr a')].map(a=>a.textContent+' '+a.href)")
        rec(nm + "Read: Rules of Flow first, in 7 days, 27/27, its cheatbook; Critical Chain as it was", t.index("Rules of Flow") < t.index("Critical Chain") and "Read in 7 days" in t and "27/27" in t and "89 highlights" in t and a == [("My notes" if q or UNLIVE else "Explore Chapters 1 to 5") + " https://claude.ai/artifact/VjsjnzfUVwUN2WjDRZqVSa"], (t, a))
        rec(nm + "nothing wider than the phone, no page errors", pg.evaluate("document.documentElement.scrollWidth") <= 390 and not errs, errs); pg.screenshot(path="/tmp/mf2.png"); pg.close()
        two = {"mastering-flow-start": {"done": 1, "got": 0, "from": "2027-01-01", "at": 9}}; S0 = {"books": dict(two, **{"rules-of-flow": {"done": 27, "got": 198, "from": "2027-01-01", "at": 5}})}
        pg, errs = lib(b, q, day="2027-01-%02dT23:30:00" % N, seed=S0); h = pg.evaluate(H); rec(nm + "a second device on the last day, 23:30: still in time", h[0].endswith("Day %d" % N) and h[4].startswith("+%d %s by %s" % (A, Z, due)), h)
        pg.clock.set_fixed_time("2027-01-%02dT00:05:00" % (N + 1)); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(600); h = pg.evaluate(H); rec(nm + "just after midnight: a new day, only +%d" % L, h[0].endswith("Day %d" % (N + 1)) and h[4] == "+%d %s|" % (L, Z), h)
        pg.locator("#lbf .lbck").click(); pg.locator("#rfclr .y").click(); pg.wait_for_timeout(350); h = pg.evaluate(H); rec(nm + "late tick pays the late points; the next goal starts by itself, the days go on", "%s %d" % (Z, 198 + L) in txt(pg) and h[3] == 0 and "Day %d" % (N + 1) in h[0] and "by %d Jan" % (2 * N) in h[4] and not errs, (h, errs)); pg.close()
        pg, errs = lib(b, q, last="2026-12-30"); tab(pg, "read"); rec(nm + "last tick on 30 Dec: in 5 days, not counted to today", "Read in 5 days" in txt(pg), txt(pg)); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
