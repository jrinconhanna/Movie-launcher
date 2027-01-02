#!/usr/bin/env python3
"""Makes data/books.json, the app's list of books, from Javier's Library page (he wants that page to be the source, 2 Jan 2027).
Use: python3 tools/library_books.py <library page .html> <order .json: {"ids": [...], "at": ms}> [now, ms]
All his books go in, so the page's "Update the app" can give any of them a status; id is the book's id on the page. Missing covers are taken from the page.
This repo is public: only titles, covers, status, dates and Doc links go in. Never Dropbox links, notes or highlights."""
import base64, html, json, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVER = {"be078048": "rules-of-flow", "b3ab0204": "critical-chain", "b10e0c84": "the-goal", "ba83983f": "mastering-flow", "bc819474": "critical-chain-pm", "b6a12ec8": "project-harmony"}  # bigger covers, by name; the rest are named by id
def one(p, r):
    m = re.search(p, r, re.S); return html.unescape(re.sub(r"<[^>]+>", "", m[1])).strip() if m else ""
def make(page, order, now=None):
    rows = re.findall(r'<tr data-chip=.*?</tr>', page, re.S); at = {k: i for i, k in enumerate(order["ids"])}; out = []
    assert len(rows) > 40, "this isn't the Library page"
    for n, r in enumerate(rows):
        status = one(r'class="pill st-\w+">(.*?)<', r); i = one(r'data-id="(\w+)"', r); assert re.match(r"^[a-z0-9]{8}$", i) and status in ("", "Read", "Reading", "Up Next"), (i, status)
        c = "covers/books/%s.jpg" % COVER.get(i, i); f = os.path.join(ROOT, c)
        if not os.path.exists(f): open(f, "wb").write(base64.b64decode(re.search(r'class="cov"[^>]*src="data:image/jpeg;base64,([^"]+)"', r)[1]))
        b = {"id": i, "title": one(r'class="bk">(.*?)</span>', r), "author": one(r'class="au">\((.*?)\)</span>', r), "cover": c}
        for k, v in (("status", status), ("start", one(r'<time datetime="(.*?)"', r)), ("days", one(r'data-label="Days"[^>]*>(.*?)</td>', r)), ("doc", one(r'data-label="Doc".*?href="(.*?)"', r))):
            if v: b[k] = int(v) if k == "days" else v
        assert b["title"] and '"' not in b["title"] + b["author"]
        read = "data-read" in r[:200]; out.append((0 if read else 1, n if read else at.get(i, 10000 + n), b))
    d = {"at": now or int(time.time() * 1000), "orderAt": order["at"], "books": [b for _, _, b in sorted(out, key=lambda x: x[:2])]}
    s = json.dumps(d, ensure_ascii=False, indent=1); assert "dropbox" not in s.lower() and "<" not in s; return s + "\n"
if __name__ == "__main__":
    s = make(open(sys.argv[1], encoding="utf-8").read(), json.load(open(sys.argv[2])), int(sys.argv[3]) if len(sys.argv) > 3 else None); open(os.path.join(ROOT, "data/books.json"), "w", encoding="utf-8").write(s); print(len(json.loads(s)["books"]), "books")
