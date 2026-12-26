# layer: e2e
# Podcasts V1.3 (staging 6 Dec): the Founders screen copied from the mockup. Now box and Backlog, drag between them
# (mouse and press-and-hold touch), All with -> to Backlog, tap the picture to play, the bar, played stays in Now (1/3),
# my 6 starred moved over, lists saved on Whatbox (faked here with the real merge). Live since 6 Dec (V1.3).
import http.server, socketserver, threading, os, sys, time, json, struct
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'radio')); import state as RS
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []; T0 = time.time()
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
STAR = [("497d58c6-ad43-11f0-864d-bff3f4ddb337", "#403 How Jensen Works", "2025-10-20", 3300), ("aef7de2c-81d5-11f0-8fa2-a3b724b9d80b", "#399 How Elon Works", "2025-08-25", 5580),
        ("27066cd2-b92e-11f0-9dc5-9381e59b6094", "#404 How Larry Ellison Thinks", "2025-11-04", 3720), ("a190e8b0-70db-11f0-a7ce-4378a1959ae3", "#397 Jiro Ono: Simplicity Is The Ultimate Advantage", "2025-08-04", 2460),
        ("529f4e80-f26e-11f0-8916-431f4182f962", "The Singular Life of Rick Rubin", "2026-01-16", 4800), ("cbf381ac-82bb-4a57-8ce7-89867034c49d", "#328 Tom Murphy (Buffett's favorite manager)", "2023-11-22", 2520)]
EPS = [{"id": "g%d" % i, "t": ("#%d A Very Long Episode Title About The Life And Work Of Someone Remarkable" if i == 19 else "#%d Episode %d") % ((i,) if i == 19 else (i, i)), "d": "2024-%02d-01" % (1 + i % 12), "len": 1800, "desc": "About episode %d" % i, "mp3": "https://audio.test/ep%d.mp3" % i} for i in range(20, 0, -1)]
EPS = [{"id": a, "t": t, "d": d, "len": l, "desc": "About " + t, "mp3": "https://audio.test/%s.mp3" % a[:8]} for a, t, d, l in STAR] + EPS
LIST = json.dumps({"show": "Founders", "cover": None, "fetched": "2026-12-06T20:00:00Z", "count": len(EPS), "episodes": EPS})
def wav(sec=20, rate=8000):
    n = sec * rate; return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate, 1, 8) + b"data" + struct.pack("<I", n) + b"\x80" * n
WAV = wav()
def audio_route(r):
    rg = r.request.headers.get("range")
    if not rg: return r.fulfill(status=200, content_type="audio/wav", body=WAV, headers={"Accept-Ranges": "bytes"})
    a, _, z = rg.replace("bytes=", "").partition("-"); a = int(a or 0); z = int(z) if z else len(WAV) - 1
    r.fulfill(status=206, content_type="audio/wav", body=WAV[a:z + 1], headers={"Accept-Ranges": "bytes", "Content-Range": "bytes %d-%d/%d" % (a, z, len(WAV))})
ST = {"s": RS.empty(), "puts": []}
def state_route(r):
    q = r.request
    if q.method == "OPTIONS": return r.fulfill(status=204, body="")
    if q.headers.get("x-emby-token") != "tok-J": return r.fulfill(status=401, body="{}")
    if q.method == "PUT": ST["puts"].append(json.loads(q.post_data)); ST["s"] = RS.merge(ST["s"], json.loads(q.post_data))
    r.fulfill(status=200, content_type="application/json", body=json.dumps(ST["s"]))
