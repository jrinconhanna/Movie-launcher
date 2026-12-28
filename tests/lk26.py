# layer: e2e
# LK26 (staging 26 Dec, Javier, Podcasts Bugs · 9): the Radio lock is saved on Whatbox with the minutes: same on iPhone and web, and it
# only opens once the latest minutes are in and 🔥 is at 0 or more. Uses Javier's own minutes of 21–26 Dec, moved to this week.
import os, sys, time, re, datetime, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)), flush=True)
TD = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
LIVE = bool(re.search(r"var LK26 = true", open(os.path.join(K.ROOT, "index.html")).read()))
def day(f, gf=0, g=0): return {"pts": {"phone": {TD: {"g": g, "f": f, "gf": gf}}}}
J = """({chip:(document.querySelector('#rdf .rhfire')||{}).textContent,red:document.documentElement.classList.contains('rl40'),grey:[...document.querySelectorAll('#rdf .rhslot[data-show=rogan],#rdf .rhhero')].some(e=>(e.dataset.show==='rogan'||e.querySelector('.rhcover[data-show=rogan]'))&&e.classList.contains('rllk')),flag:localStorage.getItem('rdlock')})"""
def openr(pg):
    pg.wait_for_timeout(1800)
    if pg.evaluate("!document.querySelector('#rdf')||document.querySelector('#rdf').hidden"): pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1300)
HTML = open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
class F:  # 28 Dec: the page as it will be after the go (OC28 on), to rehearse the one shared lock
    def __init__(s, b): s.b = b
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.route("**/index.html*", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=HTML.replace("var OC28 = false", "var OC28 = true"))); return pg
def dev(b, q, seed, **k):  # a new page = a new device (its own storage)
    pg, e = K.go(F(b) if q else b, q, seed=seed, top="rogan", fresh=True, **k); return pg, e
def srv(): return K.ST["s"].get("lock")
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging"] + ([""] if LIVE else []):
        nm = "[live] " if q == "" else "[staging] "
        # 1. the iPhone reaches −40: the lock goes to Whatbox
        pg, e = dev(b, q, day(2700)); openr(pg); s = pg.evaluate(J); L = srv()
        rec(nm + "K1 at −45 it locks and the lock is saved on Whatbox", s["red"] and s["grey"] and L and L["on"], [s, L])
        # 2. 40 min of Business Wars (half a point since 28 Dec): −25, still locked, on the same device after a restart
        seed = dict(day(2700, 2400), lock=L); K.ST["s"] = K.RS.merge(K.ST["s"], seed); pg.reload(); openr(pg); s = pg.evaluate(J)
        rec(nm + "K2 back at −25 it stays locked after a restart", s["chip"].endswith("-25") and s["red"] and s["grey"], s)
        # 3. the bug: the app starts with an old copy of the minutes (0) and Whatbox answers late
        pg.evaluate("(()=>{var r=JSON.parse(localStorage.getItem('radiost'));r.pts={};localStorage.setItem('radiost',JSON.stringify(r))})()"); pg.reload(); openr(pg); s = pg.evaluate(J)
        rec(nm + "K3 starting with old minutes doesn’t open it", s["chip"].endswith("-25") and s["red"] and s["grey"] and srv()["on"], [s, srv()])
        # 4. Whatbox can't be reached: stays locked
        pg.evaluate("(()=>{var r=JSON.parse(localStorage.getItem('radiost'));r.pts={};localStorage.setItem('radiost',JSON.stringify(r))})()"); pg.route("**/radio.comfypigeon.box.ca/state", lambda r: r.abort()); pg.reload(); openr(pg); s = pg.evaluate(J)
        rec(nm + "K4 without Whatbox it stays locked", s["red"] and s["grey"], s); rec(nm + "K5 no page errors", not e, e); pg.close()
        # 5. web, a device that never saw −40: same 🔥, also locked
        pg, e = dev(b, q, seed); openr(pg); s = pg.evaluate(J)
        rec(nm + "K6 the web opens at −25 and is locked too", s["chip"].endswith("-25") and s["red"] and s["grey"], s)
        # 6. back to 0 there: opens, and Whatbox knows
        K.ST["s"] = K.RS.merge(K.ST["s"], day(2700, 5520)); pg.reload(); openr(pg); s = pg.evaluate(J); L = srv()
        rec(nm + "K7 at 0 or more it opens, on Whatbox too", not s["red"] and not s["grey"] and L["on"] is False, [s, L]); pg.close()
        # 7. never locked: −25 stays open
        pg, e2 = dev(b, q, day(1500)); openr(pg); s = pg.evaluate(J)
        rec(nm + "K8 −25 without having reached −40 stays open", s["chip"].endswith("-25") and not s["red"] and not srv(), [s, srv()])
        n = len(K.ST["puts"]); pg.wait_for_timeout(2500); rec(nm + "K9 no repeated saving while nothing changes", len(K.ST["puts"]) - n == 0, len(K.ST["puts"]) - n)
        rec(nm + "K10 no page errors", not e and not e2, [e, e2]); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
