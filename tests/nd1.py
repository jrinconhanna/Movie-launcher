# layer: e2e
# V3-Fix2 item 7 pieces 1-2 (staging 9 Dec, Javier): drag on Next like Radio; piece 2: drop on NOW WATCHING to watch it. Grab the lines on the right and drop: a white line shows
# where it lands and the row moves within its kind (mouse and touch both use pointer events). Grabbing the lines doesn't open the menu;
# a long press on the row still does. Live unchanged (no white line, phone can't drag) until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
ORDER = "[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>x.dataset.id)"
def ctr(pg, sel): return pg.evaluate("(s)=>{var e=document.querySelector(s).getBoundingClientRect();return [e.left+e.width/2,e.top+e.height/2,e.top,e.bottom]}", sel)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg, errs = K.open_next(b, "?staging"); o0 = pg.evaluate(ORDER)
    g = ctr(pg, ".p2list .p2n:not(.live):nth-of-type(n) >> nth=0") if False else None
    rows = pg.evaluate("[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>{var g=x.querySelector('.gr').getBoundingClientRect(),r=x.getBoundingClientRect();return [g.left+g.width/2,g.top+g.height/2,r.top,r.bottom]})")
    gx, gy = rows[2][0], rows[2][1]; ty = rows[0][2] + 6
    pg.mouse.move(gx, gy); pg.mouse.down(); pg.mouse.move(gx, (gy + ty) / 2, steps=4); pg.mouse.move(gx, ty, steps=4); pg.wait_for_timeout(100)
    ln = pg.evaluate("(()=>{var l=document.getElementById('ndline');return l&&!l.hidden?Math.round(l.getBoundingClientRect().top):null})()")
    rec("D1 [staging] while dragging a white line shows above the target row", ln is not None and abs(ln - (rows[0][2] - 2)) <= 3, [ln, rows[0][2]])
    pg.mouse.up(); pg.wait_for_timeout(600); o1 = pg.evaluate(ORDER)
    rec("D2 [staging] dropping moves the 3rd backlog row to the top of the backlog", o1[:3] == [o0[2], o0[0], o0[1]] and sorted(o1) == sorted(o0), [o0[:4], o1[:4]])
    rec("D3 [staging] grabbing the lines opened no menu", pg.evaluate("!document.getElementById('p2menu')"))
    rows = pg.evaluate("[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>{var g=x.querySelector('.gr').getBoundingClientRect(),r=x.getBoundingClientRect();return [g.left+g.width/2,g.top+g.height/2,r.top,r.bottom]})")
    gx, gy = rows[0][0], rows[0][1]; ty = rows[-1][3] + 20
    pg.mouse.move(gx, gy); pg.mouse.down(); pg.mouse.move(gx, ty, steps=8); pg.mouse.up(); pg.wait_for_timeout(600); o2 = pg.evaluate(ORDER)
    rec("D4 [staging] dropping below the last row moves it to the bottom", o2[-1] == o1[0] and sorted(o2) == sorted(o0), [o1[:2], o2[-2:]])
    live0 = pg.evaluate("document.querySelector('.p2list .p2n.live').dataset.id")
    rows = pg.evaluate("[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>{var g=x.querySelector('.gr').getBoundingClientRect();return [g.left+g.width/2,g.top+g.height/2]})")
    lv = ctr(pg, ".p2list .p2n.live")
    pg.mouse.move(rows[0][0], rows[0][1]); pg.mouse.down(); pg.mouse.move(lv[0], lv[1], steps=8); pg.mouse.up(); pg.wait_for_timeout(600)
    lv1 = pg.evaluate("document.querySelector('.p2list .p2n.live').dataset.id"); o3 = pg.evaluate(ORDER)
    rec("D5 [staging] piece 2: dropping on NOW WATCHING makes it what I'm watching; the old one tops the backlog", lv1 == o2[0] and o3[0] == live0, [live0, lv1, o3[:2]])
    r0 = ctr(pg, ".p2list .p2n:not(.live) .nm"); pg.mouse.click(r0[0], r0[1], button="right"); pg.wait_for_timeout(300)
    rec("D6 [staging] the row's menu (right click / long press) still opens as before", pg.evaluate("!!document.getElementById('p2menu')"))
    pg.set_viewport_size({"width": 390, "height": 600}); pg.evaluate("document.querySelectorAll('.p2list .p2n:not(.live)')[6].scrollIntoView({block:'center'})"); pg.wait_for_timeout(300); y0 = pg.evaluate("window.scrollY")
    rows = pg.evaluate("[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>{var g=x.querySelector('.gr').getBoundingClientRect(),r=x.getBoundingClientRect();return [g.left+g.width/2,g.top+g.height/2,r.top,r.bottom]}).filter(q=>q[2]>60&&q[3]<560)")
    pg.evaluate("()=>{window._ys=[];var o=window.scrollTo;window.scrollTo=function(){window._ys.push(1);return o.apply(window,arguments)};var ro=new MutationObserver(function(){window._ys2=(window._ys2||0)+(window.scrollY<50?1:0)});ro.observe(document.body,{childList:true,subtree:true})}")
    pg.mouse.move(rows[-1][0], rows[-1][1]); pg.mouse.down(); pg.mouse.move(rows[-1][0], rows[0][2] + 6, steps=8); pg.mouse.up(); pg.wait_for_timeout(700); y1 = pg.evaluate("window.scrollY")
    rec("D11 [staging] the page never collapses or jumps during the redraw (no scroll fix-ups needed, scroll never near the top)", pg.evaluate("window._ys.length") == 0 and not pg.evaluate("window._ys2||0"), pg.evaluate("[window._ys.length, window._ys2||0]"))
    rec("D10 [staging] scrolled down, dragging a row up keeps the page where it was (no jump to the top)", y0 > 200 and abs(y1 - y0) <= 4, [y0, y1])
    rec("D7 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.open_next(b, ""); rows = pg.evaluate("[...document.querySelectorAll('.p2list .p2n:not(.live)')].map(x=>{var g=x.querySelector('.gr').getBoundingClientRect(),r=x.getBoundingClientRect();return [g.left+g.width/2,g.top+g.height/2,r.top]})")
    pg.mouse.move(rows[2][0], rows[2][1]); pg.mouse.down(); pg.mouse.move(rows[2][0], rows[0][2] + 6, steps=6)
    rec("D8 [live] live since 9 Dec 13:1x: dragging shows the white drop line", pg.evaluate("!!document.getElementById('ndline')")); pg.mouse.up()
    rec("D9 [live] no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
