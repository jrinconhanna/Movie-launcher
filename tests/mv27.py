# layer: e2e
# MV27 (staging 27 Dec, Javier's go 11:56, Spend reading points mockup v1): 5 a tap from Library to Movies or Radio, 1 to 1, this week only, Undo, the locks, a second device. Live follows the MV27 flag.
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var MV27 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); Z, V, F = "\U0001F4A5", "\u26a1", "\U0001F525"
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
DAY = "2026-12-30"  # a Wednesday
SEED = {"pts": {"dx": {DAY: {"g": 0, "f": 25 * 60}}}, "lock": {"on": True, "at": 5}, "sl": {"rogan": {"now": ["rogan-0"], "back": [], "at": 9}}}
class B:  # fixed day, seeded movie minutes
    def __init__(s, b, day=DAY, f=11, lock=0): s.b, s.day, s.f, s.lock = b, day, f, lock
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.set_fixed_time(s.day + "T10:00:00")
        pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('ptlog',%s);localStorage.setItem('ptlock','%d')}" % (json.dumps(json.dumps({"dx": {DAY: {"f": s.f * 60}}})), s.lock)); return pg
def go(b, q, keep=False, seed=SEED, **k):
    old = K.ST["s"]; g0 = K.RS.merge
    if keep: seed = old
    return K.go(B(b, **k), q, seed=seed, line0=True)
def lib(pg):
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(150); x = pg.locator(".nowlbl .rdc").bounding_box()
    pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500)
pt = lambda pg: pg.locator("#lbf .lbpt").inner_text()
pop = lambda pg: pg.evaluate("[...document.querySelectorAll('#mvt,#mvp em')].map(e=>e.textContent)")
chips = lambda pg: pg.evaluate("[document.querySelector('.nowlbl.nwtl').getAttribute('data-pt'),document.documentElement.classList.contains('rl40'),document.documentElement.classList.contains('pl40'),(document.querySelector('#rdf .rhfire')||{}).textContent]")
toast = lambda pg: pg.locator("#toast").inner_text().replace("\n", " ") if pg.locator("#toast").is_visible() else ""
def tap(pg, k, n=1):
    for _ in range(n): pg.locator("#mvp [data-go=%s]" % k).click()
    pg.wait_for_timeout(300)
