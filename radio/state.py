# Podcasts V1.2 (6 Dec): where each person stopped in each Founders episode, and which ones they played.
# Kept on Whatbox, one file per Jellyfin user, so iPhone and Mac match and Chrissi's places stay apart from mine.
# Shape: {"p": {episode id: {"t": seconds, "at": ms}}, "played": {episode id: {"on": true/false, "at": ms}},
#         "lists": {"now": [episode ids], "back": [episode ids], "at": ms},   (V1.3: Now box and Backlog)
#         "pts": {device: {"YYYY-MM-DD": {"g": seconds, "f": seconds, "gf": seconds, "tv": seconds, "fo": seconds}}},   (V1.4: listening minutes for the fire balance)
#         "sl": {show id: {"now": [...], "back": [...], "at": ms}}}   (V2.3: each other show's Now box and Backlog; newest change per show wins)
#         "lock": {"on": true/false, "at": ms}   (26 Dec: fun is locked at 🔥 −40 until 0; newest change wins; missing until the first lock)
#         "star": {episode id: {"on": true/false, "at": ms}}   (21 Dec: my favourite episodes; newest save per episode wins)
#         "books": {book id: {"done": chapters, "got": points, "from": "YYYY-MM-DD", "at": ms}}   (27 Dec: Library; newest save per book wins; missing until the first tick)
#         "move": {id: {"k": "m"/"r", "n": points, "day": "YYYY-MM-DD", "at": ms}}   (27 Dec: reading points moved to movies or Radio; one per run of taps, n = 0 after Undo; newest save per id wins; missing until the first)
# pts: each device only ever adds to its own counts, so merging takes the bigger number per device and day.
# Two devices can save in any order: for each episode the newest save (largest "at") wins; for the lists, the newest change wins.
import threading, json, os, re


def empty():
    return {"p": {}, "played": {}, "lists": {"now": [], "back": [], "at": 0}, "pts": {}, "sl": {}, "star": {}}


def clean_lists(l):
    out = {"now": [], "back": [], "at": 0}
    if not isinstance(l, dict) or not isinstance(l.get("at"), (int, float)):
        return out
    seen = set()
    for k in ("now", "back"):
        for x in l.get(k) or []:
            if isinstance(x, str) and x not in seen and len(out[k]) < 500:
                seen.add(x); out[k].append(x[:300])  # an episode sits in one list only
    out["at"] = int(l["at"])
    return out


def clean(s):
    """Keep only the known shape; drop anything else a device sends."""
    out = empty()
    if not isinstance(s, dict):
        return out
    for k, v in (s.get("p") or {}).items():
        if isinstance(v, dict) and isinstance(v.get("t"), (int, float)) and isinstance(v.get("at"), (int, float)) and v["t"] >= 0:
            out["p"][str(k)[:300]] = {"t": round(float(v["t"]), 1), "at": int(v["at"])}
    for part in ("played", "star"):
        for k, v in (s.get(part) or {}).items():
            if isinstance(v, dict) and isinstance(v.get("on"), bool) and isinstance(v.get("at"), (int, float)):
                out[part][str(k)[:300]] = {"on": v["on"], "at": int(v["at"])}
    out["lists"] = clean_lists(s.get("lists"))
    k = s.get("lock")
    if isinstance(k, dict) and isinstance(k.get("on"), bool) and isinstance(k.get("at"), (int, float)):
        out["lock"] = {"on": k["on"], "at": int(k["at"])}
    for k, v in list((s.get("books") if isinstance(s.get("books"), dict) else {}).items())[:200]:
        if re.match(r"^[a-z0-9-]{1,60}$", str(k)) and isinstance(v, dict) and all(isinstance(v.get(x), int) and not isinstance(v.get(x), bool) and v[x] >= 0 for x in ("done", "got", "at")) and v["done"] <= 500 and v["got"] <= 100000 and re.match(r"^\d{4}-\d{2}-\d{2}$", str(v.get("from"))):
            out.setdefault("books", {})[str(k)] = {"done": v["done"], "got": v["got"], "from": v["from"], "at": v["at"]}
    for k, v in list((s.get("move") if isinstance(s.get("move"), dict) else {}).items())[-3000:]:
        if re.match(r"^[A-Za-z0-9_-]{1,80}$", str(k)) and isinstance(v, dict) and v.get("k") in ("m", "r") and all(isinstance(v.get(x), int) and not isinstance(v.get(x), bool) and v[x] >= 0 for x in ("n", "at")) and v["n"] <= 100000 and re.match(r"^\d{4}-\d{2}-\d{2}$", str(v.get("day"))):
            out.setdefault("move", {})[str(k)] = {"k": v["k"], "n": v["n"], "day": v["day"], "at": v["at"]}
    sl = s.get("sl")
    if isinstance(sl, dict):
        for sid, l in list(sl.items())[:30]:
            if re.match(r"^[a-z0-9]{1,20}$", str(sid)):
                out["sl"][str(sid)] = clean_lists(l)
    for dev, days in list((s.get("pts") or {}).items())[:20]:
        if not isinstance(days, dict) or not re.match(r"^[A-Za-z0-9_-]{1,40}$", str(dev)):
            continue
        for day, v in list(days.items())[-400:]:
            if re.match(r"^\d{4}-\d{2}-\d{2}$", str(day)) and isinstance(v, dict):
                g, f, gf, tv, fo = v.get("g", 0), v.get("f", 0), v.get("gf", 0), v.get("tv", 0), v.get("fo", 0)
                if all(isinstance(x, (int, float)) and 0 <= x <= 86400 for x in (g, f, gf, tv, fo)):
                    out["pts"].setdefault(str(dev), {})[str(day)] = dict({"g": int(g), "f": int(f)}, **({"gf": int(gf)} if gf else {}), **({"tv": int(tv)} if tv else {}), **({"fo": int(fo)} if fo else {}))  # 12 Dec: gf = Tech-Chill seconds (+1 a minute); 22 Dec: tv = Tech video seconds; 24 Dec: fo = Founders seconds, a part of g
    return out


