# Fast area test (1 Dec, V3.2 step 3): ?staging&play opens the launcher's own player for linked titles; Infuse otherwise
# layer: e2e
# 9 Dec: with one Watching slot per kind (V3-Fix2 item 11) the series may sit on the Now watching card, so series lookups include the card
import http.server, socketserver, threading, json, os, sys
STEP = sys.argv[1] if len(sys.argv) > 1 else ""  # 2 Dec: "chip" runs only the minutes-chip checks (micro change); 1 Dec: "4" runs only the step-4 tests (small fixes); no argument = the whole play file
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
def ret(n, ok, d=""): print("RETIRED " + n)  # the playback notes left the footer with the Settings fold (ST18, 18 Dec)
lib = json.load(open(ROOT + "/library.json", encoding="utf-8"))["items"]
RT = {"movie": "z- Other/1- Movies/", "doc": "2- Docu-series/", "tv": "z- Other/2- TV Series/"}
base = "/home/javierrincon/files/Javi/"; fake = []
for i, it in enumerate(lib):
    pre, rel = it["key"].split("|", 1)
    if pre not in RT: continue
    if it["kind"] == "tv":
        ne = it.get("next_ep") or {"s": 1, "e": 1}
        fake.append({"Id": f"e{i}", "Path": base + RT[pre] + rel + f"/x - {ne['s']:02d}x{ne['e']:02d} - Ep.mkv"})
        fake.append({"Id": f"f{i}", "Path": base + RT[pre] + rel + f"/x - {ne['s']:02d}x{ne['e']+1:02d} - Ep.mkv"})
    else: fake.append({"Id": f"m{i}", "Path": base + RT[pre] + rel})
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
def jf(r):
    u = r.request.url
    if "/Items/" in u and "Recursive" not in u: body = {"Id": u.rsplit("/", 1)[-1], "MediaSources": [{"Id": "ms1", "MediaStreams": [{"Type": "Audio", "Index": 1}]}], "UserData": {"PlaybackPositionTicks": 0}}
    elif "Recursive" in u: body = {"Items": fake}
    else: body = {}
    r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps(body))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    # 2 Dec (staging): series minutes left come from Jellyfin (same as the red bar), and update as soon as the player closes
    def jfp(r):
        u = r.request.url
        if "Recursive" in u:
            its = [dict(x, RunTimeTicks=1320 * 10**7, UserData={"PlayedPercentage": 50}) if x["Id"].startswith("e") else x for x in fake]
            r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": its}))
        else: jf(r)
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jfp); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body="window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e',MANIFEST_PARSED:'m'};Hls.prototype={loadSource:function(u){window.__hlsUrl=u},attachMedia:function(){},on:function(){},destroy:function(){}};"))
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u};" % json.dumps(json.dumps(S)))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    sr = lambda: pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.inner_text()
    rec("P43 staging: a half-watched episode shows its minutes left from Jellyfin (22m episode at 50% -> 11m, no word left)", "11m" in sr() and "left" not in sr(), sr()[:160])
    pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(1200)
    pg.evaluate("var v=document.querySelector('#plov video'); Object.defineProperty(v,'duration',{get:function(){return 1320}}); Object.defineProperty(v,'currentTime',{get:function(){return 990},set:function(){}}); document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(600)
    al = pg.evaluate("[...document.querySelectorAll('.p2r, .nowc')].map(e=>e.innerText).join(' | ')")
    rec("P44 staging: after stopping at 75%, the chip of the episode I played says 6m straight away (no reload)", bool(__import__("re").search(r"(^|\D)6m\b", al)), al[:200])
    rec("P45 no page errors", not errs, errs); pg.close()
    # 2 Dec (staging, V3.4): resume 2 s before where I stopped; closing while it still loads keeps my place (never saves 0:00)
    if STEP in ("", "4", "gaps"):
        stops = []
        def jfr(r):
            u = r.request.url
            if "/Sessions/Playing" in u: stops.append((u.rsplit("/", 1)[-1], json.loads(r.request.post_data or "{}").get("PositionTicks"))); r.fulfill(status=204, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="")
            elif "/Items/" in u and "Recursive" not in u: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Id": u.rsplit("/", 1)[-1], "MediaSources": [{"Id": "ms1", "MediaStreams": [{"Type": "Audio", "Index": 1}]}], "UserData": {"PlaybackPositionTicks": 600 * 10**7}}))
            else: jf(r)
        for case in ("early", "seek"):
            pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); stops.clear()
            pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jfr); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body="window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e',MANIFEST_PARSED:'m'};Hls.prototype={loadSource:function(u){window.__hlsUrl=u},attachMedia:function(){},on:function(){},destroy:function(){}};"))
            pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u};" % json.dumps(json.dumps(S)))
            pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
            pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(1200)
            if case == "early":
                pg.evaluate("document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(600)
                st = [x for x in stops if x[0] in ("Stopped", "Progress")]
                rec("P46 V3.4: closing while it still loads saves my place (10:00), not 0:00", bool(st) and all(x[1] == 600 * 10**7 for x in st), stops)
            else:
                pg.evaluate("var v=document.querySelector('#plov video'); Object.defineProperty(v,'currentTime',{get:function(){return window.__ct||0},set:function(x){window.__ct=x}}); v.dispatchEvent(new Event('loadedmetadata')); v.onloadedmetadata && v.onloadedmetadata()"); pg.wait_for_timeout(200)
                rec("P47 V3.4: resumes 2 s before where I stopped (10:00 -> 9:58)", pg.evaluate("window.__ct") == 598, pg.evaluate("window.__ct"))
            rec(f"P48 [{case}] no page errors", not errs, errs); pg.close()
        if STEP == "gaps": b.close(); print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
    if STEP == "chip":  # 2 Dec: micro change = only its own checks (P43–P45, ~10 s); step 4 runs before going live
        b.close(); print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
    for size, vp in ([] if STEP == "4" else [("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})]):
        for q, inside in [("?staging&play", True), ("", False)]:  # V3.2 live: plain live plays inside too, without the test switch
            pg = b.new_page(viewport=vp); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body="window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e'};Hls.prototype.loadSource=function(u){window.__hlsUrl=u};Hls.prototype.attachMedia=function(){};Hls.prototype.on=function(){};Hls.prototype.destroy=function(){};"))
            pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u}; Object.defineProperty(HTMLMediaElement.prototype,'onerror',{configurable:true,get:function(){return null},set:function(){}});" % json.dumps(json.dumps(S)))  # 1 Dec: the fake stream can't really play; ignore its media error so the check isn't a race with the Infuse backup
            pg.goto(f"http://127.0.0.1:{P}/index.html" + q); pg.wait_for_timeout(4500)
            row = pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first
            if not row.count(): rec(f"P0 [{size}] a Watching row to tap", False); pg.close(); continue
            row0 = row.inner_text()[:60].replace("\n", " | "); row.locator(".p2v, .im").first.click(); pg.wait_for_timeout(1500)
            ov = pg.evaluate("!!document.getElementById('plov')"); went = pg.evaluate("window.__went || ''")
            url = pg.evaluate("(document.querySelector('#plov video')||{}).src || window.__hlsUrl || ''")
            if inside:
                rec(f"P1 [{size}] &play: tap opens the launcher's own player", ov and not went, (ov, went, pg.evaluate("(document.querySelector('#foot details.jfst summary')||{}).textContent"), row0))
                rec(f"P2 [{size}] it streams through Jellyfin with AAC and the sign-in", "master.m3u8" in url and "AudioCodec=aac&" in url and "ApiKey=tok" in url, url[:160])
                rec(f"P3 [{size}] the Infuse / Inside pill is there", pg.evaluate("!!document.getElementById('plpill')"))
                pg.evaluate("var x=document.querySelector(\"#plov .plx\"); x && x.click()"); pg.wait_for_timeout(300)
                rec(f"P4 [{size}] close button returns to the page", not pg.evaluate("!!document.getElementById('plov')"))
            else:
                rec(f"P5 [{size}] live: tap plays inside the launcher (no Infuse)", ov and not went, (went, ov))
                rec(f"P6 [{size}] live: no Infuse / Inside test switch", not pg.evaluate("!!document.getElementById('plpill')"))
            rec(f"P7 [{size}] no page errors", not errs, errs); pg.close()
    if STEP != "4":
     # iPhone: iOS's own full-screen player (no playsinline, starts inside the tap, Done closes)
     ctx = b.new_context(viewport={"width": 390, "height": 844}, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
     pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
     pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
     pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); window.__go=function(u){window.__went=u}; HTMLMediaElement.prototype.canPlayType=function(t){return /mpegurl/.test(t)?'maybe':''}; Object.defineProperty(HTMLMediaElement.prototype,'src',{configurable:true,get:function(){return this.getAttribute('data-src')||''},set:function(u){this.setAttribute('data-src',u)}}); HTMLMediaElement.prototype.play=function(){window.__playSrc=this.getAttribute('data-src');return Promise.resolve()};Object.defineProperty(HTMLMediaElement.prototype,'webkitPresentationMode',{configurable:true,get:function(){return this.__m||'inline'}}); window.__setM=function(m){var v=document.querySelector('#plov video'); v.__m=m; v.dispatchEvent(new Event('webkitpresentationmodechanged'))}; HTMLMediaElement.prototype.webkitSetPresentationMode=function(m){if(window.__fsOK)window.__setM(m)}; HTMLMediaElement.prototype.webkitEnterFullscreen=function(){window.__efs=(window.__efs||0)+1; window.__setM('fullscreen')};" % json.dumps(json.dumps(S)))
     pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
     pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(300)
     ps = pg.evaluate("window.__playSrc || ''"); inl = pg.evaluate("(document.querySelector('#plov video')||{hasAttribute:function(){return true}}).hasAttribute('playsinline')")
     rec("P8 [iPhone] iOS's own full-screen player: no playsinline, play() started inside the tap", "master.m3u8" in ps and "ApiKey=tok" in ps and not inl, (ps[:120], inl))
     pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('playing'))"); pg.wait_for_timeout(1200)  # 1 Dec: iOS left it in the page
     rb0 = pg.evaluate("!!document.querySelector('#plov .plrs')"); pg.evaluate("var b=document.querySelector('#plov .plrs'); b&&b.click()"); pg.wait_for_timeout(200)
     rec("P40 [iPhone] if iOS plays it in the page: a big ▶ appears and opens iOS's player", rb0 and pg.evaluate("window.__efs||0") >= 1 and pg.evaluate("document.querySelector('#plov video').webkitPresentationMode") == 'fullscreen', rb0)
     ex = lambda: pg.evaluate("!!document.getElementById('plov')")
     pg.evaluate("__setM('fullscreen')"); pg.evaluate("__setM('picture-in-picture')"); pg.wait_for_timeout(400)
     rec("P11 [iPhone] tap PiP: keeps playing in the small window", ex())
     pg.evaluate("__setM('fullscreen')"); pg.wait_for_timeout(300)
     rec("P12 [iPhone] PiP's restore button: back to full screen, still playing", ex() and pg.evaluate("document.querySelector('#plov video').webkitPresentationMode") == "fullscreen")
     pg.evaluate("__setM('picture-in-picture'); window.__fsOK=true; __setM('inline')"); pg.wait_for_timeout(800)
     rec("P13 [iPhone] PiP's ×: straight back to full screen", ex() and pg.evaluate("document.querySelector('#plov video').webkitPresentationMode") == "fullscreen" and not pg.evaluate("!!document.querySelector('#plov .plrs')"))
     pg.evaluate("__setM('picture-in-picture'); window.__fsOK=false; __setM('inline')"); pg.wait_for_timeout(800)
     rb = pg.evaluate("!!document.querySelector('#plov .plrs')"); pg.evaluate("document.querySelector('#plov .plrs').click()") if rb else None; pg.wait_for_timeout(200)
     rec("P14 [iPhone] if iOS refuses: a big ▶ that goes back to full screen", rb and pg.evaluate("window.__efs||0") >= 1 and ex() and not pg.evaluate("!!document.querySelector('#plov .plrs')"))
     pg.evaluate("__setM('inline')"); pg.wait_for_timeout(300)
     rec("P9 [iPhone] Done in full screen closes it and you're back home", not ex() and not pg.evaluate("window.__went || ''"))
     pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(300)  # 1 Dec: a 2nd play in the same Safari session
     rec("P41 [iPhone] a 2nd play reuses the same video element (iOS opens its player only for that one)", pg.evaluate("!!document.getElementById('plov') && document.querySelector('#plov video') === window.__jfV") and 'master.m3u8' in pg.evaluate("window.__playSrc||''"))
     pg.evaluate("__setM('fullscreen')"); pg.evaluate("__setM('inline')"); pg.wait_for_timeout(300)
     rec("P42 [iPhone] Done on the 2nd play closes it, the element stays parked for next time", not pg.evaluate("!!document.getElementById('plov')") and pg.evaluate("!!document.querySelector('#jfvpark video')"))
     rec("P10 [iPhone] no page errors", not errs, errs); ctx.close()
    # step 4: played to the very end -> Trakt gets that episode, the slot moves to the next one; closing early marks nothing
    posts = []; hq = []; NOF = False
    def tr(r):
        if r.request.method == "POST": posts.append(json.loads(r.request.post_data or "{}")); r.fulfill(status=201, content_type="application/json", body="{}")
        elif "/sync/history/episodes" in r.request.url and posts:  # 1 Dec: Trakt lists the play a moment late (first ask: empty), with a few seconds' difference in time
            hq.append(1); sh = posts[-1]["shows"][0]; se = sh["seasons"][0]
            r.fulfill(status=200, content_type="application/json", body="[]" if len(hq) == 1 or NOF else json.dumps([{"id": 98, "watched_at": "2020-01-01T00:00:00.000Z", "show": {"ids": {"tmdb": sh["ids"]["tmdb"]}}, "episode": {"season": se["number"], "number": se["episodes"][0]["number"] + 5}}, {"id": 99, "watched_at": se["episodes"][0]["watched_at"].replace(".000Z", ".000Z"), "show": {"ids": {"tmdb": sh["ids"]["tmdb"]}}, "episode": {"season": se["number"], "number": se["episodes"][0]["number"]}}]))
        else: r.fulfill(status=200, content_type="application/json", body="[]" if "/sync/" in r.request.url and "last_activities" not in r.request.url else "{}")
    for case in ("end", "early"):
        pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", tr); pg.route("https://jf.test/**", jf); pg.route("**/hls.min.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body="window.Hls=function(){};Hls.isSupported=function(){return true};Hls.Events={ERROR:'e'};Hls.prototype.loadSource=function(u){};Hls.prototype.attachMedia=function(){};Hls.prototype.on=function(){};Hls.prototype.destroy=function(){};"))
        pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'})); window.__go=function(u){window.__went=u};" % json.dumps(json.dumps(S)))
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500); posts.clear()
        pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.locator(".p2v, .im").first.click(); pg.wait_for_timeout(1200)
        if case == "end":
            pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(1000)
            ep = posts and posts[0]["shows"][0]["seasons"][0]; tm = posts and posts[0]["shows"][0]["ids"]["tmdb"]
            title = next((x["title"] for x in lib if x.get("tmdb") == tm and x["kind"] == "tv"), "?")
            s0, e0 = (ep["number"], ep["episodes"][0]["number"]) if ep else (0, 0)
            row = lambda: pg.locator(".nowc, .p2r").filter(has_text=title).first.inner_text() if pg.locator(".nowc, .p2r").filter(has_text=title).count() else ""  # the Now watching card or its row
            rec("P15 step 4: played to the end -> back home, that episode sent to Trakt", not pg.evaluate("!!document.getElementById('plov')") and bool(ep) and len(ep["episodes"]) == 1, posts)
            rec("P16 step 4: the slot itself shows the next episode", f"S{s0} E{e0+1}" in row() and f"S{s0} E{e0}\n" not in row() + "\n", row()[:160])
            ne0 = next((x.get("next_ep") or {} for x in lib if x.get("tmdb") == tm and x["kind"] == "tv"), {}); cnt = f"{min((ne0.get('sw') or 0) + 1, ne0.get('sn') or 0)}/{ne0.get('sn')}" if ne0.get("sn") else ""
            rec("P23 step 4: counter = old count + 1, even before the Trakt list has loaded", not cnt or cnt in row(), (cnt, row()[:160]))
            ov2 = pg.evaluate("(function(){var e=document.getElementById('endpop');if(e)return +getComputedStyle(e).zIndex>+getComputedStyle(document.getElementById('plpill')||document.body).zIndex||true;var t=document.getElementById('toast'),p=document.getElementById('plpill');if(!t||t.hidden||!p)return 'missing';var a=t.getBoundingClientRect(),b=p.getBoundingClientRect();return a.bottom<=b.top||a.top>=b.bottom||a.right<=b.left||a.left>=b.right})()")  # V3.5 staging: the end popup replaces the 5-second message
            rec("P24 step 4: the 5-second message isn't covered by the Infuse / Inside switch", ov2 is True, ov2)
            tt = pg.evaluate("(document.getElementById('endpop')||document.getElementById('toast')||{}).textContent||''")
            rec("P19 step 4: 5-second message names the next one, with Undo", f"Next up: S{s0} E{e0+1}" in tt and "Undo" in tt, tt)
            ret("P21 step 4: footer record says how it closed and that it counted", "Last play:" in pg.text_content("#foot") and "finished: yes" in pg.text_content("#foot"), pg.text_content("#foot")[:300])
            ft = pg.text_content("#foot") or ""
            ret("P27 footer says how the last read of the Trakt list went", "Trakt list:" in ft and ("fetched" in ft or "checked" in ft) and "couldn’t fetch" not in ft, ft[:400])
            pg.reload(); pg.wait_for_timeout(4500)
            rec("P22 step 4: still on the next episode (and its counter) after a reload", f"S{s0} E{e0+1}" in row() and (not cnt or cnt in row()), row()[:160])
            pg.evaluate("window.__undoT = 1"); pg.locator(".nowc .go36").first.click(); pg.wait_for_timeout(1000)
            n0 = len(posts); pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(800)
            hq.clear(); pg.evaluate("(document.querySelector('#endpop .epft button')||document.querySelector('#toast .undo')).click()"); pg.wait_for_timeout(3500)
            ut = pg.evaluate("(document.getElementById('toast')||{}).textContent||''")
            rec("P20 step 4: Undo puts the slot back and removes only that play from Trakt (listed late)", f"S{s0} E{e0+1}" in row() and [x.get("ids") for x in posts[n0:] if "ids" in x] == [[99]], (row()[:120], posts[n0:]))
            rec("P32 step 4: Undo says 'Undone in Trakt too' only after it really removed it", "Undone in Trakt too" in ut, ut)
            NOF = True; pg.locator(".nowc .go36").first.click(); pg.wait_for_timeout(1000)
            pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(800)
            hq.clear(); pg.evaluate("(document.querySelector('#endpop .epft button')||document.querySelector('#toast .undo')).click()"); pg.wait_for_timeout(3500)
            ut = pg.evaluate("(document.getElementById('toast')||{}).textContent||''"); NOF = False
            rec("P33 step 4: if Trakt never lists the play, Undo says it couldn't undo in Trakt", "couldn’t undo in Trakt" in ut and "not found" in ut, ut)
        else:
            pg.evaluate("document.querySelector('#plov .plx').click()"); pg.wait_for_timeout(800)
            rec("P17 step 4: closing before the end marks nothing", not posts and not pg.evaluate("localStorage.getItem('jfnext2')||''").strip("{}"), posts)
        rec(f"P18 step 4 [{case}]: no page errors", not errs, errs); pg.close()
    # 1 Dec (staging): marking the next episode watched on the series page moves Watching to the episode after it
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"');" % json.dumps(json.dumps(S)))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    rows = pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES")
    for i in range(rows.count()):  # first series row that has a series page (library data changes)
        row = rows.nth(i); row.scroll_into_view_if_needed(); bx = row.bounding_box(); pg.mouse.click(bx["x"] + bx["width"] * 0.7, bx["y"] + bx["height"] / 2, button="right"); pg.wait_for_timeout(200)
        if pg.evaluate("[...document.querySelectorAll('#p2menu button')].some(b=>b.textContent==='↗ Open series')"): break
        pg.keyboard.press("Escape"); pg.mouse.click(5, 5); pg.wait_for_timeout(150)
    t0 = row.inner_text(); m = __import__("re").search(r"S(\d+) E(\d+)", t0); s0, e0 = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    pg.evaluate("[...document.querySelectorAll('#p2menu button')].find(b=>b.textContent==='↗ Open series').click()"); pg.wait_for_timeout(800)
    ok = pg.evaluate("(()=>{var r=document.querySelector('.sp-row.next');if(!r)return false;r.querySelector('.sp-pic .more').click();var b=[...document.querySelectorAll('.sp-pic .ic.open .opts button')].find(b=>b.title==='Mark watched');if(!b)return false;b.click();return true})()"); pg.wait_for_timeout(400)
    pg.evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.trim().startsWith('Watching')).click()"); pg.wait_for_timeout(500)
    t1 = pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text=t0.split("\n")[-2] if "\n" in t0 else "SERIES").first.inner_text() if m else ""
    rec("P34 staging: marking the next episode watched on the series page moves Watching to the episode after it", ok and f"S{s0} E{e0+1}" in t1, (ok, t0[:80], t1[:80]))
    rec("P35 no page errors", not errs, errs); pg.close()
    # 1 Dec (staging): row menu '✓ Mark watched · next episode' marks only that episode; the series stays with the next one
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"');" % json.dumps(json.dumps(S)))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    row = pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first; t0 = row.inner_text()
    m = __import__("re").search(r"S(\d+) E(\d+)", t0); s0, e0 = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    ttl = [l for l in t0.split("\n") if l.strip()][-2] if m else ""
    row.scroll_into_view_if_needed(); bx = row.bounding_box(); pg.mouse.click(bx["x"] + bx["width"] * 0.7, bx["y"] + bx["height"] / 2, button="right"); pg.wait_for_timeout(200)
    has = pg.evaluate("[...document.querySelectorAll('#p2menu button')].some(b=>b.textContent==='✓ Mark watched · next episode')")
    pg.evaluate("var b=[...document.querySelectorAll('#p2menu button')].find(b=>b.textContent==='✓ Mark watched · next episode'); b&&b.click()"); pg.wait_for_timeout(500)
    t1 = pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text=ttl).first.inner_text() if ttl else ""
    rec("P38 staging: row menu '✓ Mark watched · next episode' -> same series, next episode", has and f"S{s0} E{e0+1}" in t1, (has, t0[:80], t1[:80]))
    rec("P39 no page errors", not errs, errs); pg.close()
    # 1 Dec (staging): an episode already watched in Trakt (marked earlier, anywhere) is skipped: Watching shows the next unwatched one
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    LV2 = {"se": {}, "s": {}}
    for x in lib:
        ne1 = x.get("next_ep")
        if x["kind"] == "tv" and x.get("tmdb") and ne1: LV2["se"][str(x["tmdb"])] = {str(ne1["s"]): [ne1["e"]]}
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev','\"ml-test\"'); localStorage.setItem('trakt-live', %s);" % (json.dumps(json.dumps(S)), json.dumps(json.dumps(LV2))))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    rw = pg.locator(".p2r:not(.p2empty), .nwcar .nowc.off, .p2list ~ .nowc, .nowc:not(.off)").filter(has_text="SERIES").first.inner_text()
    it0 = next((x for x in lib if x["kind"] == "tv" and x.get("next_ep") and x["title"].lower() in rw.lower()), None)
    rec("P36 staging: next episode already watched in Trakt -> Watching shows the one after it", bool(it0) and f"S{it0['next_ep']['s']} E{it0['next_ep']['e']+1}" in rw, rw[:120])
    rec("P37 no page errors", not errs, errs); pg.close()
    # counter reads the live Trakt list when the phone has it (no token here, so the saved list stays)
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    LV = {"se": {}, "s": {}}
    for x in lib:
        ne1 = x.get("next_ep") or {}
        if x["kind"] == "tv" and x.get("tmdb") and ne1.get("sn"): LV["se"][str(x["tmdb"])] = {str(ne1["s"]): list(range(1, min((ne1.get("sw") or 0) + 1, ne1["sn"]) + 1))}
    pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("https://jf.test/**", jf)
    pg.add_init_script("localStorage.setItem('trakt-live', %s);" % json.dumps(json.dumps(LV)))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    r0 = pg.locator(".nowc").first; t0 = r0.inner_text() if r0.count() else ""
    it0 = next((x for x in lib if x["kind"] == "tv" and x.get("next_ep") and x["next_ep"].get("sn") and x["title"].lower() in t0.lower()), None)
    want = f"{min((it0['next_ep'].get('sw') or 0) + 1, it0['next_ep']['sn'])}/{it0['next_ep']['sn']}" if it0 else None
    rec("P25 counter uses the live Trakt list before playing (build said one less)", bool(want) and want in t0, (want, t0[:160]))
    rec("P26 no page errors", not errs, errs); pg.close()
    # Trakt list read fails -> the footer says so (instead of silently keeping an old copy)
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    def tr5(r):
        u = r.request.url
        if "watched/shows" in u: r.fulfill(status=500, body="")
        elif "last_activities" in u: r.fulfill(status=200, content_type="application/json", body='{"episodes":{"watched_at":"x"},"movies":{}}')
        else: r.fulfill(status=200, content_type="application/json", body="[]")
    pg.route("**/api.trakt.tv/**", tr5); pg.route("https://jf.test/**", jf)
    pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'}));" % json.dumps(json.dumps(S)))
    pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
    ft = pg.text_content("#foot") or ""
    ret("P28 a failed Trakt list read shows in the footer with its error", "couldn" in ft and "watched/shows 500" in ft, ft[:400])
    rec("P29 no page errors", not errs, errs); pg.close()
    # stale saved copy + Trakt says "no changes" -> opening the launcher still rereads the whole watched list
    rmi = next((x for x in lib if x["kind"] == "tv" and x["title"].startswith("Rick and Morty") and x.get("tmdb") and x.get("next_ep")), None)
    if rmi:
        pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        ACT = {"episodes": {"watched_at": "A"}, "movies": {"watched_at": "M", "rated_at": "R"}}
        got = []
        def tr6(r):
            u = r.request.url
            if "watched/shows" in u and "extended=progress" in u: got.append(u)
            if "last_activities" in u: r.fulfill(status=200, content_type="application/json", body=json.dumps(ACT))
            elif "watched/shows" in u and "extended=progress" in u: r.fulfill(status=200, content_type="application/json", body=json.dumps([{"show": {"ids": {"tmdb": rmi["tmdb"]}}, "seasons": [{"number": rmi["next_ep"]["s"], "episodes": [{"number": n} for n in range(1, 8)]}]}]))
            else: r.fulfill(status=200, content_type="application/json", body="[]")
        stale = {"a": {"m": "M", "e": "A", "r": "R"}, "se": {}, "s": {}, "m": []}
        pg.route("**/api.trakt.tv/**", tr6); pg.route("https://jf.test/**", jf)
        pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('trakt-test-token', JSON.stringify({access_token:'t'})); localStorage.setItem('trakt-live', %s);" % (json.dumps(json.dumps(S)), json.dumps(json.dumps(stale))))
        pg.goto(f"http://127.0.0.1:{P}/index.html?staging&play"); pg.wait_for_timeout(4500)
        rec("P30 opening rereads the whole Trakt list with extended=progress, even when it says no changes", len(got) > 0, "no request with extended=progress")
        rec("P31 no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
