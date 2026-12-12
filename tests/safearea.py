# layer: e2e
# 7 Dec (Javier, Radio menu broken in the Home Screen app): on the iPhone Home Screen app the top safe area (status bar,
# ~47px) is real; in Chrome it is 0. This check serves the page with that safe area set to 47px and checks both pinned bars:
# Radio's header sits at the very top covering the status bar area, its title below it, at rest and scrolled (it used to
# count the safe area twice and stick lower, with the card showing above it); Watching's bar sticks right under the status bar.
import http.server, socketserver, threading, os, json, time, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAT = 47
PAGE = open(ROOT + "/index.html", encoding="utf-8").read().replace("env(safe-area-inset-top)", f"{SAT}px")
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
def sim(pg): pg.route("**/index.html*", lambda r: r.fulfill(status=200, content_type="text/html", body=PAGE))
H = "(()=>{var sc=document.querySelector('#rdf .rfscroll'),h=sc.querySelector('.rhhdr'),r=h.getBoundingClientRect(),t=h.querySelector('div').getBoundingClientRect();return {st:sc.scrollTop,top:Math.round(r.top),text:Math.round(t.top)}})()"
W = "(()=>{var l=document.querySelector('.nowlbl.nwtl'),g=document.createRange();g.selectNodeContents(l.firstChild);return {y:scrollY,top:Math.round(l.getBoundingClientRect().top),text:Math.round(g.getBoundingClientRect().top)}})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q, lab in (("?staging", "staging"), ("", "live")):
        pg, errs = K.go(b, q, seed=K.SEED, before=sim) if "before" in K.go.__code__.co_varnames else (None, None)
        if pg is None:
            pg = b.new_page(viewport={"width": 390, "height": 500}, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/jellyfin.test/**", lambda r: r.abort())
            pg.route("**/radio.comfypigeon.box.ca/state", K.state_route); pg.route("**/radio.comfypigeon.box.ca/founders.json", lambda r: r.fulfill(status=200, content_type="application/json", body=K.LIST))
            pg.route("**/audio.test/**", K.audio_route); pg.route("**/img.test/**", lambda r: r.fulfill(status=200, content_type="image/png", body=K.PNG)); sim(pg)
            K.ST["s"] = K.RS.merge(K.RS.empty(), K.SEED)
            pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('jf_s', JSON.stringify({srv:'https://jellyfin.test',token:'tok-J',name:'javier'}));")
            pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(2500)
            pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
        a = pg.evaluate(H); pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=300"); pg.wait_for_timeout(400); s = pg.evaluate(H)
        rec(f"S1 [{lab}] Radio: the header starts at the very top (covers the status bar), at rest and scrolled", a["top"] == 0 and s["top"] == 0 and s["st"] > 40, [a, s])  # 13 Dec: staging home is shorter (Tech-Chill rows hidden without their lists), so it scrolls less
        rec(f"S2 [{lab}] Radio: NOW LISTENING sits below the status bar ({SAT}+10px), the same at rest and scrolled", a["text"] == SAT + 10 and s["text"] == SAT + 10, [a, s])
        pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=0"); pg.wait_for_timeout(300)
        hm = pg.evaluate("(()=>{var h=document.querySelector('#rdf .rhhdr'),b=h.querySelector('.rhtv').getBoundingClientRect();return [Math.round(b.top),Math.round(b.bottom),Math.round(h.getBoundingClientRect().bottom),Math.round(document.querySelector('#rdf .rhhero').getBoundingClientRect().top)]})()")
        pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=0;document.querySelector('#rdf .rhcover').click()"); pg.wait_for_timeout(1200)
        F = "(()=>{var sc=document.querySelector('#rdf .rfscroll'),h=sc.querySelector(':scope > header'),r=h.getBoundingClientRect(),b=h.querySelector('.rfback').getBoundingClientRect();return {st:sc.scrollTop,top:Math.round(r.top),back:Math.round(b.top)}})()"
        fa = pg.evaluate(F); pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=600"); pg.wait_for_timeout(400); fs = pg.evaluate(F)
        rec(f"S6 [{lab}] Founders screen: the ‹ back header starts at the very top, at rest and scrolled (it used to stick lower with the Founders card showing above it)", fa["top"] == 0 and fs["top"] == 0 and fs["st"] > 100, [fa, fs])
        rec(f"S7 [{lab}] Founders screen: ‹ back sits below the status bar, the same at rest and scrolled", fa["back"] >= SAT and fa["back"] == fs["back"], [fa, fs])
        pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=0"); pg.wait_for_timeout(300)
        fb = pg.evaluate("(()=>{var h=document.querySelector('#rdf .rfscroll > header'),b=h.querySelector('.rfback').getBoundingClientRect();return [Math.round(b.top),Math.round(b.bottom),Math.round(h.getBoundingClientRect().bottom),Math.round(h.nextElementSibling.getBoundingClientRect().top)]})()")
        rec(f"S8 [{lab}] Founders' ‹ sits on the same line as Radio home's TV button, same header height, card starts where the hero does", fb == hm, [fb, hm])
        pg.evaluate("document.querySelector('#rdf .rfall').click()"); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=1500"); pg.wait_for_timeout(500)
        cx = pg.evaluate("(()=>{var o=document.getElementById('rfbar1'),r=o.getBoundingClientRect(),c=document.querySelector('#rdf .rfchips').getBoundingClientRect(),b=o.querySelector('.rfback').getBoundingClientRect(),top=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return {show:o.classList.contains('show'),bt:Math.round(r.top),bb:Math.round(r.bottom),back:Math.round(b.top),ct:Math.round(c.top),st:document.querySelector('#rdf .rfscroll').scrollTop,backOnTop:!!(top&&o.contains(top))}})()")
        rec(f"S9 [{lab}] Founders scrolled: the one-line bar covers the status bar, its ‹ below it and tappable; Now / All stick right under it (Javier 11:41: they overlapped)", cx["show"] and cx["st"] > 300 and cx["bt"] == 0 and cx["back"] >= SAT and cx["ct"] == cx["bb"] and cx["backOnTop"], cx)
        rec(f"S3 [{lab}] no page errors (Radio)", not errs, errs); pg.close()
        pg = b.new_page(viewport={"width": 390, "height": 600}, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort()); sim(pg)
        L = {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": ["i:doc|1- Business/Company Man"], "Series": ["i:tv|Rick and Morty"], "Movies": [], "Other": []}}
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('proto2', %s);" % json.dumps(json.dumps(L)))
        pg.goto(f"http://127.0.0.1:{K.P}/index.html{q}"); pg.wait_for_timeout(2500)
        cn = pg.evaluate("(()=>{var c=document.querySelector('.conn');if(!c||getComputedStyle(c).display==='none')return null;var b=c.querySelector('button').getBoundingClientRect(),l=document.querySelector('.nowlbl.nwtl').getBoundingClientRect(),e=document.elementFromPoint(b.left+3,b.top+b.height/2);return {cb:Math.round(c.getBoundingClientRect().bottom),lt:Math.round(l.top),onTop:!!(e&&e.closest('.conn'))}})()")
        pg.mouse.wheel(0, 900); pg.wait_for_timeout(500); w = pg.evaluate(W)
        rec(f"S10 [{lab}] signed out of Trakt, at the top: the Trakt line shows in full, not under the pinned bar (Javier 12:41)", cn is None or cn == "scrolled" or (cn["cb"] <= cn["lt"] and cn["onTop"]), cn)
        rec(f"S4 [{lab}] Watching: scrolled, the bar sticks right under the status bar ({SAT}px), never under it", w["y"] > 300 and w["top"] == SAT and w["text"] > SAT, w)
        rec(f"S5 [{lab}] no page errors (Watching)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
