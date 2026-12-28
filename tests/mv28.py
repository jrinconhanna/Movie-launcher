# layer: e2e
# OC28 piece 3 (staging 28 Dec, Javier's ok 21:10): reading points go to the one balance: one row, one +5 button. Clock: Wed 30 Dec.
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); R = []; T0 = time.time(); DAY = "2026-12-30"; Z, V, F = "\U0001F4A5", "\u26a1", "\U0001F525"
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
SEED = {"pts": {"dx": {DAY: {"g": 0, "f": 600}}}, "move": {"old": {"k": "r", "n": 5, "day": DAY, "at": 1}}}
class B:
    def __init__(s, b, day): s.b, s.day = b, day
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.set_fixed_time(s.day + "T10:00:00")
        pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('ptlog',%s)}" % json.dumps(json.dumps({"dx": {DAY: {"f": 660}}}))); return pg
def go(b, q, keep=False, day=DAY): return K.go(B(b, day), q, seed=K.ST["s"] if keep else SEED, line0=True)
def lib(pg):
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(150); x = pg.locator(".nowlbl .rdc").bounding_box()
    pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500)
P = "(()=>{const p=document.getElementById('mvp'),b=p.querySelector('.b').getBoundingClientRect();return {t:p.querySelector('#mvt').textContent,em:[...p.querySelectorAll('em')].map(e=>e.textContent),rows:p.querySelectorAll('.r').length,label:p.querySelector('.r span').textContent,off:p.querySelector('[data-go]').disabled,fits:b.left>=12&&b.right<=innerWidth-12,txt:p.innerText}})()"
toast = lambda pg: pg.locator("#toast").inner_text().replace("\n", " ") if pg.locator("#toast").is_visible() else ""
CHIP = "[document.querySelector('.nowlbl.nwtl').getAttribute('data-pt'),document.querySelector('#rdf .rhfire').textContent.trim()]"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, on in (("?staging", True), ("", LIVE)):
        nm = (q or "live") + ": "; pg, errs = go(b, q); lib(pg); pg.locator("#lbf .lbpt").click(); pg.wait_for_timeout(200)
        if not on: rec(nm + "two rows, as before", pg.locator("#mvp .r").count() == 2, pg.locator("#mvp").inner_text()); rec(nm + "no page errors", not errs, errs); pg.close(); continue
        x = pg.evaluate(P); pg.screenshot(path="/tmp/mv28.png"); rec(nm + "M1 one row: 40 to spend, the balance is -16 (what was moved to Radio before still counts)", x["rows"] == 1 and x["t"] == "Spend %s 40" % Z and x["em"] == [V + " \u221216"] and F not in x["txt"] and x["fits"], x)
        for _ in range(3): pg.locator("#mvp [data-go]").click()
        pg.wait_for_timeout(300); x = pg.evaluate(P); t = toast(pg); c = pg.evaluate(CHIP)[0]; rec(nm + "M2 three taps: -1, 25 left, one message", x["em"] == [V + " \u22121"] and x["t"].endswith(" 25") and "15 %s \u2192 %s" % (Z, V) in t, (x, t)); rec(nm + "M3 Watching follows at once", c == V + " -1", c)
        s = K.ST["s"]["move"]; rec(nm + "M4 saved on Whatbox as one run of 15", sum(v["n"] for v in s.values()) == 20 and len(s) == 2, s)
        pg.locator("#toast .undo").click(); pg.wait_for_timeout(400); x = pg.evaluate(P); rec(nm + "M5 Undo takes back all three", x["em"] == [V + " \u221216"] and x["t"].endswith(" 40"), x)
        for _ in range(8): pg.locator("#mvp [data-go]").click()
        pg.wait_for_timeout(300); x = pg.evaluate(P); rec(nm + "M6 all spent: 24 and the button is off", x["em"] == [V + " 24"] and x["off"] and x["t"].endswith(" 0"), x)
        pg.locator("#mvp .x").click(); d = pg.locator("#lbf .lbd").first.bounding_box(); pg.mouse.click(d["x"] + d["width"] / 2, d["y"] + d["height"] / 2); pg.locator("#lbm [data-go=radio]").click(); pg.wait_for_timeout(1000); c = pg.evaluate(CHIP); rec(nm + "M6b then opening Radio: 24 there too", pg.evaluate("!document.querySelector('#rdf').hidden") and c == [V + " 24"] * 2, c)
        p2, e2 = go(b, q, keep=True); c = p2.evaluate(CHIP); p2.evaluate("document.querySelector('#rdf .rhfire').click()"); p2.wait_for_timeout(300); w = p2.locator("#rhweek").inner_text().replace("\n", " "); rec(nm + "M7 a second device: 24 on both pages, Reading +45 in the box", c == [V + " 24"] * 2 and "Reading +45 " + V in w, (c, w)); p2.close()
        p3, e3 = go(b, q, keep=True, day="2027-01-04"); c = p3.evaluate(CHIP); lib(p3); p3.locator("#lbf .lbpt").click(); x = p3.evaluate(P); rec(nm + "M8 next Monday: 0, and the spent points stay spent", c == [V + " 0"] * 2 and x["t"].endswith(" 0"), (c, x)); p3.close()
        rec(nm + "M9 no page errors", not errs + e2 + e3, errs + e2 + e3); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