def merge(a, b):
    """Both states into one; per episode the newer save wins."""
    a, b = clean(a), clean(b)
    out = empty()
    for part in ("p", "played", "star"):
        for k in set(a[part]) | set(b[part]):
            x, y = a[part].get(k), b[part].get(k)
            out[part][k] = x if y is None or (x is not None and x["at"] >= y["at"]) else y
    out["lists"] = a["lists"] if a["lists"]["at"] >= b["lists"]["at"] else b["lists"]
    ks = [x["lock"] for x in (a, b) if "lock" in x]
    if ks:
        out["lock"] = max(ks, key=lambda x: x["at"])
    for part in ("books", "move"):
        A, B = a.get(part, {}), b.get(part, {})
        if A or B:
            out[part] = {k: max((x[k] for x in (A, B) if k in x), key=lambda x: x["at"]) for k in list(A) + [k for k in B if k not in A]}
    for sid in set(a["sl"]) | set(b["sl"]):
        x, y = a["sl"].get(sid), b["sl"].get(sid)
        out["sl"][sid] = x if y is None or (x is not None and x["at"] >= y["at"]) else y
    for dev in set(a["pts"]) | set(b["pts"]):
        A, B = a["pts"].get(dev, {}), b["pts"].get(dev, {})
        out["pts"][dev] = {d: {k: max(A.get(d, {}).get(k, 0), B.get(d, {}).get(k, 0)) for k in ("g", "f", "gf", "tv", "fo") if k in ("g", "f") or A.get(d, {}).get(k) or B.get(d, {}).get(k)} for d in set(A) | set(B)}  # gf only when there is some
    return out


def path_for(root, user_id):
    uid = re.sub(r"[^A-Za-z0-9-]", "", user_id or "")
    if not uid:
        raise ValueError("no user")
    return os.path.join(root, uid + ".json")


def load(root, user_id):
    try:
        with open(path_for(root, user_id)) as f:
            return clean(json.load(f))
    except (OSError, ValueError):
        return empty()


_LOCK = threading.Lock()  # 7 Dec: two saves at once used to share one temp file (one failed) and could merge over each other


def save(root, user_id, incoming):
    """Merge what a device sends into what's stored, write it, return the merged state. One save at a time."""
    os.makedirs(root, exist_ok=True)
    with _LOCK:
        m = merge(load(root, user_id), incoming)
        p = path_for(root, user_id)
        tmp = "%s.%d.%d.tmp" % (p, os.getpid(), threading.get_ident())
        with open(tmp, "w") as f:
            json.dump(m, f, separators=(",", ":"))
        os.replace(tmp, p)
    return m
