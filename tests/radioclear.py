# layer: e2e
# Radio Now box, Clear (staging 21 Dec, Javier, mockup "Clear Now Listening" v1.3): Clear sits at the top by the count, works any time,
# always asks first; episodes go back to All (played marks and places kept), Backlog stays as is; an empty box says "Add an episode".
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
LIVE = "CL21 = true" in open(os.path.join(K.ROOT, "index.html")).read()  # after the go, live has it too
R = []; T0 = time.time()
def rec(n, ok, d=""): ok = bool(ok); R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
A, B, C, D = (K.STAR[i][0] for i in range(4)); on = {"on": True, "at": 5}
ST = "(()=>{var q=s=>[...document.querySelectorAll('#rdf .rfrow[data-where='+s+']')].map(r=>r.dataset.id),p=document.getElementById('rfclr');return {now:q('now'),back:q('back'),pop:p?p.textContent:null,btn:!!document.querySelector('#rdf .rfclrb'),box:(document.getElementById('rfnowbox')||{textContent:''}).textContent}})()"
def tap(pg, s): pg.locator(s).first.click(); pg.wait_for_timeout(300)
def founders(pg): pg.evaluate("document.querySelector('#rdf .rhslot[data-show=founders],#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [A, B], "back": [C], "at": 5}, "played": {A: on, B: on}}, top="founders"); founders(pg)
    g = pg.evaluate("(()=>{var c=document.getElementById('rfcount').getBoundingClientRect(),k=document.querySelector('.rfclrb').getBoundingClientRect(),x=document.getElementById('rfnowbox').getBoundingClientRect();return [k.left>=c.right,Math.abs(k.top+k.height/2-c.top-c.height/2)<=1.5,k.right<=x.right,document.querySelector('#rdf .rfscroll').scrollWidth<=390]})()")
    rec("C1 [staging] Clear sits right of the count, on the same line, inside the box", all(g), g)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "1.png")
    tap(pg, "#rdf .rfclrb"); s = pg.evaluate(ST)
    rec("C2 [staging] all played: it still asks first, nothing moves yet", s["pop"] and "All 2 episodes are played. They go back to All." in s["pop"] and s["now"] == [A, B], s)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "2.png")
    tap(pg, "#rfclr .no"); s = pg.evaluate(ST); rec("C3 [staging] Cancel keeps everything", s["now"] == [A, B] and s["pop"] is None, s)
    tap(pg, "#rdf .rfclrb"); pg.keyboard.press("Escape"); pg.wait_for_timeout(200); s = pg.evaluate(ST); rec("C4 [staging] Esc closes it and keeps everything, Radio stays open", s["now"] == [A, B] and s["pop"] is None and pg.evaluate("!document.getElementById('rdf').hidden"), s)
    tap(pg, "#rdf .rfclrb"); tap(pg, "#rfclr .y"); s = pg.evaluate(ST)
    rec("C5 [staging] Clear: Now is empty and says Add an episode, no Clear button, Backlog the same", s["now"] == [] and s["back"] == [C] and "Add an episode" in s["box"] and "Drag 3" not in s["box"] and not s["btn"], s)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"] + "3.png")
    pg.wait_for_timeout(2500); W = K.ST["s"]
    rec("C6 [staging] saved on Whatbox; played marks kept", W["lists"]["now"] == [] and W["lists"]["back"] == [C] and W["played"][A]["on"] and W["played"][B]["on"], W["lists"])
    tap(pg, "#rdf .rfall"); rec("C7 [staging] the episodes are in All, played, no longer 'in Now'", pg.evaluate("(()=>{var r=document.querySelector('#rffeed .rfrow[data-id=\"%s\"]');return r.classList.contains('rfpl')&&!/in Now/.test(r.textContent)&&!!r.querySelector('.rfq')})()" % A))
    rec("C8 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "?staging", seed={"sl": {"lenny": {"now": ["lenny-0", "lenny-1", "lenny-2"], "back": [], "at": 5}}, "lists": {"now": [A], "back": [C], "at": 5}, "played": {"lenny-0": on}, "p": {"lenny-1": {"t": 20, "at": 6}}}, top="lenny"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('#rdf .rhcover[data-show=lenny]').click()"); pg.wait_for_timeout(400)
    pg.locator("#rdf .rfrow[data-id='lenny-1'] .rfplay").click(); pg.wait_for_timeout(2000)
    tap(pg, "#rdf .rfclrb"); s = pg.evaluate(ST); rec("C9 [staging] not all played: the popup says how many aren't finished", s["pop"] and "2 of 3 episodes aren\u2019t finished. They go back to All and keep your place." in s["pop"], s)
    tap(pg, "#rfclr .y"); pg.wait_for_timeout(2500); s = pg.evaluate(ST); W = K.ST["s"]
    rec("C10 [staging] another show: its own Now is cleared, Founders' lists untouched, the one playing stops and keeps its place", s["now"] == [] and W["sl"]["lenny"]["now"] == [] and W["lists"]["now"] == [A] and W["lists"]["back"] == [C] and W["p"]["lenny-1"]["t"] >= 5 and not W["played"].get("lenny-1", {}).get("on") and pg.evaluate("document.getElementById('radioAudio').paused"), [s, W["sl"], W["p"]])
    rec("C11 [staging] no page errors", not errs, errs); pg.close()
    pg, errs = K.go(b, "?staging", seed={"lists": {"now": [A], "back": [], "at": 5}}, top="founders"); founders(pg); tap(pg, "#rdf .rfclrb"); s = pg.evaluate(ST)
    rec("C12 [staging] one unfinished episode: the popup speaks of one", s["pop"] and "This episode isn\u2019t finished. It goes back to All and keeps your place." in s["pop"], s); pg.close()
    pg, errs = K.go(b, "", seed={"lists": {"now": [A], "back": [], "at": 5}}, top="founders"); founders(pg); s = pg.evaluate(ST)
    rec("C13 [live] " + ("live has Clear too" if LIVE else "live unchanged: no Clear until the go"), s["btn"] == LIVE and s["now"] == [A], s); pg.close()
print(f"{sum(R)} of {len(R)} passed in {round(time.time()-T0)} s"); sys.exit(0 if all(R) else 1)
