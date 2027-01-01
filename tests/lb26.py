# layer: e2e
# Books, first test (staging 26 Dec): the three dots on Watching (hold, slide, let go; or tap, tap) open Radio or Library; Library has Reading, Up Next and Read.
# Live keeps its Radio button and has none of it; Chrissi has none of it.
import os, sys, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
K.OLDBOOK = True  # Rules of Flow in Reading, see the kit
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
OPEN = "(id=>{var o=document.getElementById(id);return !!o&&!o.hidden})"
def home(b, q="?staging", day=None):
    pg, errs = K.go(b, q, seed=K.SEED); (day and pg.clock.set_fixed_time(day)); pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(300); return pg, errs
def dots(pg, sel=".nowlbl .rdc"): x = pg.locator(sel).bounding_box(); return x["x"] + x["width"] / 2, x["y"] + x["height"] / 2
def slide(pg, to, sel=".nowlbl .rdc"):
    x, y = dots(pg, sel); pg.mouse.move(x, y); pg.mouse.down(); m = pg.locator("#lbm [data-go=%s]" % to).bounding_box()
    pg.mouse.move(m["x"] + 60, m["y"] + 24, steps=5); on = pg.evaluate("[...document.querySelectorAll('#lbm .on')].map(b=>b.dataset.go).join()"); pg.mouse.up(); pg.wait_for_timeout(300); return on
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg, errs = home(b); pg.evaluate("window.scrollTo(0,40)"); y0 = pg.evaluate("window.scrollY")
    on = slide(pg, "lib"); rec("L1 hold, slide to Library, let go: it lights up and Library opens", on == "lib" and pg.evaluate(OPEN + "('lbf')") and pg.locator("#lbm").count() == 0, on)
    BARS = "['i','i.a','i.d'].map(q=>document.querySelectorAll('#lbf .lbbar '+q).length)"
    t = pg.locator("#lbf .lbs").inner_text(); g = pg.evaluate(BARS)
    a = pg.evaluate("(()=>{var a=document.querySelector('#lbf .lbc a');return [a.textContent,a.href,a.target]})()")
    rec("L2 Reading: Rules of Flow, about 2½ hours left, 5/27 with the second goal marked, 45 points, points chip, Explore opens its cheatbook", "NOW READING" in t.upper() and "Rules of Flow" in t and "About 2½ hours left" in t and "5/27" in t and "\U0001F4A5 45" in t and "Finish" not in t and g == [6, 1, 1] and a == ["Explore Chapters 1 to 5", "https://claude.ai/artifact/VjsjnzfUVwUN2WjDRZqVSa", "_blank"], [t, g, a])
    P = "(()=>{var p=document.getElementById('lbgp');if(!p)return null;var r=p.getBoundingClientRect();return [p.innerText.replace(/\\n+/g,'|'),r.left>=0&&r.right<=innerWidth&&r.top>=0,r.bottom<=document.querySelector('#lbf .lbg').getBoundingClientRect().top]})()"
    rec("L3 the covers load", pg.evaluate("[...document.querySelectorAll('#lbf img')].every(i=>i.complete&&i.naturalWidth>100)"))
    pg.close(); pg, errs = home(b, day="2026-12-27T15:00:00"); pg.evaluate("window.scrollTo(0,40)"); y0 = pg.evaluate("window.scrollY"); slide(pg, "lib")
    pg.locator("#lbf .lbg").click(); one = pg.evaluate(P); pg.locator("#lbf .lbg").click(); two = pg.evaluate(P); pg.locator("#lbf .lbg").click(); pg.mouse.click(200, 600); three = pg.evaluate(P)
    rec("L24 the gift: a tap says the total by the last fast day and the total after it, inside the screen, above it; the next tap or a tap elsewhere closes it", one == ["+45 \U0001F4A5 by 29 Dec|+30 \U0001F4A5 after", True, True] and two is None and three is None, [one, two, three])
    pg.locator("#lbf nav [data-tab=next]").click(); pg.wait_for_timeout(300); t = pg.locator("#lbf .lbs").inner_text(); g = pg.evaluate(BARS); a = pg.evaluate("(()=>{var a=document.querySelector('#lbf .lbr a');return [a.textContent,a.href,a.target,document.querySelector('#lbf img').naturalWidth>100]})()")
    rec("L23 Up Next: Critical Chain Project Management, 0/11, its Chapter 1 guide, no points chip", t.upper().startswith("UP NEXT") and "Critical Chain Project Management" in t and "0/11" in t and "\U0001F4A5" not in t and g == [11, 0, 0] and a == ["Explore Chapter 1", "https://claude.ai/artifact/ADWFg7JMX6FcNcSsxSf8fG", "_blank", True], [t, g, a])
    pg.locator("#lbf nav [data-tab=read]").click(); t = pg.locator("#lbf .lbs").inner_text(); im = pg.locator("#lbf img"); pg.wait_for_timeout(300)
    rec("L4 Read: Critical Chain, 25/25, all pieces filled", "Critical Chain" in t and "25/25" in t and pg.locator("#lbf .lbbar i.d").count() == 25 and pg.evaluate("document.querySelector('#lbf img').naturalWidth>100"), t)
    names = None; x, y = dots(pg, "#lbf .lbx"); pg.mouse.click(x, y); names = pg.locator("#lbm button").all_inner_texts()
    rec("L5 in Library a tap keeps the menu open, with Watching and Radio", names == ["Watching", "Radio"], names)
    pg.locator("#lbm [data-go=watch]").click(); pg.wait_for_timeout(200)
    rec("L6 Watching: Library closes and the page is where it was, not frozen", not pg.evaluate(OPEN + "('lbf')") and pg.evaluate("window.scrollY") == y0 and not pg.evaluate("document.body.classList.contains('rflock')"), [y0, pg.evaluate("window.scrollY")])
    x, y = dots(pg); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(60, 600, steps=4); pg.mouse.up()
    rec("L7 let go anywhere else: the menu closes, nothing opens", pg.locator("#lbm").count() == 0 and not pg.evaluate(OPEN + "('lbf')") and not pg.evaluate(OPEN + "('rdf')"))
    slide(pg, "lib"); slide(pg, "radio", "#lbf .lbx"); pg.wait_for_timeout(800)
    rec("L8 from Library to Radio: Radio home opens, Library is gone, the page behind stays frozen", pg.evaluate(OPEN + "('rdf')") and not pg.evaluate(OPEN + "('lbf')") and "NOW LISTENING" in pg.locator("#rdf").inner_text().upper() and pg.evaluate("document.body.classList.contains('rflock')"))
    x, y = dots(pg, "#rdf .rhtv"); pg.mouse.click(x, y); names = pg.locator("#lbm button").all_inner_texts()
    rec("L17 Radio has the dots too: a tap shows Watching and Library", names == ["Watching", "Library"], names)
    pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(400)
    rec("L18 from Radio to Library: Library opens, Radio is gone, the page behind stays frozen", pg.evaluate(OPEN + "('lbf')") and not pg.evaluate(OPEN + "('rdf')") and pg.evaluate("document.body.classList.contains('rflock')"))
    slide(pg, "radio", "#lbf .lbx"); pg.wait_for_timeout(600); on = slide(pg, "watch", "#rdf .rhtv")
    rec("L9 Radio, slide to Watching: back on Watching, not frozen", on == "watch" and not pg.evaluate(OPEN + "('rdf')") and not pg.evaluate(OPEN + "('lbf')") and not pg.evaluate("document.body.classList.contains('rflock')"), on)
    slide(pg, "radio"); pg.wait_for_timeout(500); pg.locator("#rdf .rhhero:not(.off) .rhplay").click(); pg.wait_for_timeout(1500); slide(pg, "lib", "#rdf .rhtv")
    rec("L19 an episode keeps playing when I go from Radio to Library", pg.evaluate(OPEN + "('lbf')") and not pg.evaluate("document.getElementById('radioAudio').paused"))
    slide(pg, "watch", "#lbf .lbx"); pg.evaluate("document.getElementById('radioAudio').pause()")
    on = slide(pg, "radio"); rec("L10 slide to Radio opens Radio", on == "radio" and pg.evaluate(OPEN + "('rdf')"), on)
    w = pg.evaluate("document.documentElement.scrollWidth"); rec("L11 nothing wider than the phone, no page errors", w <= 390 and not errs, [w, errs]); pg.close()
    for day, want in (("2026-12-27T00:30:00", True), ("2026-12-29T23:30:00", True), ("2026-12-30T00:30:00", False)):
        pg, errs = home(b, day=day); slide(pg, "lib"); d = pg.evaluate("document.querySelector('#lbf .lbg').dataset.b+'|'+document.querySelector('#lbf .lbg').dataset.f")
        rec("L16 the 3-day rule on %s: %s" % (day[:10], "+45 by 29 Dec, +30 after" if want else "only +30"), d == ("+45 \U0001F4A5 by 29 Dec|+30 \U0001F4A5 after" if want else "+30 \U0001F4A5|") and not errs, d); pg.close()
    # a real finger: touch events, not the mouse
    cx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    class B:  # the kit opens pages from a browser; this one opens them from a touch context
        def new_page(s, **k): return cx.new_page()
    pg, errs = home(B()); cdp = cx.new_cdp_session(pg); x, y = dots(pg); T = lambda ty, *a: cdp.send("Input.dispatchTouchEvent", {"type": ty, "touchPoints": [{"x": a[0], "y": a[1]}] if a else []})
    pg.evaluate("window.__ts=null;document.addEventListener('touchstart',e=>{window.__ts=e.defaultPrevented},{once:true});var r=document.createRange();r.selectNodeContents(document.querySelector('.nowlbl'));getSelection().addRange(r)")
    T("touchStart", x, y); pg.wait_for_timeout(700); sel = pg.evaluate("[window.__ts,getSelection().toString(),getComputedStyle(document.querySelector('.nowlbl')).userSelect,getComputedStyle(document.querySelector('#lbm span')).userSelect]")
    rec("L21 holding the dots selects no text (iPhone, 26 Dec)", sel == [True, "", "none", "none"], sel); m = pg.locator("#lbm [data-go=lib]").bounding_box()
    for k in range(1, 6): T("touchMove", x + (m["x"] + 60 - x) * k / 5, y + (m["y"] + 30 - y) * k / 5)
    on = pg.evaluate("[...document.querySelectorAll('#lbm .on')].map(b=>b.dataset.go).join()"); T("touchEnd"); pg.wait_for_timeout(400)
    rec("L12 with a finger: hold, slide, let go opens Library", on == "lib" and pg.evaluate(OPEN + "('lbf')"), on)
    rec("L22 text on the page can be selected again afterwards, not in Library", pg.evaluate("[document.documentElement.classList.contains('lbn'),getComputedStyle(document.querySelector('#lbf h2')).userSelect]") == [False, "none"])
    x, y = dots(pg, "#lbf .lbx"); pg.touchscreen.tap(x, y); pg.wait_for_timeout(500); n = pg.locator("#lbm").count(); m = pg.locator("#lbm [data-go=watch]").bounding_box() if n else {"x": 0, "y": 0}; pg.touchscreen.tap(m["x"] + 60, m["y"] + 30); pg.wait_for_timeout(500)
    rec("L13 with a finger: tap, then tap Watching", n == 1 and not pg.evaluate(OPEN + "('lbf')") and not pg.evaluate(OPEN + "('rdf')") and pg.locator("#lbm").count() == 0 and not errs, [n, errs]); cx.close()
    pg, errs = home(b, ""); lab = pg.evaluate("document.querySelector('.nowlbl .rdc').getAttribute('aria-label')")  # live since 26 Dec (Javier's go 21:54)
    pg.locator(".nowlbl .rdc").click(); pg.wait_for_timeout(500); n = pg.locator("#lbm").count(); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(500); lib = pg.evaluate(OPEN + "('lbf')")
    rec("L14 live: the dots open the menu, Library opens", lab == "More places" and n == 1 and lib and not errs, [lab, n, lib, errs])
    pg.locator("#lbf .lbx").click(); pg.wait_for_timeout(500); pg.locator("#lbm [data-go=radio]").click(); pg.wait_for_timeout(800); rad = pg.evaluate(OPEN + "('rdf')")
    rec("L20 live: the same menu opens Radio", rad and not pg.evaluate(OPEN + "('lbf')") and not errs, [rad, errs]); pg.close()
    SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")).read(); NEW = re.sub(r"var BUILT = '[^']+'", "var BUILT = '2099-01-01 00:00'", SRC, count=1)
    TAB = "(()=>{var o=document.getElementById('lbf'),c=o&&!o.hidden&&o.querySelector('nav [aria-current]');return c?c.dataset.tab:null})()"
    PILL = "(()=>{var b=document.getElementById('newver');if(!b)return null;var r=b.getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [e===b,r.bottom<=document.querySelector('#lbf nav').getBoundingClientRect().top,b.textContent]})()"
    pg, errs = home(b); slide(pg, "lib"); pg.locator("#lbf nav [data-tab=next]").click()
    pg.route("**/index.html?nv=*", lambda r: r.fulfill(status=200, content_type="text/html", body=NEW)); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1500); t = pg.evaluate(PILL)
    if os.environ.get("SHOT"): pg.screenshot(path=os.environ["SHOT"])
    rec("L25 a newer build shows the New version pill on top of Library, above its tabs", t and t[0] and t[1] and "tap to reload" in t[2], t)
    pg.unroute("**/index.html?nv=*"); pg.locator("#newver").click(); pg.wait_for_timeout(3500)
    rec("L26 tapping it reloads and comes back to the same page of Library", pg.evaluate(TAB) == "next" and not pg.evaluate(OPEN + "('rdf')") and pg.evaluate("document.body.classList.contains('rflock')"), pg.evaluate(TAB))
    slide(pg, "watch", "#lbf .lbx"); pg.reload(); pg.wait_for_timeout(3500)
    rec("L27 back on Watching, a refresh stays on Watching, with no page errors", not pg.evaluate(OPEN + "('lbf')") and not pg.evaluate(OPEN + "('rdf')") and not errs, errs)
    slide(pg, "lib"); slide(pg, "radio", "#lbf .lbx"); pg.wait_for_timeout(600); pg.reload(); pg.wait_for_timeout(3500)
    rec("L28 from Library to Radio, a refresh stays on Radio", pg.evaluate(OPEN + "('rdf')") and not pg.evaluate(OPEN + "('lbf')")); pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 844}); pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("http://127.0.0.1:%d/" % K.P) else r.abort()); pg.add_init_script("localStorage.setItem('ff-profile','chrissi')"); pg.goto("http://127.0.0.1:%d/index.html" % K.P); pg.wait_for_timeout(2500)
    rec("L15 Chrissi on live: no dots, no Library", pg.locator(".rdc, .lbd").count() == 0 and pg.evaluate("window.FFProfile") == "chrissi"); pg.close(); b.close()
print("%d/%d in %.0fs" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
