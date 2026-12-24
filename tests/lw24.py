# layer: e2e
# LW24 (staging 24 Dec 12:49, Triage Bugs · 8): a long web link in an open description never makes a Radio card wider than the screen
# (Rogan #2596, Javier's iPhone, 375 wide), on the top card and on the rows; an ordinary description looks the same as before.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "var LW24 = true;" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
TXT = "William Shatner is an Emmy and Golden Globe Award-winning actor, author, and musician best known for his role as Captain James T. Kirk. "
URL = "https://www.youtube.com/watch?v=abcdefghijk&list=PLabcdefghijklmnopqrstuvwxyz&t=1234567890"  # nothing in it can break onto a new line
M = "(sel)=>{var h=[...document.querySelectorAll('#rdf '+sel)].find(x=>x.querySelector('.rhmore'));if(!h)return null;var r=h.getBoundingClientRect(),m=0;h.querySelectorAll('*').forEach(e=>{m=Math.max(m,e.getBoundingClientRect().right)});return {l:Math.round(r.left),w:Math.round(r.width),h:Math.round(r.height),in:Math.round(m-r.right)}}"
def run(b, q, sid, sel, w, desc):
    for s in ("rogan", "businesswars"):
        for e in K.SHOWS[s]["episodes"]: e["desc"] = desc
    pg, errs = K.go(b, q, fresh=True, top="rogan"); pg.set_viewport_size({"width": w, "height": 812}); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{var r=document.getElementById('rdf');if(!r||r.hidden)document.querySelector('.nowlbl .rdc').click()})()"); pg.wait_for_timeout(1200)
    if sel == ".rhhero": pg.evaluate("document.querySelector('#rdf .rhhero .rhtt').click()")
    else:
        x = pg.evaluate("(()=>{var r=document.querySelector('#rdf .rhslot[data-show=businesswars]').getBoundingClientRect();return [r.left+r.width*.55,r.top+30]})()"); pg.mouse.click(x[0], x[1])
    pg.wait_for_timeout(500); m = pg.evaluate("(" + M + ")('" + sel + "')"); pg.screenshot(path="/tmp/lw_%s_%s_%d.png" % ("s" if q else "l", sel[1:], w)); pg.close(); return m, errs
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (375, 430):
        m, e = run(b, "?staging", "rogan", ".rhhero", w, TXT + URL); rec(f"L1 [staging, {w}] top card open with a long link: exactly the screen's width, nothing sticks out", m and m["l"] == 14 and m["w"] == w - 28 and m["in"] <= 0 and not e, [m, e])
        m, e = run(b, "?staging", "businesswars", ".rhslot", w, TXT + URL); rec(f"L2 [staging, {w}] a row open with a long link stays inside the screen", m and m["l"] >= 14 and m["l"] + m["w"] <= w - 13 and m["in"] <= 0 and not e, [m, e])
    m, e = run(b, "", "rogan", ".rhhero", 375, TXT + URL); m2, _ = run(b, "", "businesswars", ".rhslot", 375, TXT + URL); print("  live row with the link:", m2)
    rec("L3 [live] " + ("fixed too" if LIVE else "unchanged until the go (still too wide)"), m and (m["w"] == 347) == LIVE, m)
    a, _ = run(b, "?staging", "rogan", ".rhhero", 375, TXT * 2); c, _ = run(b, "", "rogan", ".rhhero", 375, TXT * 2); rec("L4 an ordinary description: same size on staging and live", a and a == c, [a, c])
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
