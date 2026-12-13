# layer: e2e
# 14 Dec (Javier): the play bar look and the drag drop line, lost on 13 Dec 12:06, are back (RB14A); later: the bar stays on through home redraws and pause (RB14B)
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
MODE = sys.argv[1] if len(sys.argv) > 1 else "?staging"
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
    rec("B0 no page errors", not errs, errs)
    b.close()
print("%d/%d" % (sum(R), len(R)))
