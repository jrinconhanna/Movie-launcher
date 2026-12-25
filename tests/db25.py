# layer: e2e
# DB25 (staging 25 Dec 21:39, Javier's go, his recording in Founders): the lower half of the last Backlog episode, or anywhere below it (player bar included), puts the episode last. Real touches. Live follows the DB25 flag.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
from playwright.sync_api import sync_playwright
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
LIVE = "var DB25 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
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
            Q = "()=>{const l=[...document.querySelectorAll('#rfbacklist .rfrow')].pop().getBoundingClientRect(),s=document.querySelector('#rdf .rfscroll').getBoundingClientRect(),n=document.getElementById('rfline');return {t:l.top,b:l.bottom,sb:s.bottom,h:n.hidden,ln:parseFloat(n.style.top)}}"
            def drag(k, where, shot=None):
                pg.evaluate("()=>{document.querySelector('#rdf .rfscroll').scrollTop=99999}"); pg.wait_for_timeout(600); s = pg.evaluate(ST)["back"]; e = s[k]; x, y = pg.evaluate(AT, e); g = pg.evaluate(Q)
                z = {"low": g["t"] + (g["b"] - g["t"]) * .8, "up": g["t"] + (g["b"] - g["t"]) * .2, "bar": g["sb"] + 35}[where]; T("touchStart", x, y)
                for n in range(1, 11): T("touchMove", x, y + (z - y) * n / 10); pg.wait_for_timeout(12)
                pg.wait_for_timeout(300); g = pg.evaluate(Q)
                if shot: pg.screenshot(path=shot)
                T("touchEnd"); pg.wait_for_timeout(400); return e, s, pg.evaluate(ST), g
            e, a, z, g = drag(-4, "bar", "/tmp/db25.png"); last = [i for i in a if i != e] + [e]
            if not on: rec(f"live {title}: unchanged until the go, on the player bar nothing lands", z["back"] == a, z["back"][-4:]); pg.close(); continue
            rec(f"{nm} {title}: dropped on the player bar: it's last, one drag", z["back"] == last and z["now"] == s0["now"], z["back"][-4:])
            rec(f"{nm} {title}: the amber line shows under the last episode", not g["h"] and abs(g["ln"] - min(g["b"], g["sb"] - 3)) < 2, g)
            e, a, z, g = drag(-3, "low"); rec(f"{nm} {title}: dropped on the lower half of the last one: it's last", z["back"] == [i for i in a if i != e] + [e], z["back"][-4:])
            e, a, z, g = drag(-3, "up"); w = [i for i in a if i != e]; rec(f"{nm} {title}: on its upper half it lands above it, as before", z["back"] == w[:-1] + [e, w[-1]], z["back"][-4:])
            e, a, z, g = drag(-1, "bar"); rec(f"{nm} {title}: the last one dropped on the bar stays where it is", z["back"] == a and not z["ghost"], z["back"][-4:])
            rec(f"{nm} {title}: no page errors", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
