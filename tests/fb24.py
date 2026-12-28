# layer: e2e
# FB24 (staging 24 Dec 21:45, Javier's go): finishing a whole Tech playlist on Watching also pays its 10% as 🔥 on Radio: chip, earned number, blue piece, lock. Not for the Playlists category. Live follows the FB24 flag. Clock: Thu 31 Dec.
import sys, os, time, datetime, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var FB24 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
if OC: print("PASS replaced by oc28.py: Radio's box shows only what I heard"); sys.exit(0)
class B:
    def __init__(s, b, log, lock): s.b, s.log, s.lock = b, log, lock
    def new_page(s, **k):
        pg = s.b.new_page(**k); pg.clock.install(time=datetime.datetime(2026, 12, 31, 12, 0))
        pg.add_init_script("if(!sessionStorage.q){sessionStorage.q=1;localStorage.setItem('ptlog',%s);localStorage.setItem('rdlock','%s')}" % (json.dumps(json.dumps(s.log)), s.lock)); return pg
BOX = """()=>{var o=document.getElementById('rhweek');if(o)o.remove();var c=document.querySelector('#rdf .rhfire');c.click();var p=document.querySelector('#rhweek .ptp'),e=p.querySelector('.wbe'),i=[...e.querySelectorAll('.wbt i')],u=e.querySelector('u'),T=e.querySelector('.wbt').getBoundingClientRect(),q=x=>x.getBoundingClientRect(),r={chip:c.textContent.replace(/[^0-9-]/g,''),n:e.querySelector('em').textContent,c:i.map(x=>getComputedStyle(x).backgroundColor),w:i.map(x=>q(x).width/T.width),u:u?(q(u).left-T.left)/T.width:null,gap:i[1]?Math.abs(q(i[1]).left-q(i[0]).right):null,rows:[...p.querySelectorAll('.ptr em')].map(x=>x.textContent),over:p.scrollWidth>p.clientWidth+1,lock:document.documentElement.classList.contains('rl40')};document.getElementById('rhweek').remove();return r}"""
D, W = "2026-12-30", "2026-12-23"
def bn(path, pts, day=D, n=1): return {"bn:" + path: {day: {"b": pts, "n": n}}}
GSP = bn("TOC/GSP Series", 128)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def box(q, now, log, lock="0", last=None, shot=None):
        pg, errs = K.go(B(b, log, lock), q, seed={"pts": {"mac": {D: now, **({W: last} if last else {})}}}, line0=True); pg.wait_for_timeout(500); x = pg.evaluate(BOX)
        if shot: pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.screenshot(path=shot)
        pg.close(); x["errs"] = errs; return x
    s = ""; now = {"tv": 3600, "f": 1200}
    a = box(s, now, {}); x = box(s, now, GSP, last={"g": 7200}, shot="/tmp/fb.png")
    rec("without a bonus: 60 earned, 40 left, one yellow piece", a["n"] == "60" and a["chip"] == "40" and len(a["c"]) == 1, a)
    rec("with GSP's bonus: 60 +128 and 168 left", x["n"] == "60 +128" and x["chip"] == "168", x)
    rec("the blue piece is joined to the bar, in proportion, nothing cut", len(x["c"]) == 2 and x["c"][1] == "rgb(124, 196, 255)" and x["gap"] < .6 and abs(x["w"][1] / sum(x["w"]) - 128 / 188) < .01 and not x["over"], x)
    rec("the minutes below don't change", x["rows"] == a["rows"], (a["rows"], x["rows"]))
    y = box(s, now, bn("Playlists/Backlog/Ryan Serhant", 6)); rec("a playlist from Playlists gives no 🔥", y["n"] == "60" and y["chip"] == "40", y)
    y = box(s, now, bn("TOC/GSP Series", 128, D, 2)); rec("an undone bonus gives no 🔥", y["n"] == "60" and y["chip"] == "40", y)
    y = box(s, now, bn("TOC/GSP Series", 128, W)); rec("last week's bonus moves the white line, not this week's points", y["n"] == "60" and y["chip"] == "40" and y["u"] is not None, y)
    y = box(s, {"f": 3000}, {}, "1"); z = box(s, {"f": 3000}, GSP, "1"); rec("Chill is locked at -50, and the bonus opens it", y["lock"] and y["chip"] == "-50" and not z["lock"] and z["chip"] == "78", (y, z))
    l = box("", now, GSP); rec("[live] " + ("the same" if LIVE else "no 🔥 bonus until the go"), (l["n"], l["chip"]) == (("60 +128", "168") if LIVE else ("60", "40")), l)
    rec("no page errors", not any(k["errs"] for k in (a, x, y, z, l))); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
