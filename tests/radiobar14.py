# layer: e2e
# 14 Dec (Javier): the play bar look and the drag drop line, lost on 13 Dec 12:06, are back (RB14A); later: the bar stays on through home redraws and pause (RB14B)
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
MODE = sys.argv[1] if len(sys.argv) > 1 else ""  # live since 14 Dec 00:38; pass ?staging to check staging
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = K.go(b, MODE, seed=K.SEED)
    pg.wait_for_timeout(800)
    s = pg.evaluate("""(()=>{var b=document.getElementById('rfbar'),c=getComputedStyle(b),pp=b.querySelector('.rfpp').getBoundingClientRect(),t=b.querySelector('.rfbt').getBoundingClientRect(),
      l=document.getElementById('rfline'),lc=l?getComputedStyle(l):null;return {hid:b.hidden,disp:c.display,bg:c.backgroundColor,bt:c.borderTopColor,pl:c.paddingLeft,side:t.left>=pp.right,mid:Math.abs((pp.top+pp.bottom)/2-(t.top+t.bottom)/2)<14,
      line:lc?[lc.position,lc.backgroundColor,lc.zIndex]:null}})()""")
    rec("B1 bar shows on Radio home", not s["hid"], s)
    rec("B2 bar is a flex row: dark #161618, top border #262628, 14px sides", s["disp"] == "flex" and s["bg"] == "rgb(22, 22, 24)" and s["bt"] == "rgb(38, 38, 40)" and s["pl"] == "14px", s)
    rec("B3 play button and title side by side, centred", s["side"] and s["mid"], s)
    rec("B4 drag drop line styled amber, fixed, above the page", s["line"] == ["fixed", "rgb(242, 178, 51)", "830"], s["line"])
    pg.evaluate("document.querySelector('#rdf .rhplay').click()"); pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('#rdf .rhplay').click()"); pg.wait_for_timeout(300)
    seen = pg.evaluate("""new Promise(r=>{var b=document.getElementById('rfbar'),hid=0,t0=Date.now();(function f(){if(b.hidden)hid++;if(Date.now()-t0<2000)requestAnimationFrame(f);else r({hid:hid,now:b.hidden,paused:document.getElementById('radioAudio').paused})})();})""")
    rec("B5 after Pause the bar stays on (no frame hidden for 2 s)", seen["paused"] and seen["hid"] == 0 and not seen["now"], seen)
    flick = pg.evaluate("""new Promise(r=>{var b=document.getElementById('rfbar'),hid=false,mo=new MutationObserver(()=>{if(b.hidden)hid=true});mo.observe(b,{attributes:true,attributeFilter:['hidden']});window.__radioFounders&&document.getElementById('radioAudio').dispatchEvent(new Event('pause'));setTimeout(()=>{mo.disconnect();r({hid:hid,now:b.hidden})},800)})""")
    rec("B6 a home redraw (as on each 15 s save) never hides the bar, not even for a frame", not flick["hid"] and not flick["now"], flick)
    rec("B0 no page errors", not errs, errs)
    b.close()
print("%d/%d" % (sum(R), len(R)))
