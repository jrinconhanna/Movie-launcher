# layer: e2e
# Radio (staging 21 Dec, Javier): playing an episode that isn't in Now puts it at the top of its show's Now and keeps playing; from Backlog it
# leaves Backlog; one already in Now stays in its place; Radio home still has it after reopening. Live unchanged until the go.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "PN21 = true" in open(os.path.join(K.ROOT, "index.html")).read()
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
A, B, C, D = (K.STAR[i][0] for i in range(4))
def show(pg, s, all_=False):
    pg.evaluate("s=>(document.querySelector(`#rdf .rhslot[data-show=${s}]`)||document.querySelector(`#rdf .rhcover[data-show=${s}]`)).click()", s); pg.wait_for_timeout(400)
    if all_: pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(300)
def play(pg, i, w=2500): pg.locator(f"#rdf .rfrow[data-id='{i}'] .rfplay").first.click(); pg.wait_for_timeout(w)
PL = "!document.getElementById('radioAudio').paused"
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [A, B], "back": [C, D], "at": 5}, "sl": {"rogan": {"now": ["rogan-0"], "back": [], "at": 5}}}, empty=True)
    show(pg, "rogan", True); play(pg, "rogan-1"); L = K.ST["s"]["sl"]["rogan"]
    rec("P1 [staging] played from All: top of Now, saved, the other one kept under it, still playing", L["now"] == ["rogan-1", "rogan-0"] and pg.evaluate(PL), L)
    pg.wait_for_timeout(3500); pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("(()=>{var o=document.getElementById('rdf');if(!o||o.hidden)document.querySelector('.nowlbl .rdc').click()})()"); pg.wait_for_timeout(2000)
    h = pg.evaluate("[(document.querySelector('#rdf .rhhero:not(.off) h1')||{}).textContent,(document.querySelector('#rfbar .rfbt')||{}).textContent,document.getElementById('rfbar').hidden]")
    rec("P2 [staging] app reopened: Radio home and the play bar still have it", h[0].endswith("episode 2") and h[1].endswith("episode 2") and not h[2], h)
    show(pg, "founders"); play(pg, C); L = K.ST["s"]["lists"]
    rec("P3 [staging] played from Backlog: moves to the top of Now, still playing", L["now"] == [C, A, B] and L["back"] == [D] and pg.evaluate(PL), L)
    play(pg, B); L = K.ST["s"]["lists"]; rec("P4 [staging] one already in Now stays in its place, still playing", L["now"] == [C, A, B] and pg.evaluate(PL), L)
    K.ST["s"]["lists"] = {"now": [A], "back": [], "at": int(time.time() * 1000)}; play(pg, D); L = K.ST["s"]["lists"]
    rec("P5 [staging] the other device cleared Now meanwhile: its lists are kept, only this one is added", L["now"] == [D, A] and L["back"] == [], L)
    rec("P6 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "", seed={"lists": {"now": [A], "back": [C], "at": 5}}); show(pg, "founders"); play(pg, C); L = K.ST["s"]["lists"]
    rec("P7 [live] " + ("live does it too" if LIVE else "live unchanged: playing moves nothing"), (L["now"], L["back"]) == (([C, A], []) if LIVE else ([A], [C])), L); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
