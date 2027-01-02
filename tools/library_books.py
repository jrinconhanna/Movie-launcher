#!/usr/bin/env python3
"""Makes data/books.json, the app's list of books, from Javier's Library page (he wants that page to be the source, 2 Jan 2027).
Use: python3 tools/library_books.py <library page .html> <order .json: {"ids": [...], "at": ms}>
This repo is public: only titles, covers, status, dates and Doc links go in. Never Dropbox links, notes or highlights."""
import html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVER = {"be078048": "rules-of-flow", "b3ab0204": "critical-chain", "b10e0c84": "the-goal", "ba83983f": "mastering-flow", "bc819474": "critical-chain-pm", "b6a12ec8": "project-harmony"}  # a book on the page -> its cover here
def one(p, r):
    m = re.search(p, r, re.S); return html.unescape(re.sub(r"<[^>]+>", "", m[1])).strip() if m else ""
def make(page, order):
    rows = re.findall(r'<tr data-chip=.*?</tr>', page, re.S); at = {k: i for i, k in enumerate(order["ids"])}; out = []
    assert len(rows) > 40, "this isn't the Library page"
    for n, r in enumerate(rows):
        status = one(r'class="pill st-\w+">(.*?)<', r)
        if not status: continue
        i = one(r'data-id="(\w+)"', r); assert i in COVER, "no cover yet for " + one(r'class="bk">(.*?)</span>', r)
        c = "covers/books/%s.jpg" % COVER[i]; assert os.path.exists(os.path.join(ROOT, c)), c; assert status in ("Read", "Reading", "Up Next"), status
        b = {"title": one(r'class="bk">(.*?)</span>', r), "author": one(r'class="au">\((.*?)\)</span>', r), "cover": c, "status": status}
        for k, v in (("start", one(r'<time datetime="(.*?)"', r)), ("days", one(r'data-label="Days"[^>]*>(.*?)</td>', r)), ("doc", one(r'data-label="Doc".*?href="(.*?)"', r))):
            if v: b[k] = int(v) if k == "days" else v
        assert '"' not in b["title"] + b["author"]
        out.append((0 if "data-read" in r[:200] else 1, n if "data-read" in r[:200] else at.get(i, 10000 + n), b))
    d = {"orderAt": order["at"], "books": [b for _, _, b in sorted(out, key=lambda x: x[:2])]}
    s = json.dumps(d, ensure_ascii=False, indent=1); assert "dropbox" not in s.lower() and "<" not in s; return s + "\n"
if __name__ == "__main__":
    s = make(open(sys.argv[1], encoding="utf-8").read(), json.load(open(sys.argv[2]))); open(os.path.join(ROOT, "data/books.json"), "w", encoding="utf-8").write(s); print(s)
