# layer: e2e
# Radio All filter, piece 2 (staging 13 Dec, Javier, Radio All filter mockup v1.1 option 2): on a show's All, search + filter
# stay pinned right under the Now / All chips while the list scrolls, with a thin line once stuck; the filter menu still opens
# from there. Live: search scrolls away as before.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
K.SHOWS["killtony"]["episodes"] = [{"id": "killtony-%d" % i, "t": "Kill Tony episode %d" % (40 - i), "d": "2026-11-%02d" % (28 - i % 27), "len": 3600, "desc": "", "mp3": "https://audio.test/killtony%d.mp3" % i} for i in range(40)]
GEO = "(()=>{var sc=document.querySelector('#rdf .rfscroll'),r=sc.getBoundingClientRect().top,ch=sc.querySelector('.rfchips').getBoundingClientRect(),s=sc.querySelector('.rfsrow').getBoundingClientRect();return {chip:Math.round(ch.bottom-r),row:Math.round(s.top-r),vis:s.top>=r&&s.bottom<=innerHeight,line:getComputedStyle(sc.querySelector('.rfsrow')).borderBottomColor}})()"
def open_all(pg):
    pg.evaluate("document.querySelector('#rdf .rhslot[data-show=killtony]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.go(b, "?staging", seed=K.SEED); pg.set_viewport_size({"width": 390, "height": 800}); pg.wait_for_timeout(800)
    open_all(pg)
    g0 = pg.evaluate(GEO)
    rec("P1 [staging] at the top: search row right under the chips, no line", abs(g0["row"] - g0["chip"]) <= 1 and g0["line"] == "rgba(0, 0, 0, 0)", g0)
    pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=1500"); pg.wait_for_timeout(400)
    g1 = pg.evaluate(GEO)
    rec("P2 [staging] scrolled far down: search + filter still on screen, right under the pinned chips", g1["vis"] and abs(g1["row"] - g1["chip"]) <= 1, g1)
    rec("P3 [staging] the thin line shows once stuck", g1["line"] == "rgb(44, 44, 46)", g1["line"])
    pg.evaluate("document.querySelector('#rdf .rfaf').click()"); pg.wait_for_timeout(200)
    m = pg.evaluate("(()=>{var m=document.querySelector('#rdf .rfafm');if(!m)return null;var r=m.getBoundingClientRect();return {vis:r.top>0&&r.bottom<innerHeight,top:document.elementFromPoint(r.left+20,r.top+20)?.closest('.rfafm')!==null}})()")
    rec("P4 [staging] the filter menu opens from the pinned row, on top of the list", m and m["vis"] and m["top"], m)
    pg.evaluate("document.querySelector('#rdf .rfafm [data-af=all]').click()"); pg.wait_for_timeout(200)
    pg.fill("#rdf .rfq-in", "episode 7"); pg.wait_for_timeout(300)
    rec("P5 [staging] search from the pinned row finds the episode", pg.evaluate("[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)") == ["killtony-33"], pg.evaluate("[...document.querySelectorAll('#rffeed .rfrow')].map(r=>r.dataset.id)"))
    rec("P6 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed=K.SEED); pg.set_viewport_size({"width": 390, "height": 800}); pg.wait_for_timeout(800)
    open_all(pg); pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=1500"); pg.wait_for_timeout(400)
    rec("P7 [live] live since 13 Dec 12:1x: search + filter stay pinned under the chips", (lambda g: g["vis"] and abs(g["row"] - g["chip"]) <= 1)(pg.evaluate(GEO)), pg.evaluate(GEO))
    rec("P8 [live] no page errors", not errs, errs); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
