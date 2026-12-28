# layer: e2e
# LN26 (staging 27 Dec, Javier's go 26 Dec 23:52): Lenny on Radio pays like a Tech video, in 🔥: 30% of an episode's minutes on time (3 days per hour),
# 10% of all when every episode in Now is played; the gift after 0/2 shows both. ⚡ doesn't change. Live follows the LN26 flag. Clock: Tue 12 Jan 2027.
import sys, os, time, datetime, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)), flush=True)
LIVE = "var LN26 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
def sign(g, q): return g and dict(g, t=g["t"].replace("\U0001F525", "old sign").replace("\u26a1", "\U0001F525")) if q or OC else g
K.SHOWS["lenny"]["episodes"][0].update(len=82 * 60, t="First principles"); K.SHOWS["lenny"]["episodes"][1].update(len=59 * 60, t="Why PMs")  # Javier's two episodes of 26 Dec
A, Z = "lenny-0", "lenny-1"
class B:
    def __init__(s, b, log): s.b, s.log = b, log
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.install(time=datetime.datetime(2027, 1, 12, 12, 0))
        pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('ptlog',%s)}" % json.dumps(json.dumps(s.log))); return pg
GIFT = """()=>{const g=[...document.querySelectorAll('#rdf .gf25')].find(x=>x.getBoundingClientRect().width);if(!g)return null;g.click();const o=document.getElementById('gfpop'),r=o.getBoundingClientRect(),t=o.innerText.trim(),q=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2),z={t:t,on:r.left>=0&&r.right<=innerWidth,up:r.bottom<=g.getBoundingClientRect().top+1,top:o.contains(q),n:document.querySelectorAll('#rdf .gf25').length,home:!!document.querySelector('#rdf .rhfire'),play:!!(document.getElementById('radioAudio')&&!document.getElementById('radioAudio').paused)};g.click();return z}"""
FIRE = "document.querySelector('#rdf .rhfire').textContent.replace(/[^0-9-]/g,'')"
CK = "(()=>{var x=JSON.parse(localStorage.ptlog||'{}')['sp:radio/lenny'];return x&&x.c.b})()"
clock = lambda d: {"sp:radio/lenny": {"c": {"b": d, "n": 1}}}
def seed(played=(), pos=True): return {"p": {A: {"t": 30, "at": 5}} if pos else {}, "played": {i: {"on": True, "at": 5} for i in played}, "sl": {"lenny": {"now": [A, Z], "back": [], "at": 9}}}
def finish(pg):  # the fake audio is 60 s: jump to its end
    pg.evaluate("(()=>{var b=document.querySelector('#rdf .rhhero .rhplay,#rdf .rhhero .rfplay,#rdf .rhhero [aria-label^=Play]')||[...document.querySelectorAll('#rdf .rhhero button')].find(x=>/Play|left/.test(x.textContent));b.click()})()"); pg.wait_for_timeout(2500)
    pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.duration-1})()"); pg.wait_for_timeout(2500)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def go(q, log, sd, top="lenny"): return K.go(B(b, log), q, seed=copy.deepcopy(sd), top=top, line0=True)
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"; hf = bool(q) or "var RD27 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read(); by, dd = ("16", "4") if hf else ("17", "5")  # RD27 (27 Dec): up to half a day rounds down
        pg, errs = go(q, {}, seed()); g = sign(pg.evaluate(GIFT), q)
        if not on: rec(nm + ": no gift on Lenny yet, no clock", g is None and pg.evaluate(CK) is None, g); rec(nm + ": no page errors", not errs, errs); pg.close(); continue
        rec(nm + ": Lenny 0/2: +25 on its date (1h 22m, 4.1 days), +14 for all; the clock started", g and g["t"] == "+25 \U0001F525 by %s Jan\n+14 \U0001F525 for all" % by and pg.evaluate(CK) == 20270112, (g, pg.evaluate(CK)))
        rec(nm + ": popup on the screen, above the gift, on top; the tap plays and opens nothing", g and g["on"] and g["up"] and g["top"] and g["home"] and not g["play"] and g["n"] == 1, g)
        pg.evaluate("document.querySelector('#rdf .gf25').click()"); pg.screenshot(path="/tmp/ln26_top.png"); pg.evaluate("document.querySelector('#rdf .gf25').click()")
        f0 = int(pg.evaluate(FIRE)); y0 = pg.evaluate("window.__pt.bal()"); finish(pg); f1 = int(pg.evaluate(FIRE)); g = sign(pg.evaluate(GIFT), q)
        rec(nm + ": first episode on time: +25", f1 - f0 == 25, (f0, f1)); rec(nm + ": 1/2: the next one says +18 by 15 Jan, still +14", g and g["t"] == "+18 \U0001F525 by 15 Jan\n+14 \U0001F525 for all", g)
        finish(pg); f2 = int(pg.evaluate(FIRE)); rec(nm + ": second one: +18 and +14 for all of Now", f2 - f1 == 32, (f1, f2)); rec(nm + ": 2/2: no gift", pg.evaluate(GIFT) is None)
        rec(nm + ": Watching's ⚡ didn't change", pg.evaluate("window.__pt.bal()") == y0, y0)
        pg.reload(); pg.wait_for_timeout(2500); rec(nm + ": still there after a reload", int(pg.evaluate(FIRE)) == f2, pg.evaluate(FIRE)); finish(pg); f3 = int(pg.evaluate(FIRE)); rec(nm + ": a replay on time pays its speed bonus again", f3 - f2 in (18, 25), (f2, f3))
        rec(nm + ": no page errors", not errs, errs); pg.close()
        pg, errs = go(q, clock(20270101), seed()); g = sign(pg.evaluate(GIFT), q); f0 = int(pg.evaluate(FIRE)); finish(pg); rec(nm + ": late: only for all, no speed bonus", g and g["t"] == "+14 \U0001F525 for all" and int(pg.evaluate(FIRE)) == f0, (g, f0, pg.evaluate(FIRE))); pg.close()
        pg, errs = go(q, {}, seed(), top="rogan"); g = sign(pg.evaluate(GIFT), q); rec(nm + ": as a row under Rogan: same gift", g and g["t"].startswith("+25 \U0001F525 by %s Jan" % by) and g["on"] and g["home"] and g["n"] == 1, g)
        pg.evaluate("[...document.querySelectorAll('#rdf .gf25')].find(x=>x.getBoundingClientRect().width).click()"); pg.screenshot(path="/tmp/ln26_row.png"); pg.close()
        pg, errs = go(q, {}, seed(pos=False)); g = sign(pg.evaluate(GIFT), q); rec(nm + ": never listened to Lenny: the days, no date", g and g["t"].startswith("+25 \U0001F525 in %s days" % dd) and pg.evaluate(CK) is None, g); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
