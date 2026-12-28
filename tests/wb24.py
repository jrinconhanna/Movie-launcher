# layer: e2e
# WB24 (staging 24 Dec 12:29, mockup v1.12): the week box on Watching (⚡) and Radio (🔥): earned on top with a bar towards last week's total,
# a separator, then the minutes, with a bar for Tech. Amber until last week is passed, then green and a trophy.
import os, sys, time, json, datetime, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
NLIVE = "var NL24 = true;" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
LIVE = "var WB24 = true;" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
OC = "var OC28 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()  # 28 Dec: one ⚡ balance; staging has it, live once OC28 is true
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
D = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Madrid")).date(); TD = D.isoformat(); LW = (D - datetime.timedelta(days=7)).isoformat()
G = """(id)=>{var p=document.querySelector(id+' .ptp');if(!p)return null;var bar=s=>{var t=p.querySelector(s+' .wbt');if(!t)return null;var i=t.querySelector('i'),u=t.querySelector('u'),c=getComputedStyle(i);return {w:parseFloat(i.style.width),l:u?parseFloat(u.style.left):null,ok:i.className==='ok',c:c.backgroundColor}};var r=p.getBoundingClientRect();
return {t:p.querySelector('b').textContent,e:(p.querySelector('.wbe')||{}).textContent,eb:bar('.wbe'),tb:bar('.wbo'),hr:!!p.querySelector('.wbh'),rows:[...p.querySelectorAll('.ptr')].map(x=>x.querySelector('span').textContent+' '+x.querySelector('em').textContent),l:r.left,r:r.right,w:innerWidth,over:[...p.querySelectorAll('span,em')].some(x=>x.scrollWidth>x.clientWidth+1&&getComputedStyle(x).display!=='inline')}}"""
def seed(now, last): return {"pts": {"phone": {TD: now, LW: last}}}
def watch(pg, now, last):
    pg.evaluate("([a,b])=>{var L=window.__pt.log();Object.keys(L).forEach(k=>delete L[k]);L.t={};L.t[b[0]]=b[1];L.t[a[0]]=a[1];var o=document.getElementById('ptpop');if(o)o.remove();window.__pt.pop()}", [[TD, now], [LW, last]]); pg.wait_for_timeout(200)
    return pg.evaluate("(" + G + ")('#ptpop')")
def radio(pg):
    pg.evaluate("(()=>{var o=document.getElementById('ptpop');if(o)o.remove();var r=document.getElementById('rdf');if(!r||r.hidden)document.querySelector('.nowlbl .rdc').click()})()"); pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelector('#rdf .rhfire').click()"); pg.wait_for_timeout(300); return pg.evaluate("(" + G + ")('#rhweek')")