NOWT = "[...document.querySelectorAll('#rfnowbox .rfrow')].map(x=>x.dataset.id.slice(0,8))"
BACKT = "[...document.querySelectorAll('#rfbacklist .rfrow')].map(x=>x.dataset.id.slice(0,8))"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    def go(q="?staging"):
        pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); pg.route("**/jellyfin.test/**", lambda r: r.abort())
        pg.route("**/radio.comfypigeon.box.ca/state", state_route)
        pg.route("**/radio.comfypigeon.box.ca/founders.json", lambda r: r.fulfill(status=200, content_type="application/json", body=LIST))
        pg.route("**/audio.test/**", audio_route)
        pg.add_init_script("localStorage.setItem('ff-profile','javier');localStorage.setItem('radiotop','\"founders\"');localStorage.setItem('jf_s', JSON.stringify({srv:'https://jellyfin.test',token:'tok-J',name:'javier'}));")
        pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('.nowlbl .rdc').click()"); pg.wait_for_timeout(1800)
        if q == "?staging": pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(400)  # V1.4: Radio home first; its cover opens Founders
        return pg, errs
    pg, errs = go()
    rec("F1 staging: Radio opens the Founders screen (not the test sheet)", pg.evaluate("!!document.getElementById('rdf') && !document.getElementById('rdf').hidden && !document.getElementById('rdtest') && document.querySelector('#rdf h1').textContent==='Founders'"))
    rec("F2 my 6 starred moved over: Now = Jensen, Elon, Ellison; Backlog = Jiro, Rubin, Murphy", pg.evaluate(NOWT) == ["497d58c6", "aef7de2c", "27066cd2"] and pg.evaluate(BACKT) == ["a190e8b0", "529f4e80", "cbf381ac"], [pg.evaluate(NOWT), pg.evaluate(BACKT)])
    rec("F3 the move-over is saved on Whatbox", ST["s"]["lists"]["now"][:1] == ["497d58c6-ad43-11f0-864d-bff3f4ddb337"], ST["s"]["lists"])
    lk = pg.evaluate("""(()=>{var b=document.getElementById('rfnowbox'),cs=getComputedStyle(b),t=b.querySelector('.rfrow .rftt div'),bt=document.querySelector('#rfbacklist .rfrow .rftt div'),h=b.firstElementChild;return {bg:cs.backgroundColor,bd:cs.borderTopColor,rad:cs.borderTopLeftRadius,lab:h.firstElementChild.textContent,dash:h.children[1].children.length,cnt:document.getElementById('rfcount').textContent,amber:getComputedStyle(t).color,white:getComputedStyle(bt).color,chips:[...document.querySelectorAll('#rdf nav button')].map(x=>x.textContent)}})()""")
    rec("F4 copied from the mockup: amber Now box (#2a2215, #6b5220 border, 18px), NOW LISTENING, 3 dashes, 0/3", lk["bg"] == "rgb(42, 34, 21)" and lk["bd"] == "rgb(107, 82, 32)" and lk["rad"] == "18px" and lk["lab"] == "NOW LISTENING" and lk["dash"] == 3 and lk["cnt"] == "0/3", lk)
    rec("F5 titles amber in Now, white in Backlog; chips Now 3 · All 26", lk["amber"] == "rgb(242, 178, 51)" and lk["white"] == "rgb(242, 242, 240)" and lk["chips"] == ["Now 3", "All 26"], lk)
    # mouse drag: Jiro (Backlog) onto Elon (Now) -> before Elon
    a = pg.locator("#rfbacklist .rfrow").first.bounding_box(); t = pg.locator("#rfnowbox .rfrow").nth(1).bounding_box()
    pg.mouse.move(a["x"] + 200, a["y"] + a["height"] / 2); pg.mouse.down(); pg.mouse.move(a["x"] + 200, a["y"] + 30, steps=4); pg.mouse.move(t["x"] + 200, t["y"] + t["height"] / 2, steps=8); pg.mouse.up(); pg.wait_for_timeout(600)
    rec("F6 drag with the mouse: Jiro from Backlog into Now, before Elon", pg.evaluate(NOWT) == ["497d58c6", "a190e8b0", "aef7de2c", "27066cd2"] and pg.evaluate(BACKT) == ["529f4e80", "cbf381ac"], [pg.evaluate(NOWT), pg.evaluate(BACKT)])
    rec("F7 the move is saved on Whatbox (lists)", ST["s"]["lists"]["now"][1].startswith("a190e8b0"), ST["s"]["lists"])
    # touch: press and hold Ellison (Now), drag to the Backlog list
    TOUCH = """([sel, i, tx, ty])=>new Promise(res=>{var el=document.querySelectorAll(sel)[i],r=el.getBoundingClientRect(),x=r.left+150,y=r.top+r.height/2,o={bubbles:true,cancelable:true,pointerType:'touch',pointerId:7,isPrimary:true};
      el.dispatchEvent(new PointerEvent('pointerdown',Object.assign({clientX:x,clientY:y},o)));
      setTimeout(()=>{window.dispatchEvent(new PointerEvent('pointermove',Object.assign({clientX:tx,clientY:ty},o)));window.dispatchEvent(new PointerEvent('pointerup',Object.assign({clientX:tx,clientY:ty},o)));setTimeout(res,300)},ty===null?50:450)})"""
    bl = pg.locator("#rfbacklist").bounding_box()
    pg.evaluate(TOUCH, ["#rfnowbox .rfrow", 3, 200, bl["y"] + bl["height"] - 6]); pg.wait_for_timeout(500)
    rec("F8 press and hold with a finger, drag: Ellison from Now into Backlog (dropped at the bottom edge: last, DB25 since 25 Dec)", pg.evaluate(NOWT) == ["497d58c6", "a190e8b0", "aef7de2c"] and pg.evaluate(BACKT) == ["529f4e80", "cbf381ac", "27066cd2"], [pg.evaluate(NOWT), pg.evaluate(BACKT)])
    n0 = pg.evaluate(NOWT)
    pg.evaluate("""(()=>{var el=document.querySelector('#rfnowbox .rfrow'),r=el.getBoundingClientRect(),o={bubbles:true,pointerType:'touch',pointerId:8,clientX:r.left+150,clientY:r.top+20};el.dispatchEvent(new PointerEvent('pointerdown',o));window.dispatchEvent(new PointerEvent('pointermove',Object.assign({},o,{clientY:r.top+80})));window.dispatchEvent(new PointerEvent('pointerup',Object.assign({},o,{clientY:r.top+80})))})()"""); pg.wait_for_timeout(300)
    rec("F9 a quick finger swipe scrolls; nothing moves", pg.evaluate(NOWT) == n0)
    pg.mouse.move(10, 10)
    rr = pg.locator("#rfnowbox .rfrow").first.bounding_box(); pg.mouse.move(rr["x"] + 200, rr["y"] + 20); pg.mouse.down(); pg.wait_for_timeout(400); pg.mouse.up(); pg.wait_for_timeout(300)
    rec("F10 hold and let go in place: nothing moves", pg.evaluate(NOWT) == n0, pg.evaluate(NOWT))
    # 6 Dec (Javier): an amber line shows where it will land while dragging
    a = pg.locator("#rfbacklist .rfrow").first.bounding_box(); t = pg.locator("#rfnowbox .rfrow").nth(1).bounding_box()
    pg.mouse.move(a["x"] + 200, a["y"] + a["height"] / 2); pg.mouse.down(); pg.mouse.move(a["x"] + 200, a["y"] + 30, steps=4); pg.mouse.move(t["x"] + 200, t["y"] + t["height"] / 2, steps=8); pg.wait_for_timeout(150)
    ln = pg.evaluate("(()=>{var l=document.getElementById('rfline');return {on:!l.hidden,top:l.getBoundingClientRect().top|0,c:getComputedStyle(l).backgroundColor}})()")
    rec("F24 while dragging, an amber line shows where it will land (above the row it goes before)", ln["on"] and abs(ln["top"] - int(t["y"])) <= 4 and ln["c"] == "rgb(242, 178, 51)", [ln, t["y"]])
    pg.mouse.move(5, 5, steps=4); pg.wait_for_timeout(100)
    rec("F25 outside a list: no line", pg.evaluate("document.getElementById('rfline').hidden"))
    pg.mouse.up(); pg.wait_for_timeout(300)
    rec("F26 let go outside a list: nothing moved, the line is gone", pg.evaluate("document.getElementById('rfline').hidden") and pg.evaluate(NOWT)[:1] == ["497d58c6"])
    # title opens the description, doesn't play
    pg.wait_for_timeout(500); pg.locator("#rfnowbox .rfrow .rftt").first.click(); pg.wait_for_timeout(300)
    d = pg.evaluate("[document.querySelector('#rfnowbox .rfrow').textContent, !!document.getElementById('radioAudio') && !!document.getElementById('radioAudio').src]")
    rec("F11 tap the title: its description opens, nothing plays", "About #403 How Jensen Works" in d[0] and not d[1], d)
    # play from the picture; the bar
    pg.locator("#rfnowbox .rfrow .rfplay").first.click(); pg.wait_for_timeout(2500)
    bar = pg.evaluate("({hidden:document.getElementById('rfbar').hidden,t:document.querySelector('#rfbar .rfbt').textContent,src:document.getElementById('radioAudio').src,paused:document.getElementById('radioAudio').paused,lab:document.querySelector('#rfbar .rfpp').getAttribute('aria-label')})")
    rec("F12 tap the FOUNDERS picture: that episode plays; the bar shows it with Pause", not bar["hidden"] and bar["t"] == "#403 How Jensen Works" and bar["src"].endswith("497d58c6.mp3") and not bar["paused"] and bar["lab"] == "Pause", bar)
    pg.locator("#rfbar .rfpp").click(); pg.wait_for_timeout(500)
    rec("F13 the bar's button pauses it", pg.evaluate("document.getElementById('radioAudio').paused"))
    # played to the end: stays in Now, faded, counter 1/3
    pg.locator("#rfbar .rfpp").click(); pg.wait_for_timeout(800)
    pg.evaluate("(()=>{var a=document.getElementById('radioAudio');a.currentTime=a.duration-2})()"); pg.wait_for_timeout(3500)
    c = pg.evaluate("({ids:" + NOWT + ",cnt:document.getElementById('rfcount').textContent,faded:document.querySelector('#rfnowbox .rfrow').classList.contains('rfpl'),lit:[...document.querySelectorAll('#rfnowbox > div:first-child > div:nth-child(2) > div')].map(x=>getComputedStyle(x).backgroundColor)})")
    rec("F14 played to the end: it stays in Now, faded, and the count says 1/3", c["ids"][0] == "497d58c6" and c["faded"] and c["cnt"] == "1/3", c)
    rec("F15 one dash lights up per played episode", c["lit"][0] == "rgb(242, 178, 51)" and c["lit"][1] == "rgb(107, 82, 32)", c["lit"])
    # All: every episode, tags, -> to Backlog
    pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(400)
    al = pg.evaluate("[...document.querySelectorAll('#rffeed .rfrow')].map(x=>x.textContent)")
    rec("F16 All lists every episode (26), tagged in Now / in Backlog", len(al) == 26 and "in Now" in al[0] and "in Backlog" in al[4] and "in " not in al[10].split("·")[-1], [len(al), al[0][-40:], al[4][-40:]])
    pg.locator("#rffeed .rfrow").nth(10).locator(".rfq").click(); pg.wait_for_timeout(400)
    pg.locator("#rdf .rfnow").click(); pg.wait_for_timeout(300)
    rec("F17 → in All adds it to the end of Backlog", pg.evaluate(BACKT)[-1] == EPS[10]["id"][:8], pg.evaluate(BACKT))
    # 6 Dec (Javier): opening a description keeps the row still (like Movies)
    pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(400)
    POS = "(()=>{var r=document.querySelectorAll('#rffeed .rfrow')[ROWN],t=r.getBoundingClientRect().top;return [(r.querySelector('.rfplay').getBoundingClientRect().top-t)|0,r.querySelector('.rfq')?(r.querySelector('.rfq').getBoundingClientRect().top-t)|0:null,(r.querySelector('.rftt div').getBoundingClientRect().top-t)|0,r.querySelector('.rftt div').getBoundingClientRect().height|0]})()"
    P8 = POS.replace("ROWN", "8"); POS = POS.replace("ROWN", "5")  # row 8 has the arrow; row 5 is in Backlog (no arrow there) and has the long title
    q0 = pg.evaluate(P8); pg.locator("#rffeed .rfrow").nth(8).locator(".rftt").click(); pg.wait_for_timeout(400); q1 = pg.evaluate(P8); pg.locator("#rffeed .rfrow").nth(8).locator(".rftt div").first.click(); pg.wait_for_timeout(400)
    a0 = pg.evaluate(POS); pg.locator("#rffeed .rfrow").nth(5).locator(".rftt").click(); pg.wait_for_timeout(400); a1 = pg.evaluate(POS)
    rec("F23 opening a description: picture, \u2192 and title stay where they were; the description opens below", a0 == a1 and q0 == q1 and q0[1] is not None and "About" in pg.locator("#rffeed .rfrow").nth(5).inner_text(), [a0, a1, q0, q1])
    rec("F27 a long title shows in full on up to 3 lines, the same open or closed", a0[3] > 30 and a0[3] < 56 and a1[3] == a0[3], [a0[3], a1[3]])
    pg.locator("#rdf .rfnow").click(); pg.wait_for_timeout(300)
    # 6 Dec (Javier): the chips stay at the top when scrolling
    pg.locator("#rdf .rfall").click(); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=1500"); pg.wait_for_timeout(200)
    ch = pg.evaluate("(()=>{var n=document.querySelector('#rdf .rfchips').getBoundingClientRect(),s=document.querySelector('#rdf .rfscroll').getBoundingClientRect();return [n.top|0,s.top|0,getComputedStyle(document.querySelector('#rdf .rfchips')).backgroundColor]})()")
    hb = pg.evaluate("(()=>{var b=document.getElementById('rfbar1'),r=b.getBoundingClientRect();return {show:b.classList.contains('show'),top:r.top|0,h:r.height|0,t:b.querySelector('.rfb1t').textContent}})()"); pg.wait_for_timeout(300)
    hb = pg.evaluate("(()=>{var b=document.getElementById('rfbar1'),r=b.getBoundingClientRect();return {show:b.classList.contains('show'),top:r.top|0,h:r.height|0,t:b.querySelector('.rfb1t').textContent}})()")
    ch = pg.evaluate("(()=>{var n=document.querySelector('#rdf .rfchips').getBoundingClientRect(),s=document.querySelector('#rdf .rfscroll').getBoundingClientRect();return [n.top|0,s.top|0,getComputedStyle(document.querySelector('#rdf .rfchips')).backgroundColor]})()")
    rec("F28 scrolled down in All: the chips stay pinned under the one-line bar, on the page background", abs(ch[0] - ch[1] - 50) <= 1 and ch[2] == "rgb(10, 10, 10)", ch)
    rec("F29 once the Founders card scrolls away, a one-line bar shows \u2039 Founders \u00b7 Tech at the top (mockup B)", hb["show"] and hb["top"] == 0 and hb["h"] == 50 and hb["t"] == "FoundersTech", hb)
    pg.evaluate("document.querySelector('#rfbar1 .rfback').click()"); pg.wait_for_timeout(200)
    rec("F30 its \u2039 goes back to Radio home (V1.4 staging)", pg.evaluate("!!document.querySelector('#rdf .rhcover') && !document.getElementById('rfbar1').classList.contains('show')"))
    pg.evaluate("document.querySelector('#rdf .rhhero:not(.off) .rhcover').click()"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('#rdf .rfscroll').scrollTop=0"); pg.wait_for_timeout(300)
    rec("F31 back at the top: the one-line bar hides again", not pg.evaluate("document.getElementById('rfbar1').classList.contains('show')"))
    pg.locator("#rdf .rfnow").click(); pg.wait_for_timeout(300)
    rec("F18 no page errors (staging)", not errs, errs)
    # another device changes the lists: shown when coming back
    ST["s"] = RS.merge(ST["s"], {"lists": {"now": [EPS[12]["id"]], "back": [], "at": int(time.time() * 1000) + 60000}})
    pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(1500)
    rec("F19 lists changed on the Mac: coming back shows them", pg.evaluate(NOWT) == [EPS[12]["id"][:8]] and pg.evaluate(BACKT) == [], [pg.evaluate(NOWT), pg.evaluate(BACKT)])
    pg.locator("#rdf .rfscroll .rfback").click(); pg.wait_for_timeout(300)
    rec("F20 ‹ goes back to Radio home (V1.4 staging)", pg.evaluate("!document.getElementById('rdf').hidden && !!document.querySelector('#rdf .rhcover')"))
    pg.close()
    pg, errs = go("")
    rec("F21 live (V1.3 live 6 Dec): Radio opens the Founders screen", pg.evaluate("!!document.getElementById('rdf') && !document.getElementById('rdf').hidden && !document.getElementById('rdtest')"))
    rec("F22 no page errors (live)", not errs, errs); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0))
