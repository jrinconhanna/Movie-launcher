# Fast area test (1 Dec, V3.2 step 2): staging links titles to Jellyfin by path; live doesn't touch Jellyfin
# layer: e2e
import http.server, socketserver, threading, json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
R = []
def rec(n, ok, d=""): R.append(ok); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
lib = json.load(open(ROOT + "/library.json", encoding="utf-8"))["items"]
RT = {"movie": "z- Other/1- Movies/", "doc": "2- Docu-series/", "tv": "z- Other/2- TV Series/"}
base = "/home/javierrincon/files/Javi/"; fake = []; skip = None; n_of = 0
for i, it in enumerate(lib):
    pre, rel = it["key"].split("|", 1)
    if pre not in RT: continue
    n_of += 1
    if it["kind"] == "tv":
        for e in (1, 2): fake.append({"Id": f"e{i}-{e}", "Path": base + RT[pre] + rel + (f"/Season 1/{e}- Ep.mp4.mp4" if i % 2 else f"/{it['title']} - 01x0{e} - Ep.mkv")})  # both episode-name styles the build reads
    elif skip is None: skip = it["title"]  # leave the first movie out on purpose
    else: fake.append({"Id": f"m{i}", "Path": base + RT[pre] + rel})
# V3.3 step 1 batch 1: Tech videos, 4 per category; leave the first one out on purpose
learn = json.load(open(ROOT + "/library.json", encoding="utf-8")).get("learn", []); seen = set(); tskip = None; t_of = 0
for v in learn:  # batch 3: every Tech video, each file once
    if v.get("old") or v["key"] in seen: continue
    seen.add(v["key"]); t_of += 1; rel = v["key"].split("|", 1)[1]
    if tskip is None: tskip = rel
    else: fake.append({"Id": "t" + str(t_of), "Path": base + rel, "UserData": {"PlayedPercentage": 40, "Played": False}, "RunTimeTicks": 30 * 60 * 10**7})  # V3.3: 40% watched -> red bar
