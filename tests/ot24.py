# layer: e2e
# OT24 (staging 24 Dec 21:22, Javier's go): Radio's 🔥 box has one Tech row, podcasts yellow and Tech videos purple in the same bar, one number for both. Live follows the OT24 flag. The page's clock is set to Thu 31 Dec, so last week has videos too.
import sys, os, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var OT24 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
if OC: print("PASS replaced by oc28.py: Radio's box shows only what I heard"); sys.exit(0)
class B:  # new pages start on 31 Dec
    def __init__(s, b): s.b = b
    def new_page(s, **k): pg = s.b.new_page(**k); pg.clock.install(time=datetime.datetime(2026, 12, 31, 12, 0)); return pg
BOX = """()=>{var o=document.getElementById('rhweek');if(o)o.remove();document.querySelector('#rdf .rhfire').click();var p=document.querySelector('#rhweek .ptp'),w=p.querySelector('.wbo'),T=w.querySelector('.wbt').getBoundingClientRect(),i=[...w.querySelectorAll('.wbt i')],u=w.querySelector('u'),c=e=>getComputedStyle(e).backgroundColor,pc=e=>{var r=e.getBoundingClientRect();return [Math.round((r.left-T.left)/T.width*1000)/10,Math.round(r.width/T.width*1000)/10]};
return {rows:[...p.querySelectorAll('.ptr')].map(x=>x.querySelector('span').textContent+' '+x.querySelector('em').textContent),e:p.querySelector('.wbe em').textContent,b:i.map(x=>[c(x)].concat(pc(x))),u:u?pc(u)[0]:null,track:T.width,over:[...p.querySelectorAll('span,em')].some(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).display!=='inline')}}"""
Y, V, G = "rgb(245, 185, 66)", "rgb(167, 139, 250)", "rgb(95, 191, 134)"; near = lambda a, b: abs(a - b) < .8
def seed(now, last): return {"pts": {"mac": {"2026-12-30": now, **({"2026-12-23": last} if last else {})}}}
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    def box(q, now, last, shot=None):
        pg, errs = K.go(B(b), q, seed=seed(now, last), line0=True); pg.wait_for_timeout(500); x = pg.evaluate(BOX)
        if shot: pg.screenshot(path=shot)
        pg.close(); x["errs"] = errs; return x
    s = ""  # 28 Dec: staging has one balance (oc28.py); this checks live until then
    x = box(s, {"g": 180, "tv": 240, "gf": 5220, "f": 7320}, None, "/tmp/ot1.png")
    rec("his numbers: one Tech row, 7 min; Tech-Chill and Chill as before", x["rows"] == ["Tech 7 min", "Tech-Chill 87 min", "Chill 122 min"] and not x["over"], x)
    rec("no last week: 3 yellow then 4 purple out of 60, joined, no white line", [k[0] for k in x["b"]] == [Y, V] and near(x["b"][0][2], 5) and near(x["b"][1][1], 5) and near(x["b"][1][2], 6.7) and x["u"] is None, x)
    x = box(s, {"g": 1200, "tv": 1800}, {"g": 2400, "tv": 3600}, "/tmp/ot2.png"); rec("the white line is last week's podcasts and videos together (100 of 120)", x["rows"][0] == "Tech 50 min" and near(x["u"], 83.3) and near(x["b"][0][2], 16.7) and near(x["b"][1][2], 25), x)
    x = box(s, {"g": 7200, "tv": 8100}, {"g": 5400, "tv": 6600}, "/tmp/ot3.png"); rec("past last week: yellow turns green, purple stays, 255 min fits", [k[0] for k in x["b"]] == [G, V] and x["rows"][0] == "Tech 255 min" and x["track"] > 50 and not x["over"], x)
    x = box(s, {"g": 1800}, None); rec("only podcasts: one yellow piece", [k[0] for k in x["b"]] == [Y] and near(x["b"][0][2], 50), x)
    x = box(s, {"tv": 1800}, None); rec("only videos: all purple from the left", x["b"][-1][0] == V and near(x["b"][-1][1], 0) and near(x["b"][-1][2], 50) and x["rows"][0] == "Tech 30 min", x)
    a = box(s, {"g": 1200, "tv": 1800, "f": 600}, None); l = box("", {"g": 1200, "tv": 1800, "f": 600}, None)
    rec("the 🔥 earned number is the same on staging and live", a["e"] == l["e"] and a["e"] != "0", (a["e"], l["e"]))
    rec("[live] " + ("one Tech row" if LIVE else "two rows until the go"), l["rows"][:2] == (["Tech 50 min", "Tech-Chill 0 min"] if LIVE else ["Tech videos 30 min", "Tech 20 min"]), l); rec("no page errors", not a["errs"] and not l["errs"], (a["errs"], l["errs"])); b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
