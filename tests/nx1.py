# layer: e2e
# V3-Fix2 item 11 piece 1 (staging 9 Dec, Javier, Next mockup v1.2): Next titles NOW WATCHING and BACKLOG in Radio's BACKLOG size
# (13px, 800, 2.4px), the backlog count on the right, a border on the NOW WATCHING box; 9 Dec 11:5x: the box spacing copied from Radio's Now box. Live since 9 Dec 13:1x.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nxkit as K
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
CHK = """(()=>{var L=document.querySelector('.p2list'),t=L.querySelector('.p2sep.nwtl'),b=L.querySelector('.p2sep.bkh'),ct=t&&getComputedStyle(t),cb=b&&getComputedStyle(b),lv=L.querySelector('.p2n.live');
 return {t:t?t.textContent:null,b:b?b.firstChild.textContent:null,n:b?+b.querySelector('.bkc').textContent:null,shown:[].filter.call(L.querySelectorAll('.p2n:not(.live)'),function(x){return getComputedStyle(x).display!=='none'}).length,
 fs:[ct&&ct.fontSize,cb&&cb.fontSize],ls:[ct&&ct.letterSpacing,cb&&cb.letterSpacing],bd:ct&&ct.borderTopWidth,lvb:lv&&getComputedStyle(lv).borderLeftWidth}})()"""
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        for who in ("javier", "chrissi"):
            pg, errs = K.open_next(b, q, who); c = pg.evaluate(CHK)
            if True:  # live since 9 Dec 13:1x (Javier's go): staging and live run the same checks
                sp = pg.evaluate("""(()=>{var t=document.querySelector('.p2list .p2sep.nwtl'),r=document.querySelector('.p2list .p2n.live'),th=r.querySelector('.th'),T=t.getBoundingClientRect(),R=r.getBoundingClientRect(),H=th.getBoundingClientRect(),rr=document.createRange();rr.selectNodeContents(t);var tx=rr.getBoundingClientRect();
                  return {side:Math.round(T.left),textL:Math.round(tx.left-T.left),top:Math.round(tx.top-T.top),gap:Math.round(H.top-tx.bottom),picL:Math.round(H.left-T.left),bottom:Math.round(R.bottom-H.bottom),rad:getComputedStyle(t).borderTopLeftRadius}})()""")
                rec(f"N7 [{lab}] {who}: box spacing copied from Radio's Now box (6 / 13 / 12 / 16 / 15, 18px corners)", sp == {"side": 6, "textL": 13, "top": 12, "gap": 16, "picL": 13, "bottom": 15, "rad": "18px"}, sp)
                rec(f"N1 [{lab}] {who}: titles NOW WATCHING and BACKLOG", (c["t"] or "").lower() == "now watching" and (c["b"] or "").lower() == "backlog", c)
                rec(f"N2 [{lab}] {who}: both 13px, 2.4px letter spacing", c["fs"] == ["13px", "13px"] and c["ls"] == ["2.4px", "2.4px"], c)
                rec(f"N3 [{lab}] {who}: BACKLOG count = waiting rows shown", c["n"] == c["shown"] and c["n"] > 0, c)
                rec(f"N4 [{lab}] {who}: border on the NOW WATCHING box", c["bd"] not in (None, "0px") and c["lvb"] not in (None, "0px"), c)
            else:
                rec(f"N5 [{lab}] {who}: live unchanged (On Watching, no BACKLOG title)", (c["t"] or "").lower() == "on watching" and c["b"] is None, c)
            rec(f"N6 [{lab}] {who}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
