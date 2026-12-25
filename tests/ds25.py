# layer: e2e
# DS25 (staging 25 Dec 21:24, Javier's go, his recording in Founders): hold an episode from far down the Backlog near the top edge: the list scrolls until Now Listening is in view, and it can be dropped there in one go.
# Also down, holding still in the middle does nothing, letting go stops it, and a short drag works as before. Real touches. Live follows the DS25 flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
from playwright.sync_api import sync_playwright
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var DS25 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
ST = "()=>{const s=document.querySelector('#rdf .rfscroll'),i=q=>[...document.querySelectorAll(q+' .rfrow')].map(x=>x.dataset.id);return {y:Math.round(s.scrollTop),now:i('#rfnowbox'),back:i('#rfbacklist'),ghost:document.body.lastElementChild.classList.contains('rfrow')}}"
AT = "id=>{const r=document.querySelector(`#rfbacklist .rfrow[data-id='${id}'] .rfgrip`).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}"
for sid in ("lenny", "businesswars"):  # 22 episodes, like his Founders list
    E0 = K.SHOWS[sid]["episodes"]; K.SHOWS[sid]["episodes"] = [dict(E0[i % 3], id="%s-%d" % (sid, i), t="Episode %d%s" % (22 - i, " with a longer title that runs over two lines" if i % 3 == 0 else "")) for i in range(22)]; K.SHOWS[sid]["count"] = 22
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for q, on in (("?staging", True), ("", LIVE)):
        nm = q or "live"
        for sid, title in (("lenny", "Lenny"), ("businesswars", "Business Wars")):
            ids = [e["id"] for e in K.SHOWS[sid]["episodes"]]
            pg, errs = K.go(b, q, seed={"sl": {sid: {"now": ids[:2], "back": ids[2:], "at": 5}}}, top=sid); pg.set_viewport_size({"width": 375, "height": 520})
            pg.evaluate("s=>{rfOpen(s)}", sid) if pg.evaluate("typeof rfOpen==='function'") else pg.evaluate("t=>{const x=[...document.querySelectorAll('#rdf button')].find(e=>new RegExp('^(Open|Go to) .*'+t).test(e.getAttribute('aria-label')||''))||document.querySelector('#rdf .rhcv');x.click()}", title); pg.wait_for_timeout(700)
            s0 = pg.evaluate(ST); print("  ", nm, sid, len(ids), "episodes", s0["now"], len(s0["back"]))
            if len(s0["back"]) < 4: rec(nm + ": " + sid + " has a list to test", False, s0); pg.close(); continue
            cd = pg.context.new_cdp_session(pg); T = lambda t, x=0, y=0: cd.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": x, "y": y}]})
            pg.evaluate("()=>{const s=document.querySelector('#rdf .rfscroll');s.scrollTop=99999}"); pg.wait_for_timeout(250); y0 = pg.evaluate(ST)["y"]; last = s0["back"][-1]; x, y = pg.evaluate(AT, last); top = pg.evaluate("document.querySelector('.rfchips').getBoundingClientRect().bottom")
            def move(a, z, n=10):
                for i in range(1, n + 1): T("touchMove", x, a + (z - a) * i / n); pg.wait_for_timeout(12)
            T("touchStart", x, y); mid = (top + 520) / 2 - 20; move(y, mid); pg.wait_for_timeout(500); m = pg.evaluate(ST)["y"]; move(mid, top + 20); pg.wait_for_timeout(2800); s1 = pg.evaluate(ST); nb = pg.evaluate("document.querySelector('#rfnowbox').getBoundingClientRect().top")
            if not on: rec(f"live {title}: unchanged until the go, the list stays still", s1["y"] == y0, (y0, s1["y"])); T("touchEnd"); pg.close(); continue
            pg.screenshot(path="/tmp/ds25.png"); line = pg.evaluate("!document.getElementById('rfline').hidden")
            rec(f"{nm} {title}: held still in the middle, the list stays still", m == y0, (y0, m)); rec(f"{nm} {title}: held near the top, it scrolls until Now Listening is in view, and stops", y0 > 60 and s1["y"] < y0 and top - 2 <= nb <= top + 80, (y0, s1["y"], top, nb))
            r = pg.evaluate("()=>{const r=document.querySelector('#rfnowbox .rfrow').getBoundingClientRect();return r.y+r.height/2}"); move(top + 20, r); pg.wait_for_timeout(100); T("touchEnd"); pg.wait_for_timeout(500); s2 = pg.evaluate(ST)
            rec(f"{nm} {title}: dropped on the first one: it's first in Now, one drag", s2["now"] == [last] + s0["now"] and last not in s2["back"], s2); y2 = s2["y"]; pg.wait_for_timeout(500); rec(f"{nm} {title}: after letting go nothing scrolls", pg.evaluate(ST)["y"] == y2 and not s2["ghost"], (y2, s2["ghost"]))
            f = s2["back"][0]; x, y = pg.evaluate(AT, f); bot = pg.evaluate("document.querySelector('#rdf .rfscroll').getBoundingClientRect().bottom"); T("touchStart", x, y); move(y, bot - 12); pg.wait_for_timeout(2800); s3 = pg.evaluate(ST); mx = pg.evaluate("()=>{const s=document.querySelector('#rdf .rfscroll');return Math.round(s.scrollHeight-s.clientHeight)}"); T("touchEnd"); pg.wait_for_timeout(300)
            rec(f"{nm} {title}: held near the bottom, it scrolls down", s3["y"] > y2 and s3["y"] >= mx - 2, (y2, s3["y"], mx)); rec(f"{nm} {title}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