S = {"srv": "https://jf.test", "token": "tok", "uid": "u1", "name": "javierrincon"}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for size, vp in [("desktop", {"width": 1280, "height": 900}), ("phone", {"width": 390, "height": 844})]:
        for stage in [True, False]:
            pg = b.new_page(viewport=vp); errs = []; hits = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/api.trakt.tv/**", lambda r: r.abort())
            def jf(r): hits.append(r.request.url); r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body=json.dumps({"Items": fake}))
            pg.route("https://jf.test/**", jf)
            pg.add_init_script("localStorage.setItem('jf_s', %s); localStorage.setItem('jf_dev', '\"ml-test\"');" % json.dumps(json.dumps(S)))
            pg.add_init_script("localStorage.setItem('proto2', JSON.stringify({lists:{Tech:['f:TOC/GSP Series'],Playlists:[],'Docu-series':[],Series:[],Movies:[],Other:[]}}));")  # GSP on Watching, to tap
            pg.goto(f"http://127.0.0.1:{P}/index.html" + ("?staging&play" if stage else "")); pg.wait_for_timeout(4500)
            foot = pg.evaluate("(()=>{document.querySelectorAll('#foot details').forEach(d=>d.open=true);return document.getElementById('foot').innerText})()")  # V3.6: Library checks starts closed
            if True:  # V3.2 live (1 Dec): live links to Jellyfin exactly like staging
                w = "staging" if stage else "live"
                rec(f"J1 [{size}] {w} asks Jellyfin for its videos once", len(hits) == 1, hits)
                if stage: rec(f"J2 [{size}] staging Settings: Jellyfin ✓ (18 Dec ST18: link counts left the page, see slice map Later · Content check)", "Jellyfin \u2713" in pg.evaluate("(document.querySelector('#foot .jf18w')||{}).textContent||''"), foot[:200])
                else: rec(f"J2 [{size}] {w} footer: linked {n_of - 1} of {n_of} titles", f"linked {n_of - 1} of {n_of} titles" in foot, foot[:200])
                if not stage: rec(f"J3 [{size}] the one left out is listed by name", skip and skip in pg.evaluate("[...document.querySelectorAll('.jfst li')].map(l=>l.textContent).join('|')"), skip)
            if True:  # V3.3 live (1 Dec): same checks on live
                if not stage: rec(f"J7 [{size}] {w} Tech: linked {t_of - 1} of {t_of}", f"Tech · linked {t_of - 1} of {t_of} videos" in pg.evaluate("(document.querySelector('.jftech')||{}).textContent||''"), pg.evaluate("(document.querySelector('.jftech')||{}).textContent||''"))
                tr = pg.locator(".p2r:not(.p2empty), .nowc").filter(has_text="GSP").first
                if tr.count():
                    w = pg.evaluate("(()=>{var b=document.querySelector('.jfbar b');return b?b.style.width:''})()")
                    rec(f"J14 [{size}] red bar on the picture shows how far I got (40%)", w == "40%", w)
                    ch = pg.evaluate("(()=>{var e=[...document.querySelectorAll('.nowc, .p2r')].find(x=>/GSP/.test(x.textContent));return e?[...e.querySelectorAll('.bpair .lenb, .bpair .badge')].map(c=>c.textContent):[]})()")
                    pb = pg.evaluate("(()=>{var e=document.querySelector('.nowc');return e&&/GSP/.test(e.textContent)?e.innerText:null})()")
                    rec(f"J15 [{size}] talk: time left (18m of 30m) and E1 shown (V3.6: on the Now watching card the time sits in the Play button)", (len(ch) == 2 and ch[0] == "18m" and ch[1].startswith("E")) or (pb is not None and "18m" in pb and len(ch) == 1 and ch[0].startswith("E")), [ch, pb])
                    pg.evaluate("window.__go=function(u){window.__went=u}"); tr.click(); pg.wait_for_timeout(1200)
                    rec(f"J10 [{size}] a GSP video plays inside (no Infuse, no copy)", pg.evaluate("!!document.getElementById('plov')") and not pg.evaluate("window.__went||''"), pg.evaluate("window.__went||''"))
                    t0 = pg.evaluate("(()=>{var e=[...document.querySelectorAll('.nowc, .p2r')].find(x=>/GSP/.test(x.textContent));if(!e)return '';var t=e.querySelector('.bd b')||e.querySelector('.t');return t?t.textContent:''})()")
                    pg.evaluate("document.querySelector('#plov video').dispatchEvent(new Event('ended'))"); pg.wait_for_timeout(800)
                    tt = pg.evaluate("(document.getElementById('endpop')||document.getElementById('toast')||{}).textContent||''")
                    rec(f"J11 [{size}] a talk played to the end: popup (V3.5) 'watched · Next up', with Undo", "watched" in tt and "Next up:" in tt and "Undo" in tt and pg.evaluate("!!document.getElementById('endpop')"), tt)
                    t1 = pg.evaluate("(()=>{var e=[...document.querySelectorAll('.nowc, .p2r')].find(x=>/GSP/.test(x.textContent));if(!e)return '';var t=e.querySelector('.bd b')||e.querySelector('.t');return t?t.textContent:''})()")
                    rec(f"J12 [{size}] the GSP channel moved to the next video", bool(t0) and t1 != t0, (t0, t1))
                    pg.evaluate("(document.querySelector('#endpop .epft button')||document.querySelector('#toast .undo')).click()"); pg.wait_for_timeout(500)
                    rec(f"J13 [{size}] Undo puts the channel back", pg.evaluate("(()=>{var e=[...document.querySelectorAll('.nowc, .p2r')].find(x=>/GSP/.test(x.textContent));if(!e)return '';var t=e.querySelector('.bd b')||e.querySelector('.t');return t?t.textContent:''})()") == t0)
                else: rec(f"J10 [{size}] a GSP row on Watching to tap", False)
                if not stage: rec(f"J8 [{size}] the Tech video left out is listed by its path", tskip and tskip in pg.evaluate("[...document.querySelectorAll('.jftechmiss li')].map(l=>l.textContent).join('|')"), tskip)
            else:
                rec(f"J9 [{size}] live: no Tech batch line yet", "Tech batch" not in foot)
            rec(f"J6 [{size}] no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