Z = "localStorage.setItem('firezero', JSON.stringify({day:'2026-12-08',g:0,f:0,gf:0}))"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=seed({"g": 3600, "f": 1200}, {"g": 7200, "f": 600}), fresh=True); pg.evaluate(Z)
    x = watch(pg, {"g": 7140, "gf": 1200, "f": 5760}, {"g": 10920, "gf": 1800, "f": 9000})
    rec("B1 Watching: ⚡ earned 248 on top (119 × 2 + 20 × ½, the rate since 25 Dec), the fun ones not taken off", x and x["e"] == "⚡ earned248", x)
    rec("B2 a separator, then Tech 119, Tech-Chill 20, Chill 96", x and x["hr"] and x["rows"] == ["Tech 119 min", "Tech-Chill 20 min", "Chill 96 min"], x)
    rec("B3 behind last week (394): amber, the white line ahead of the bar, no trophy", x and not x["eb"]["ok"] and x["eb"]["c"] == "rgb(245, 185, 66)" and x["eb"]["w"] < x["eb"]["l"] and x["t"] == "This week", x)
    rec("B4 the Tech bar has its own line (182 min last week)", x and not x["tb"]["ok"] and abs(x["tb"]["w"] / x["tb"]["l"] - 119 / 182) < .01, x)
    rec("B5 inside the screen, nothing cut", x and x["l"] >= 12 and x["r"] <= x["w"] - 11 and not x["over"], x)
    pg.screenshot(path="/tmp/wb_w1.png"); l0 = x["eb"]["l"]
    x = watch(pg, {}, {"g": 10920, "gf": 1800}); rec("B6 Monday, nothing watched: bar at 0, the white line already in its place", x and x["eb"]["w"] == 0 and x["eb"]["l"] == l0, x)
    x = watch(pg, {"g": 12000, "gf": 0}, {"g": 10920, "gf": 1800}); rec("B7 past last week: green and a trophy", x and x["eb"]["ok"] and x["eb"]["c"] == "rgb(95, 191, 134)" and "\U0001F3C6" in x["t"] and x["tb"]["ok"], x); pg.screenshot(path="/tmp/wb_w2.png")
    x = watch(pg, {"g": 600}, {}); rec("B8 no last week: no white line, no trophy", x and x["eb"]["l"] is None and x["t"] == "This week", x)
    x = watch(pg, {"g": 180}, {}); rec("N1 no Tech last week: 3 min fills 5% of the bar (60 min = full), no white line", x and x["tb"]["w"] == 5 and x["tb"]["l"] is None and not x["tb"]["ok"], x); pg.screenshot(path="/tmp/nl_w.png")
    x = watch(pg, {"g": 7800}, {}); rec("N2 no Tech last week, 130 min: full, not more", x and x["tb"]["w"] == 100 and x["tb"]["l"] is None, x)
    x = watch(pg, {"g": 180}, {"g": 180}); rec("N3 with a last week it runs towards that, with the white line", x and abs(x["tb"]["w"] - 83.3) < .1 and x["tb"]["l"] == 83.3, x); watch(pg, {"g": 600}, {})
    pg.evaluate("document.querySelector('#ptpop .ptx').click()"); rec("B9 ✕ closes it", pg.locator("#ptpop").count() == 0)
    x = radio(pg); rec("B10 Radio: ⚡ earned (one balance since 28 Dec), last week from its own minutes, the same box", x and x["e"].startswith("⚡ earned") and x["hr"] and x["rows"] == ["Tech 60 min", "Tech-Chill 0 min", "Chill 20 min"] and not x["tb"]["ok"], x)
    rec("B11 Radio: 120 earned, half way to last week's 240", x and x["e"] == "⚡ earned120" and abs(x["eb"]["w"] / x["eb"]["l"] - .5) < .01, x)
    rec("B12 Radio: inside the screen, nothing cut", x and x["l"] >= 12 and x["r"] <= x["w"] - 11 and not x["over"], x); pg.screenshot(path="/tmp/wb_r1.png")
    pg2, e2 = K.go(b, "?staging", seed=seed({"g": 180}, {"f": 600}), fresh=True); pg2.evaluate(Z); x = radio(pg2); rec("N5 Radio: 3 min of Tech, none last week: 5%, no white line", x and x["tb"]["w"] == 5 and x["tb"]["l"] is None, x); pg2.screenshot(path="/tmp/nl_r.png"); pg2.close()
    rec("B13 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=seed({"g": 3600}, {"g": 7200}), fresh=True); pg.evaluate(Z)
    x = watch(pg, {"g": 7140}, {"g": 10920}); rec("B14 [live] " + ("the new box" if LIVE else "the box is unchanged until the go"), x and (x["eb"] is not None) == LIVE, x)
    x = watch(pg, {"g": 180}, {}); rec("N4 [live] no Tech last week: " + ("the same" if NLIVE else "unchanged until the go"), x and x["tb"]["w"] == (5 if NLIVE else 100), x); watch(pg, {"g": 7140}, {"g": 10920})
    x = radio(pg); rec("B15 [live] Radio too", x and (x["eb"] is not None) == LIVE, x); rec("B16 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
