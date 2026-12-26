# Fast area test (30 Nov): picture badge shows time only; the episode (S1 E11) goes in the line under the title, Watching + Next (staging)
# layer: e2e
# 9 Dec: label line now small caps on top of the title (V3-Fix2 item 10), so text checks ignore case
import os; __file__ = os.path.abspath(__file__)
import libpin  # 26 Dec: a few series pinned, so the test does not change with what Javier watches
exec(open(os.path.join(os.path.dirname(__file__), 'slotskit.py')).read().split('with sync_playwright')[0])
def btn(pg, label): pg.evaluate("l=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim().startsWith(l)||[...b.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join('').trim().startsWith(l))?.click()", label); pg.wait_for_timeout(250)
RETIRED = {'E4', 'E13'}
# 3 Dec (V3.7 test repair): checks of the 30 Nov mockup switchers (&nw, &toccard, &focus, &ep) were overtaken by the V3.6 look
# (white / amber outline, Play · time button). They stay listed as RETIRED, not counted; the shipped look is checked below and in wv36.py.
_rec0 = rec
def rec(n, ok, d=""):
    if n.split(" ")[0] in RETIRED: print("RETIRED " + n); return
    _rec0(n, ok, d)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ["?staging&ep", "?staging", ""]:
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/api.trakt.tv/**", lambda r: r.abort()); libpin.pin(pg); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_selector(".p2list")
        pg.evaluate(SEED, LISTS); pg.reload(); pg.wait_for_selector(".p2list"); pg.wait_for_timeout(300); tag = "[phone" + ({"?staging&ep": " &ep]", "?staging": " staging]", "": " live]"}[q])
        row = lambda id: pg.evaluate("id=>{const d=document.querySelector('.p2list [data-id=\"'+id+'\"]'); return d ? [d.querySelector('.badge')?.textContent||'', d.innerText] : null}", id)
        mu = row("i:tv|Murder She Wrote")
        if q == "?staging&ep":
            two = lambda id: pg.evaluate("id=>{const d=document.querySelector('[data-id=\"'+id+'\"]'); return d ? [...d.querySelectorAll('.badge')].map(b=>b.textContent+'|'+(b.classList.contains('epb')?'L':'R')) : null}", id)
            bt = lambda id: pg.evaluate("id=>{const d=document.querySelector('.p2list [data-id=\"'+id+'\"]'); return d ? [[...d.querySelectorAll('.badge')].map(b=>b.textContent), d.innerText] : null}", id)
            pg.click("#nwsw.epsw button >> nth=4"); pg.wait_for_timeout(300); w = bt("i:tv|Murder She Wrote"); rec(f"E11 {tag} Split by page: Watching shows time only, episode under the title", w and w[0] == ["45m"] and "S1 E11 \u00b7 Murder, She Wrote".lower() in w[1].lower(), w)
            btn(pg, "Next"); btn(pg, "Series"); n = bt("i:tv|Murder She Wrote"); rec(f"E12 {tag} Split by page: Next shows the episode chip only", n and n[0] == ["S1 E11"] and "S1 E11 \u00b7" not in n[1], n); pg.screenshot(path="/tmp/ep_split_n.png")
            btn(pg, "Watching"); pg.click("#nwsw.epsw button >> nth=5"); pg.wait_for_timeout(300); w = bt("i:tv|Murder She Wrote")
            rec(f"E13 {tag} Side by side: both chips together on the right", w and w[0] == ["45m", "S1 E11"] and pg.evaluate("(()=>{const d=document.querySelector('.p2list [data-id=\"i:tv|Murder She Wrote\"] .bpair');const p=d.parentElement.getBoundingClientRect(),r=d.getBoundingClientRect();return r.left>p.left+p.width/2})()"), w)
            pg.screenshot(path="/tmp/ep_side_w.png", full_page=True); btn(pg, "Next"); btn(pg, "Series"); n = bt("i:tv|Murder She Wrote"); rec(f"E14 {tag} Side by side: Next shows the episode chip only", n and n[0] == ["S1 E11"], n)
            btn(pg, "Watching"); pg.click("#nwsw.epsw button >> nth=3"); pg.wait_for_timeout(300)
            t4 = two("i:tv|Murder She Wrote"); rec(f"E9 {tag} Time left: time left, episode right", t4 and "45m|L" in t4 and "S1 E11|R" in t4 and len(t4) == 2, t4)
            pg.screenshot(path="/tmp/ep_tl_w.png", full_page=True); btn(pg, "Next"); btn(pg, "Series"); t5 = two("i:tv|Murder She Wrote"); rec(f"E10 {tag} Next: time left, episode right", t5 and "45m|L" in t5 and "S1 E11|R" in t5, t5); pg.screenshot(path="/tmp/ep_tl_n.png")
            btn(pg, "Watching"); pg.click("#nwsw.epsw button >> nth=2"); pg.wait_for_timeout(300)
            t2 = two("i:tv|Murder She Wrote"); rec(f"E7 {tag} Episode left: episode left, time right", sorted(t2 or []) == sorted(["S1 E11|L", "45m|R"]) or (t2 and "S1 E11|L" in t2 and len(t2) == 2), t2)
            pg.screenshot(path="/tmp/ep_two_w.png", full_page=True)
            btn(pg, "Next"); btn(pg, "Series"); t3 = two("i:tv|Murder She Wrote"); rec(f"E8 {tag} Next: two chips too", t3 and "S1 E11|L" in t3 and len(t3) == 2, t3); pg.screenshot(path="/tmp/ep_two_n.png")
            btn(pg, "Watching"); pg.click("#nwsw.epsw button >> nth=1"); pg.wait_for_timeout(300); mu = row("i:tv|Murder She Wrote")
            rec(f"E1 {tag} Watching: series badge has no episode, just time", mu and "S1" not in mu[0] and "E11" not in mu[0] and mu[0] != "", mu)
            rec(f"E2 {tag} Watching: line under the title reads 'S1 E11 · Murder, She Wrote'", mu and "S1 E11 · Murder, She Wrote".lower() in mu[1].lower(), mu)
            jp = row("i:doc|5- Japan/Begin Japanology (2000)"); rec(f"E3 {tag} Watching: docs too ('S3 E15 · Begin Japanology', badge 28m)", jp and "S3 E15 · Begin Japanology".lower() in jp[1].lower() and jp[0] == "28m", jp)
            pg.screenshot(path="/tmp/ep_w.png", full_page=True); pg.evaluate("sessionStorage.setItem('epsw4','1')")
            btn(pg, "Next"); btn(pg, "Series"); n = pg.evaluate("(()=>{const d=document.querySelector('.p2list [data-id=\"i:tv|Murder She Wrote\"]'); return d ? [d.querySelector('.badge')?.textContent||'', d.innerText] : null})()")
            rec(f"E4 {tag} Next: same rule (time-only badge, episode under the title)", n and "E11" not in n[0] and "S1 E11" in n[1], n)
            pg.screenshot(path="/tmp/ep_n.png")
        elif q == "?staging":
            w = pg.evaluate("(()=>{const d=document.querySelector('.p2list [data-id=\"i:tv|Murder She Wrote\"]'); return [...d.querySelectorAll('.badge')].map(b=>b.textContent)})()")
            rec(f"E15 {tag} plain staging: Side by side on Watching (time, then episode)", w == ["45m", "S1 E11"], w)
            btn(pg, "Next"); btn(pg, "Series"); n = pg.evaluate("(()=>{const d=document.querySelector('.p2list [data-id=\"i:tv|Murder She Wrote\"]'); return [...d.querySelectorAll('.badge')].map(b=>b.textContent)})()")
            rec(f"E16 {tag} plain staging: Next shows the episode chip only", n == ["S1 E11"], n)
        else:
            lv = pg.evaluate("(()=>{const d=document.querySelector('.p2list [data-id=\"i:tv|Murder She Wrote\"]'); return [...d.querySelectorAll('.badge')].map(b=>b.textContent)})()")
            rec(f"E5 {tag} live (30 Nov): Side by side on Watching (time, then episode)", lv == ["45m", "S1 E11"], lv)
        rec(f"E6 {tag} no page errors", not errs, errs); pg.close()
    b.close()
print(f"{sum(R)}/{len(R)} passed")