L = "\U0001F512 "
def old(n, ok, d=""): pass  # 28 Dec: with one lock these two-lock numbers are gone; lo28.py checks the lock with reading points
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = go(b, q); fire = pg.evaluate("[...document.querySelectorAll('#rdf header *, #rdf .rhlbl *')].map(e=>e.textContent).filter(t=>/^(\ud83d\udd25|\u26a1)/.test(t))[0]"); lib(pg)
        if not on: rec(nm + "no way to spend", pt(pg) == Z + " 45" and pg.locator("#lbf button.lbpt").count() == 0 and not errs, errs); pg.close(); continue
        pg.locator("#lbf .lbpt").click(); a = pop(pg); pg.screenshot(path="/tmp/mv1.png")
        (old if q or OC else rec)(nm + "the popup: 45 to spend, movies -11, Radio locked at -25", a == ["Spend %s 45" % Z, V + " \u221211", L + F + " \u221225"], a)
        tap(pg, "r", 4); a = pop(pg); (old if q or OC else rec)(nm + "4 taps: 20 moved, still locked at -5", a[0].endswith(" 25") and a[2] == L + F + " \u22125" and "20 %s \u2192 Radio" % Z in toast(pg) and "open" not in toast(pg), (a, toast(pg)))
        tap(pg, "r"); a = pop(pg); c = chips(pg); m = toast(pg); pg.screenshot(path="/tmp/mv2.png"); s = K.ST["s"]; (old if q or OC else rec)(nm + "the 5th: 0, open again, saved on Whatbox with the lock", a == ["Spend %s 20" % Z, V + " \u221211", F + " 0"] and c[1] is False and "25 %s" % Z in m and "open again" in m and sum(x["n"] for x in s["move"].values()) == 25 and s["lock"]["on"] is False, (a, c, m, s.get("move"), s.get("lock")))
        z = pg.evaluate("(()=>{const r=document.querySelector('#toast .undo').getBoundingClientRect();return document.elementFromPoint(r.left+5,r.top+r.height/2).className})()"); pg.locator("#toast .undo").click(); pg.wait_for_timeout(400); a = pop(pg); c = chips(pg); s = K.ST["s"]
        (old if q or OC else rec)(nm + "Undo takes back all 5 and locks Radio again, also on Whatbox", z == "undo" and a == ["Spend %s 45" % Z, V + " \u221211", L + F + " \u221225"] and c[1] is True and sum(x["n"] for x in s["move"].values()) == 0 and s["lock"]["on"] is True, (z, a, c, s.get("lock")))
        tap(pg, "r", 5); tap(pg, "m", 3); m = toast(pg); a = pop(pg); c = chips(pg); rec(nm + "15 to movies: +4, its own message, the Watching chip follows", a == ["Spend %s 5" % Z, V + " 4", F + " 0"] and "15 %s \u2192 Movies" % Z in m and "4" in (c[0] or "") and "-" not in (c[0] or ""), (a, m, c))
        tap(pg, "m"); rec(nm + "nothing left: both buttons off", pop(pg)[0].endswith(" 0") and pg.locator("#mvp [data-go]:disabled").count() == 2, pop(pg)); pg.wait_for_timeout(4200); rec(nm + "the message goes after 4 s", toast(pg) == "", toast(pg))
        pg.keyboard.press("Escape"); e1 = pg.locator("#mvp").count(); o = pg.evaluate("!document.getElementById('lbf').hidden"); pg.locator("#lbf .lbpt").click(); pg.mouse.click(20, 800); rec(nm + "Escape or a tap outside closes only the popup; the Library number is 0", e1 == 0 and o and pg.locator("#mvp").count() == 0 and pt(pg) == Z + " 0", (e1, o, pt(pg)))
        p2, e2 = go(b, q, keep=True); fire2 = p2.evaluate("document.querySelector('#rdf').textContent.match(/(\ud83d\udd25|\u26a1)\s*-?\d+/)[0].replace(/\s/g,'')"); lk = p2.evaluate("[...document.querySelectorAll('#rdf .rllk')].length"); p2.evaluate("(()=>{const e=[...document.querySelectorAll('#rdf *')].filter(x=>!x.children.length||x.tagName==='BUTTON').find(x=>/^(\ud83d\udd25|\u26a1)/.test(x.textContent.trim()));(e.closest('button')||e).click()})()"); p2.wait_for_timeout(300); w = p2.locator("#rhweek").inner_text().replace("\n", " "); p2.screenshot(path="/tmp/mv3.png")
        rec(nm + "a second device: Radio at 0 and open; This week has its own line, Reading +25, not in earned", fire2 == (V + "9" if q or OC else F + "0") and chips(p2)[1] is False and ("Reading +45 " + V if q or OC else "Reading +25 " + F) in w and "earned 0" in w, (fire2, chips(p2), w))
        p2.locator("#rhweek .ptx").click(); lib(p2); p2.locator("#lbf .lbpt").click(); a = pop(p2); rec(nm + "a second device: Library 0, movies +9", a == ["Spend %s 0" % Z, V + " 9", F + " 0"], a); p2.close()
        p3, e3 = go(b, q, keep=True, day="2027-01-04"); lib(p3); p3.locator("#lbf .lbpt").click(); a = pop(p3); rec(nm + "next Monday: both start at 0, the spent points stay spent", a == ["Spend %s 0" % Z, V + " 0", F + " 0"], a); p3.close()
        p4, e4 = go(b, q, f=45, lock=1); lib(p4); p4.locator("#lbf .lbpt").click(); a = pop(p4); tap(p4, "m", 9); a2 = pop(p4); c = chips(p4); m = toast(p4); p4.locator("#toast .undo").click(); p4.wait_for_timeout(300); a3 = pop(p4); (old if q or OC else rec)(nm + "movies locked at -45: 45 points open them, Undo locks again", a[1] == L + V + " \u221245" and a2[1] == V + " 0" and c[2] is False and "open again" in m and a3[1] == a[1] and chips(p4)[2] is True, (a, a2, c, m, a3))
        rec(nm + "nothing wider than the phone, no page errors", p4.evaluate("document.documentElement.scrollWidth") <= 390 and not errs + e2 + e3 + e4, errs + e2 + e3 + e4); p4.close(); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
