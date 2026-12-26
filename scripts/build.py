"""Build library.json for the launcher.

Reads data/library.txt (one file path per line, as listed on Whatbox),
groups files into titles, matches each title to TMDB (cached in
data/matches.json, overridable in data/overrides.json), reads watched
status from Trakt, and writes library.json at the repo root.

Needs env vars TMDB_TOKEN (API Read Access Token) and TRAKT_CLIENT_ID.
"""
import datetime
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
TRAKT_USER = os.environ.get("TRAKT_USER", "javierrincon")
VIDEO = (".mp4", ".mkv", ".avi", ".m4v", ".mov")
CAT_RE = re.compile(r"^\d+-\s*")
EP_RE = re.compile(r"S(\d{1,2})E(\d{1,3})|(?<!\d)(\d{1,2})x(\d{2,3})(?!\d)", re.I)


def load(name, default):
    p = os.path.join(DATA, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def save(name, obj, root=False):
    p = os.path.join(ROOT if root else DATA, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def cat_num(s):
    m = re.match(r"^(\d+)-", s)
    return f"{int(m.group(1)):03d}" if m else "999"


def clean_cat(s):
    return CAT_RE.sub("", s).replace(":", " / ").strip()


def title_year(name):
    """'Back to the future (1985).mp4' -> ('Back to the future', 1985)."""
    base = re.sub(r"\.[A-Za-z0-9]{2,4}$", "", name)
    base = re.sub(r"^[^\w(]+", "", base).replace("_", " ").strip()
    m = re.match(r"^(.*?)[\s(\-]*((?:19|20)\d{2})\)?\s*$", base)
    if m and m.group(1).strip():
        return m.group(1).strip(" -"), int(m.group(2))
    m = re.match(r"^(.*?)\s*\(((?:19|20)\d{2})\)", base)
    if m:
        return m.group(1).strip(" -"), int(m.group(2))
    return base.strip(" -"), None


def episode(name):
    m = EP_RE.search(name)
    if not m:
        return None
    s, e = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    return int(s), int(e)


EPF_RE = [re.compile(r"[Ss](\d+)\s*\.?\s*[Ee](\d+)\s*[-\u2219\u00b7:]*\s*(.*)$"), re.compile(r"(\d+)x(\d+)\s*-?\s*(.*)$")]


def ep_file(path):
    """'Show (1984) - 01x02 - Title.mp4', 'Show - S19.E1 \u2219 Title.mp4', 'Season 1/2 - Title.mp4' -> (season, episode, title)."""
    base = re.sub(r"\.\w+$", "", path.rsplit("/", 1)[-1])
    for rx in EPF_RE:
        m = rx.search(base)
        if m:
            return int(m.group(1)), int(m.group(2)), m.group(3)
    m = re.search(r"Season (\d+)/(\d+)\s*-\s*(.*)$", re.sub(r"\.\w+$", "", path))
    return (int(m.group(1)), int(m.group(2)), m.group(3)) if m else None


def ep_match(o, lines, fp):
    """'ok' when at least 90% of the show's files match a TMDB episode (same number, similar title) and every file name has a number; else the reason."""
    import difflib
    path = o["key"].split("|", 1)[1]
    files = [l.strip() for l in lines if ("/" + path + "/") in l and l.strip().lower().endswith(VIDEO)]
    if not os.path.exists(fp):
        return "no TMDB episodes yet"
    seasons = json.load(open(fp, encoding="utf-8")).get("seasons", {})
    tm = {(int(sn), e["e"]): e["name"] for sn in seasons for e in seasons[sn]}
    norm = lambda t: re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()
    ok = num = unread = 0
    for f in files:
        p = ep_file(f)
        if not p:
            unread += 1
            continue
        num += 1
        n = tm.get((p[0], p[1]))
        if n is not None and (not p[2].strip() or difflib.SequenceMatcher(None, norm(p[2]), norm(n)).ratio() > 0.6):
            ok += 1
    if unread:
        return f"{unread} of {len(files)} file names have no episode number"
    if not num or ok / num < 0.9:
        return f"{ok}/{num} episodes match TMDB"
    return "ok"


def group_items(lines):
    """Return dict key -> item skeleton."""
    items = {}

    def add(key, **kw):
        it = items.setdefault(key, dict(key=key, files=0, eps=set(), **kw))
        return it

    for raw in lines:
        path = raw.strip()
        if not path.lower().endswith(VIDEO):
            continue
        parts = path.lstrip("./").split("/")
        fname = parts[-1]
        if parts[:3] == ["z- Other", "1- Movies", "0- Collections"] and len(parts) >= 5:
            # V4.2 piece 1 (5 Dec): Movies > 0- Collections > <Theme> > "Moviename (year).ext" = a movie in that theme.
            # Its own group, "Collections", so pages that don't know themes (mine, live) don't show it; the theme rides in "category".
            theme = clean_cat(parts[3])
            t, y = title_year(fname)
            it = add("movie|" + "/".join(parts[2:]), group="Collections", category=theme,
                     order=cat_num(parts[3]), name=t, year=y, prefer="movie")
        elif parts[:2] == ["z- Other", "1- Movies"] and len(parts) >= 4:
            cat = clean_cat(parts[2])
            t, y = title_year(fname)
            it = add("movie|" + "/".join(parts[2:]), group="Movies", category=cat,
                     order=cat_num(parts[2]), name=t, year=y, prefer="movie")
        elif parts[:2] == ["z- Other", "2- TV Series"] and len(parts) >= 4:
            show = parts[2]
            if show.lower().startswith("z-"):
                continue
            t, y = title_year(show)
            it = add("tv|" + show, group="Series", category="TV series",
                     order="000", name=t, year=y, prefer="tv")
        elif parts[0] == "2- Docu-series" and len(parts) >= 3:
            rest, cat, order = parts[1:], "Docs", []
            while len(rest) > 1 and CAT_RE.match(rest[0]):
                cat = clean_cat(rest[0])
                order.append(cat_num(rest[0]))
                rest = rest[1:]
            if len(rest) == 1:
                t, y = title_year(rest[0])
                key, prefer = "doc|" + "/".join(parts[1:]), "movie"
            elif rest[0].startswith("(") or rest[0].lower().startswith("z-"):
                if len(rest) >= 3 and not rest[1].startswith("("):
                    t, y = title_year(rest[1])
                    key, prefer = "doc|" + "/".join(parts[1:-1]), "tv"
                else:
                    t, y = title_year(rest[-1])
                    key, prefer = "doc|" + "/".join(parts[1:]), "movie"
            else:
                t, y = title_year(rest[0])
                idx = parts.index(rest[0])
                key, prefer = "doc|" + "/".join(parts[1:idx + 1]), "tv"
            it = add(key, group="Docs", category=cat, order=".".join(order) or "999",
                     name=t, year=y, prefer=prefer)
        else:
            continue  # talks (1- Tech) and anything else: not in the MVP
        it["files"] += 1
        ep = episode(fname)
        if ep:
            it["eps"].add(ep)
    return items


LEARN_DIRS = [("1- Tech/2- TOC/1- GSP Series", "GSP Series")]  # V2.3: start with the TOC GSP course only
LEARN_NUM_RE = re.compile(r"^(\d+)[.)\-]\s*")


def learn_items(lines):
    """Other videos for the Learn section: one entry per file, in course order (V2.3)."""
    out = []
    for raw in lines:
        path = raw.strip().lstrip("./")
        if not path.lower().endswith(VIDEO):
            continue
        for folder, course in LEARN_DIRS:
            if path.startswith(folder + "/") and "/" not in path[len(folder) + 1:]:
                fname = path.rsplit("/", 1)[1]
                base = re.sub(r"\.[A-Za-z0-9]{2,4}$", "", fname)
                base = re.sub(r"^[^\w(]+", "", base).strip()  # drops marks like the green tick
                m = LEARN_NUM_RE.match(base)
                n = int(m.group(1)) if m else None
                title = LEARN_NUM_RE.sub("", base).strip() if m else base
                item = {"key": "learn|" + path, "course": course, "n": n, "title": title, "file": fname}
                parts = folder.split("/")
                if len(parts) >= 2:  # e.g. "2- TOC" → category TOC, order 2
                    cm = re.match(r"^(\d+)[-.)]\s*(.*)$", parts[-2])
                    item["category"] = cm.group(2) if cm else parts[-2]
                    item["corder"] = cm.group(1).zfill(3) if cm else ""
                cover = "covers/learn/%s/%s.jpg" % (re.sub(r"[^a-z0-9]+", "-", course.lower()).strip("-"), n)
                if n is not None and os.path.exists(os.path.join(ROOT, cover)):
                    item["cover"] = cover  # V2.3: added by hand; Better: synced from Whatbox
                folder_cover = os.path.dirname(cover) + "/folder.jpg"
                if os.path.exists(os.path.join(ROOT, folder_cover)):
                    item["folder"] = folder_cover
                out.append(item)
    try:
        meta = json.load(open(os.path.join(DATA, "courses.json"), encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    for item in out:
        if meta.get(item["course"], {}).get("year"):
            item["year"] = meta[item["course"]]["year"]  # course facts kept by hand in data/courses.json
    out.sort(key=lambda x: (x["course"], x["n"] is None, x["n"] or 0, x["title"].lower()))
    return out


def tmdb_get(path, params, token):
    url = "https://api.themoviedb.org/3" + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token,
                                               "accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2 + attempt * 2)
                continue
            raise
    return {}


def tmdb_match(it, token):
    order = ["movie", "tv"] if it["prefer"] == "movie" else ["tv", "movie"]
    for kind in order:
        params = {"query": it["name"], "include_adult": "false"}
        if it["year"]:
            params["year" if kind == "movie" else "first_air_date_year"] = it["year"]
        res = tmdb_get("/search/" + kind, params, token).get("results") or []
        if not res and it["year"]:
            params.pop("year", None); params.pop("first_air_date_year", None)
            res = tmdb_get("/search/" + kind, params, token).get("results") or []
        time.sleep(0.05)
        if res:
            r = res[0]
            return {"kind": kind, "tmdb": r["id"],
                    "title": r.get("title") or r.get("name"),
                    "date": r.get("release_date") or r.get("first_air_date") or "",
                    "poster": r.get("poster_path"),
                    "overview": r.get("overview") or ""}
        if it["group"] == "Series":
            break  # TV series folders are never movies
    return None


PREFIX_RE = re.compile(r"^(G4|PBS|BBC|HM|K&G|NFL|NBA|ESPN|HBO|CNN|SI)\b[\s:-]*", re.I)
NOISE_RE = re.compile(r"\[[^\]]*\]|\([^)]*\)|\b(all parts|full|\d+ hour|documentary|doc|vose|subtitulado.*|op-doc)\b|[^\w\s'&.,!-]", re.I)


def full_overviews(cache, token):
    """24 Dec: descriptions used to be cut at 400 characters ("housed in the bod"). Fetch those once more, whole; if TMDB fails, keep the old text and try again next build."""
    for m in cache.values():
        if not m or m.get("full") or len(m.get("overview") or "") != 400:
            continue
        try:
            r = tmdb_get(f"/{m['kind']}/{m['tmdb']}", {}, token)
        except Exception:
            continue
        if (r.get("overview") or "").strip():
            m["overview"] = r["overview"]
            m["full"] = True
        time.sleep(0.05)


def clean_variants(name):
    """Looser search strings for a title the exact search missed."""
    base = re.sub(r"\s+", " ", NOISE_RE.sub(" ", name)).strip(" -")
    out = [base, PREFIX_RE.sub("", base).strip()]
    if " - " in base:
        a, b = base.split(" - ", 1)
        out += [a.strip(), b.strip()]
    seen, res = set(), []
    for v in out:
        if len(v) >= 3 and v.lower() not in seen:
            seen.add(v.lower()); res.append(v)
    return res


def suggest(it, token):
    """Best loose TMDB candidate for an unmatched title, with a similarity score. Never applied automatically."""
    from difflib import SequenceMatcher
    best, vs = None, clean_variants(it["name"])
    ref = PREFIX_RE.sub("", vs[0]).strip().lower() if vs else it["name"].lower()
    for q in vs:
        for kind in ("movie", "tv"):
            for r in (tmdb_get("/search/" + kind, {"query": q, "include_adult": "false"}, token).get("results") or [])[:3]:
                title = r.get("title") or r.get("name") or ""
                score = SequenceMatcher(None, ref, title.lower()).ratio()  # whole name, not the fragment searched
                date = r.get("release_date") or r.get("first_air_date") or ""
                if it["year"] and date[:4] == str(it["year"]):
                    score += 0.15
                if not best or score > best["score"]:
                    best = {"kind": kind, "tmdb": r["id"], "title": title, "date": date, "score": round(min(score, 1), 2)}
            time.sleep(0.05)
    return best


def trakt_get(path, client_id):
    """GET a Trakt list, following pagination (Trakt caps pages at 100 items)."""
    out, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        req = urllib.request.Request(f"https://api.trakt.tv{path}{sep}page={page}&limit=100", headers={
            "Content-Type": "application/json", "trakt-api-version": "2",
            "trakt-api-key": client_id, "User-Agent": "movie-launcher/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
            pages = int(r.headers.get("X-Pagination-Page-Count") or 1)
        out.extend(data)
        if page >= pages or not data:
            return out
        page += 1
        time.sleep(0.3)


def merge_watched(store, films, eps):
    """Add Trakt's newest plays to the saved list. A play this build added before, that is gone from the newest plays
    although it is recent enough to be there, was undone in Trakt: take it off again. Returns (new, taken off)."""
    added, new, off = store.setdefault("added", {}), 0, 0
    for kind, plays in (("m", films), ("e", eps)):
        now, oldest = {}, None
        for h in plays:
            at = h.get("watched_at") or ""
            tid = (h.get("movie" if kind == "m" else "show") or {}).get("ids", {}).get("tmdb")
            ep = h.get("episode") or {}
            oldest = min(oldest or at, at)
            if not tid or (kind == "e" and (ep.get("season") is None or ep.get("number") is None)):
                continue
            k = f"m:{tid}" if kind == "m" else f"e:{tid}:{ep['season']}:{ep['number']}"
            now[k] = max(now.get(k, ""), at)
        for k, at in now.items():
            if _watched(store, k):
                if k in added:
                    added[k] = at
            else:
                _watched(store, k, True); added[k] = at; new += 1
        for k in [x for x in added if x[0] == kind and x not in now]:
            if oldest and added[k] > oldest:
                _watched(store, k, False); off += 1
            del added[k]  # older than the newest plays: it stays for good
    return new, off


def _watched(store, k, put=None):
    p = k.split(":")
    if p[0] == "m":
        l, v = store["movies"], int(p[1])
    else:
        l, v = store["shows"].setdefault(p[1], {}).setdefault(p[2], []), int(p[3])
    if put is None:
        r = v in l
    elif put:
        l.append(v); l.sort(); r = True
    else:
        l.remove(v); r = False
    if p[0] == "e" and not l:
        del store["shows"][p[1]][p[2]]
        if not store["shows"][p[1]]:
            del store["shows"][p[1]]
    return r


def main():
    token, client = os.environ.get("TMDB_TOKEN"), os.environ.get("TRAKT_CLIENT_ID")
    if not token:
        sys.exit("TMDB_TOKEN is not set")
    with open(os.path.join(DATA, "library.txt"), encoding="utf-8") as f:
        lines = f.readlines()
    items = group_items(lines)
    learn = learn_items(lines)
    tf = os.path.join(DATA, "tech-files.txt")
    if os.path.exists(tf):  # V2.4: real list from Whatbox (tech_sync.py); shown behind ?v24 for now
        from tech import tech_items
        for it in tech_items(open(tf, encoding="utf-8").readlines()):
            it.pop("src_cover", None); it.pop("src_folder", None); it.pop("src_fcov", None); it.pop("src_frame", None); it.pop("frame_at", None)
            if it.get("frame") and not os.path.exists(os.path.join(ROOT, it["frame"])): it.pop("frame")
            it.pop("src_sframe", None); it.pop("sframe_at", None)
            if it.get("sframe") and not os.path.exists(os.path.join(ROOT, it["sframe"])): it.pop("sframe")
            it["fcov"] = [c if c and os.path.exists(os.path.join(ROOT, c)) else None for c in it.get("fcov", [])]
            if it.get("cover") and not os.path.exists(os.path.join(ROOT, it["cover"])): it.pop("cover")
            if it.get("folder") and not os.path.exists(os.path.join(ROOT, it["folder"])): it.pop("folder")
            learn.append(it)
        desc = load("descriptions.json", {})  # 18 Nov: short researched descriptions, keyed by video id
        for x in learn:
            if x.get("id") in desc: x["ov"] = desc[x["id"]]
        cmeta = load("courses.json", {})  # 9 Dec (Javier): the Tech entries get the hand-kept course year too (GSP Series = 1999), so Watching can show it
        for x in learn:
            if x.get("v24") and not x.get("year") and cmeta.get(x.get("course"), {}).get("year"): x["year"] = cmeta[x["course"]]["year"]
        newc = {x["course"] for x in learn if x.get("v24")}
        for x in learn:  # V2.3 course now read from Whatbox (GSP Series): the old entry only shows in ?v23
            if not x.get("v24") and x["course"] in newc: x["old"] = True
        learn.sort(key=lambda x: (x.get("corder", ""), x.get("cord", "")))  # stable: keeps each course's own order
    cache, overrides = load("matches.json", {}), load("overrides.json", {})
    videos = set(load("videos.json", []))  # unmatched keys that are videos, not TMDB titles
    # overrides only need {"kind": "movie"|"tv", "tmdb": id}; fill in title, poster etc. from TMDB
    for key, ov in overrides.items():
        if ov and "title" not in ov:
            r = tmdb_get(f"/{ov['kind']}/{ov['tmdb']}", {}, token)
            ov.update({"title": r.get("title") or r.get("name") or key,
                       "date": r.get("release_date") or r.get("first_air_date") or "",
                       "poster": r.get("poster_path"), "overview": r.get("overview") or ""})

    looked_up = 0
    for key, it in items.items():
        if key in overrides:
            continue
        if key not in cache or cache[key] is None and it.get("retry"):
            cache[key] = tmdb_match(it, token)
            looked_up += 1
    # forget cached matches for files that are gone
    cache = {k: v for k, v in cache.items() if k in items}
    full_overviews(cache, token)
    save("matches.json", cache)
    print(f"{len(items)} titles, {looked_up} looked up on TMDB")

    # 26 Dec (Movies Bugs 19): since 10 Dec Trakt gives a build that isn't signed in only the newest 25 plays, so the full list is kept here and new plays are added to it
    store = load("watched.json", {"movies": [], "shows": {}, "added": {}})
    if client:
        try:
            films = trakt_get(f"/users/{TRAKT_USER}/history/movies", client)
            eps_ = trakt_get(f"/users/{TRAKT_USER}/history/episodes", client)
            n = merge_watched(store, films, eps_)
            save("watched.json", store)
            print(f"Trakt: {n[0]} new, {n[1]} taken off")
        except Exception as e:  # keep building with the list we have
            print("Trakt failed, using the saved list:", e)
    watched_movies = set(store["movies"])
    watched_eps = {int(t): {(int(sn), e) for sn, es in v.items() for e in es} for t, v in store["shows"].items()}
    watched_shows = set(watched_eps)
    print(f"Watched: {len(watched_movies)} films, {len(watched_shows)} shows, {sum(len(v) for v in watched_eps.values())} episodes")

    epc = load("epcounts.json", {})
    def ep_total(tid):
        c = epc.get(str(tid))
        if c and c.get("at", "") > (datetime.datetime.utcnow() - datetime.timedelta(days=7)).isoformat():
            return c["n"]
        try:
            r = tmdb_get(f"/tv/{tid}", {}, token)
            n = sum(s.get("episode_count", 0) for s in r.get("seasons", []) if s.get("season_number", 0) > 0)
            epc[str(tid)] = {"n": n, "at": datetime.datetime.utcnow().isoformat()}
            return n
        except Exception as e:
            print("TMDB episode count failed:", tid, e)
            return c["n"] if c else None

    stills = load("stills.json", {})  # next episode per show: {tid: {"k": seen-signature, "at": iso, "ep": {...}}}
    def next_ep(tid, seen, files):
        """The next episode to watch and its TMDB still (V2.4.2: Next shows the picture of what plays next)."""
        sig = f"v4:{len(seen)}:{max(seen) if seen else ''}:{len(files)}"
        c = stills.get(str(tid))
        if c and c.get("k") == sig and c.get("at", "") > (datetime.datetime.utcnow() - datetime.timedelta(days=30)).isoformat():
            return c["ep"]
        try:
            if files:
                left = sorted(e for e in files if e not in seen and e[0] > 0) or sorted(e for e in files if e not in seen)
                last = max((e for e in files if e in seen), default=None)  # carry on after the last one watched
                after = [e for e in left if last and e > last]
                left = after or left
                if not left:
                    return None
                s0, e0 = left[0]
                eps = tmdb_get(f"/tv/{tid}/season/{s0}", {}, token).get("episodes") or []
                ep = next((x for x in eps if x.get("episode_number") == e0), None)
            else:
                s0 = max((e[0] for e in seen if e[0] > 0), default=1)
                ep = None
                for sn in (s0, s0 + 1):
                    eps = tmdb_get(f"/tv/{tid}/season/{sn}", {}, token).get("episodes") or []
                    ep = next((x for x in eps if (sn, x.get("episode_number")) not in seen), None)
                    if ep:
                        break
                if not ep:
                    return None
                s0, e0 = ep.get("season_number", s0), ep.get("episode_number")
            r = {"s": s0, "e": e0, "name": (ep or {}).get("name") or "", "still": (ep or {}).get("still_path"), "rt": (ep or {}).get("runtime") or None,  # rt: episode length in minutes (V2.4.2 Total length)
                 "sn": len([x for x in eps if x.get("episode_number")]) or None, "sw": len({e for (s, e) in seen if s == s0})}  # season count (V2.4.2): episodes in this season, watched in it
            stills[str(tid)] = {"k": sig, "at": datetime.datetime.utcnow().isoformat(), "ep": r}
            return r
        except Exception as e:
            print("TMDB next episode failed:", tid, e)
            return c["ep"] if c else None

    runtimes = load("runtimes.json", {})  # movie length in minutes, {tmdb: min}; fetched once (V2.4.2 Total length)
    def movie_rt(tid):
        k = str(tid)
        if k in runtimes and runtimes[k] is not None:
            return runtimes[k]
        try:
            runtimes[k] = tmdb_get(f"/movie/{tid}", {}, token).get("runtime") or None
            time.sleep(0.03)
        except Exception as e:
            print("TMDB runtime failed:", tid, e)
            runtimes.setdefault(k, None)
        return runtimes[k]

    out, unmatched = [], []
    sugg = load("suggestions.json", {})  # cached loose-search candidates, checked by hand before use
    for key, it in sorted(items.items()):
        m = overrides.get(key, cache.get(key))
        if not m:
            if key not in sugg:
                sugg[key] = suggest(it, token)
            s = sugg[key] if sugg[key] and sugg[key]["score"] >= 0.75 else None
            unmatched.append({"key": key, "group": it["group"], "category": it["category"],
                              "name": it["name"], "year": it["year"], "video": key in videos and not s,
                              "suggest": s})
            continue
        status, prog = "unwatched", None
        if m["kind"] == "movie":
            if m["tmdb"] in watched_movies:
                status = "watched"
        else:
            seen = watched_eps.get(m["tmdb"], set())
            if it["eps"]:
                done = len(it["eps"] & seen)
                prog = [done, len(it["eps"])]
                status = "watched" if done == len(it["eps"]) else ("progress" if done else "unwatched")
            elif m["tmdb"] in watched_shows:
                # no episode files listed: compare with TMDB's episode count (specials left out)
                total = ep_total(m["tmdb"])
                done = len({e for e in seen if e[0] > 0})
                if total:
                    prog = [min(done, total), total]
                    status = "watched" if done >= total else "progress"
                else:
                    status = "progress"
        out.append({"key": key, "group": it["group"], "category": it["category"], "order": it["order"],
                    "kind": m["kind"], "tmdb": m["tmdb"], "title": m["title"],
                    "date": m["date"], "poster": m["poster"], "overview": m["overview"],
                    "status": status, "progress": prog, "files": it["files"]})
        if m["kind"] == "movie":
            rt = movie_rt(m["tmdb"])
            if rt:
                out[-1]["rt"] = rt
        if m["kind"] == "tv" and status != "watched":
            nx = next_ep(m["tmdb"], watched_eps.get(m["tmdb"], set()), it["eps"])
            if nx:
                out[-1]["next_ep"] = nx

    # V2.4.2 series page: every season's episodes per show on Watching/Next (picture, name, description, length, rating), refreshed weekly
    epdir = os.path.join(ROOT, "eps"); os.makedirs(epdir, exist_ok=True)
    week = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).isoformat()
    for o in out:
        if o["kind"] != "tv":  # 17 Nov: every series (was only those with a next episode), so each can be checked
            continue
        fp = os.path.join(epdir, f'{o["tmdb"]}.json')
        try:
            if os.path.exists(fp) and json.load(open(fp, encoding="utf-8")).get("at", "") > week:
                continue
            show = tmdb_get(f'/tv/{o["tmdb"]}', {}, token)
            seasons = {}
            for sn in sorted(x.get("season_number", 0) for x in show.get("seasons", [])):
                if sn <= 0:
                    continue
                eps = tmdb_get(f'/tv/{o["tmdb"]}/season/{sn}', {}, token).get("episodes") or []
                seasons[str(sn)] = [{"e": x.get("episode_number"), "name": x.get("name") or "", "ov": (x.get("overview") or "")[:2000],
                                     "still": x.get("still_path"), "rt": x.get("runtime"), "vote": round(x.get("vote_average") or 0, 1), "air": x.get("air_date") or ""}
                                    for x in eps if x.get("episode_number")]
                time.sleep(0.03)
            with open(fp, "w", encoding="utf-8") as f:
                json.dump({"at": datetime.datetime.utcnow().isoformat(), "tmdb": o["tmdb"], "title": o["title"], "seasons": seasons}, f, ensure_ascii=False)
        except Exception as e:
            print("TMDB seasons failed:", o["tmdb"], e)

    # 17 Nov (V2.4.2, Series that match TMDB · Good): compare my episode files with TMDB's episodes;
    # matched shows get the series page, the rest go to "To check" with the reason.
    for o in out:
        if o["kind"] != "tv":
            continue
        o["epm"] = ep_match(o, lines, os.path.join(epdir, f'{o["tmdb"]}.json'))

    save("epcounts.json", epc)
    save("runtimes.json", {k: v for k, v in runtimes.items() if v})
    save("stills.json", {k: v for k, v in stills.items() if int(k) in {o["tmdb"] for o in out}})
    save("suggestions.json", {k: v for k, v in sugg.items() if k in items})
    save("library.json", {"updated": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                          "items": out, "unmatched": unmatched, "learn": learn}, root=True)
    print(f"{len(out)} matched, {len(unmatched)} unmatched, {len(learn)} learn videos")


if __name__ == "__main__":
    main()
