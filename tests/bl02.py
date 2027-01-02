# layer: e2e
# BL02 (staging 2 Jan 2027, Javier's go 11:30): his Library page is the source of the app's books, through data/books.json. Live follows the flag.
import os, sys, time, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import radiofounders_kit as K
R = []; T0 = time.time(); Z = "\U0001F4A5"; LIVE = "var BL02 = true" in open(os.path.join(K.ROOT, "index.html"), encoding="utf-8").read()
def rec(n, ok, d=""): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else "  " + str(d)))
D = json.load(open(os.path.join(K.ROOT, "data/books.json"), encoding="utf-8")); raw = json.dumps(D).lower()
rec("the public file has no Dropbox link, no highlights", "dropbox" not in raw and "highlight" not in raw and set(k for b in D["books"] for k in b) <= {"id", "title", "author", "cover", "status", "start", "days", "doc"})
rec("every cover exists", all(os.path.exists(os.path.join(K.ROOT, b["cover"])) for b in D["books"]))
SEED = {"books": {"rules-of-flow": {"done": 27, "got": 198, "from": "2027-01-01", "at": 5}}}
names = lambda pg: pg.evaluate("[...document.querySelectorAll('#lbf .lbr h2,#lbf .lbc h2')].map(e=>e.textContent)")
tab = lambda pg, k: (pg.locator("#lbf nav [data-tab=%s]" % k).click(), pg.wait_for_timeout(250))
txt = lambda pg: pg.locator("#lbf .lbs").inner_text()
want = lambda s, d=D: [b["title"] for b in d["books"] if b.get("status") == s]
def openlib(pg): pg.evaluate("(()=>{var o=document.getElementById('rdf');if(o)o.hidden=true})()"); pg.wait_for_timeout(200); x = pg.locator(".nowlbl .rdc").bounding_box(); pg.mouse.click(x["x"] + x["width"] / 2, x["y"] + x["height"] / 2); pg.locator("#lbm [data-go=lib]").click(); pg.wait_for_timeout(600)
def lib(b, q, books, seed=SEED): K.BOOKS = books; pg, errs = K.go(b, q, seed=seed, fresh=True); pg.clock.set_fixed_time("2027-01-02T15:00:00"); openlib(pg); return pg, errs
with K.sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for q in ("?staging", ""):
        nm = (q or "live") + ": "; pg, errs = lib(b, q, "file")
        if not (q or LIVE):
            tab(pg, "read"); rec(nm + "unchanged, The Goal isn't there", names(pg) == ["Goldratt’s Rules of Flow", "Critical Chain"] and "Read \u00b7 89 highlights" in txt(pg), txt(pg)); tab(pg, "next"); rec(nm + "Up Next unchanged", names(pg)[0] == "Critical Chain Project Management" and not errs, (names(pg), errs)); pg.close(); continue
        t = txt(pg); rec(nm + "Reading: as on the page; its goals, Start reading and the points stay", names(pg) == want("Reading") and "0/11" in t and "Start reading" in t and Z + " 198" in t, t); pg.screenshot(path="/tmp/bl1.png")
        pg.locator("#lbf .lbst").click(); pg.wait_for_timeout(300); a = pg.evaluate("[...document.querySelectorAll('#lbf .lbgo a')].map(a=>a.textContent+' '+a.href)"); rec(nm + "after Start: Summary opens its page", a == ["Summary " + [x for x in D["books"] if x.get("status") == "Reading"][0]["doc"]], a); pg.screenshot(path="/tmp/bl2.png")
        tab(pg, "next"); rec(nm + "Up Next: the page's order", names(pg) == want("Up Next"), names(pg)); rec(nm + "Explore Chapter 1 stays, the lines too", "Explore Chapter 1" in txt(pg) and pg.locator("#lbf .rfgrip:visible").count() == len(want("Up Next")), txt(pg)); pg.screenshot(path="/tmp/bl3.png")
        tab(pg, "read"); t = txt(pg); pg.wait_for_timeout(300); pg.screenshot(path="/tmp/bl4.png"); rec(nm + "Read: the page's three, with their days", names(pg) == want("Read") and all(x in t for x in ("Read in 7 days", "Read in 100 days \u00b7 89 highlights", "Read in 125 days", "My notes")), t)
        rec(nm + "every cover loads, nothing wider, no errors", pg.evaluate("[...document.querySelectorAll('#lbf img')].every(i=>i.naturalWidth>200)&&document.documentElement.scrollWidth<=390") and not errs, errs); pg.close()
        # an older drag in the app gives way to the page; a newer one wins
        keys = [x["cover"].split("/")[-1][:-4] for x in D["books"] if x.get("status") == "Up Next"][::-1]
        for at, rev in ((D["orderAt"] - 9, False), (D["orderAt"] + 9, True)):
            s = copy.deepcopy(SEED); s["books"].update({"up-next-" + k: {"done": i, "got": 0, "from": "2027-01-02", "at": at} for i, k in enumerate(keys)}); pg, errs = lib(b, q, "file", s); tab(pg, "next"); w = want("Up Next"); rec(nm + ("a newer drag in the app wins" if rev else "an older drag gives way to the page"), names(pg) == (w[::-1] if rev else w), names(pg)); pg.close()
        # the page changes: Rules of Flow gone, WA is now read with no chapters here, a brand-new book in Reading
        D2 = {"at": D["at"], "orderAt": D["orderAt"], "books": [{"id": "aaaaaaaa", "title": "New One", "author": "A & B", "cover": "covers/books/the-goal.jpg", "status": "Reading", "start": "2027-01-01"}, {"id": "bbbbbbbb", "title": "WA: Project Management by Harmony", "author": "Yuji Kishira", "cover": "covers/books/project-harmony.jpg", "status": "Read", "start": "2027-01-01", "days": 1}]}
        pg, errs = lib(b, q, D2); t = txt(pg); rec(nm + "a dropped book leaves the screen, its points stay", names(pg) == ["New One"] and Z + " 198" in t, t); rec(nm + "a new book without chapters: Day 2, no empty bar", "Day 2" in t and "0/0" not in t and pg.locator("#lbf .lbbar").count() == 0, t)
        tab(pg, "read"); rec(nm + "read in 1 day", names(pg) == [D2["books"][1]["title"]] and "Read in 1 day" in txt(pg) and "1 days" not in txt(pg), txt(pg)); tab(pg, "next"); rec(nm + "empty Up Next, no errors", names(pg) == [] and not errs, errs)
        pg.unroute("**/data/books.json*"); pg.route("**/data/books.json*", lambda r: r.abort()); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("window.scrollTo(0,0)")
        if not pg.evaluate("!!(document.getElementById('lbf')&&!document.getElementById('lbf').hidden)"): openlib(pg)
        tab(pg, "reading"); rec(nm + "no network: the last list is still there", names(pg) == ["New One"], names(pg)); pg.close()
        pg, errs = lib(b, q, None); rec(nm + "no file at all: the list in the code", names(pg) == ["Mastering Flow"] and not errs, names(pg)); pg.close()
        # "Update the app" on his Library page: #lib=<the list>
        import base64
        enc = lambda L: "#lib=" + base64.urlsafe_b64encode(json.dumps(L).encode()).decode().rstrip("="); I = {x["title"]: x["id"] for x in D["books"]}; wa, mfl, rof, cc = I["WA: Project Management by Harmony"], I["Mastering Flow"], I["Goldratt\u2019s Rules of Flow"], I["Critical Chain"]; dc = I["Difficult Conversations (Stone, Patton, Heen)"] if "Difficult Conversations (Stone, Patton, Heen)" in I else I["Difficult Conversations"]
        send = [[rof, 3, "2026-12-26", 7], [cc, 3, "2026-03-03", 100], [mfl, 2, "2027-01-01", 0], [dc, 2, "2027-01-02", 0], [wa, 1, "", 0], ["zzzzzzzz", 1, "", 0], [dc, 9, "<b>", 0]]
        def arrive(h, seed=SEED): K.BOOKS = "file"; pg, errs = K.go(b, (q or "?a=1") + h, seed=seed, fresh=True); return pg, errs
        pg, errs = arrive(enc(send)); d = pg.locator("#rfclr").inner_text(); rec(nm + "asks first, with the numbers; the address is clean again", "Update your books?" in d and "Reading 2 \u00b7 Up Next 1 \u00b7 Read 2" in d and "#" not in pg.evaluate("location.href"), d); pg.screenshot(path="/tmp/bl5.png"); rec(nm + "nothing saved before Yes", not [k for k in K.ST["s"].get("books", {}) if k.startswith("lib-")])
        pg.locator("#rfclr .y").click(); pg.wait_for_timeout(500); s = K.ST["s"]["books"]; rec(nm + "Yes: both books in Reading, points kept", names(pg) == ["Mastering Flow", "Difficult Conversations"] and "Day " in txt(pg) and Z + " 198" in txt(pg), txt(pg)); rec(nm + "saved on Whatbox, only real books", sorted(k for k in s if k.startswith("lib-")) == sorted("lib-" + x for x in (rof, cc, mfl, dc, wa)) and s["rules-of-flow"]["got"] == 198 and s["lib-" + cc]["got"] == 30100, s); pg.screenshot(path="/tmp/bl6.png")
        tab(pg, "next"); rec(nm + "Up Next: only WA now", names(pg) == ["WA: Project Management by Harmony"], names(pg)); tab(pg, "read"); rec(nm + "Read without The Goal, no errors", names(pg) == ["Goldratt\u2019s Rules of Flow", "Critical Chain"] and not errs, (names(pg), errs)); S3 = {"books": dict(s)}; pg.close()
        D3 = dict(D, at=1); pg, errs = lib(b, q, D3, S3); rec(nm + "the other device gets the same list", names(pg) == ["Mastering Flow", "Difficult Conversations"], names(pg)); pg.close()
        pg, errs = lib(b, q, dict(D, at=9999999999999), S3); rec(nm + "a newer file from Claude wins again", names(pg) == ["Mastering Flow"], names(pg)); pg.close()
        pg, errs = arrive(enc(send)); pg.locator("#rfclr .no").click(); pg.wait_for_timeout(200); rec(nm + "No saves nothing", not [k for k in K.ST["s"].get("books", {}) if k.startswith("lib-")] and pg.locator("#rfclr").count() == 0); pg.close()
        pg, errs = arrive("#lib=abc%"); rec(nm + "a broken link does nothing", pg.locator("#rfclr").count() == 0 and not errs, errs); pg.close()
        pg, errs = arrive(""); pg.evaluate("localStorage.removeItem('jf_s')"); pg.evaluate("h=>{location.hash=h}", enc(send)); pg.wait_for_timeout(400); rec(nm + "not signed in: says so, saves nothing", "Sign in first" in pg.locator("#rfclr").inner_text() and not [k for k in K.ST["s"].get("books", {}) if k.startswith("lib-")]); pg.close()
    b.close()
print("%d of %d passed in %.0f s" % (sum(R), len(R), time.time() - T0)); sys.exit(0 if all(R) else 1)
