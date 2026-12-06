# Podcasts V1.2 (6 Dec): where each person stopped in each Founders episode, and which ones they played.
# Kept on Whatbox, one file per Jellyfin user, so iPhone and Mac match and Chrissi's places stay apart from mine.
# Shape: {"p": {episode id: {"t": seconds, "at": ms}}, "played": {episode id: {"on": true/false, "at": ms}}}
# Two devices can save in any order: for each episode the newest save (largest "at") wins.
import json, os, re


def empty():
    return {"p": {}, "played": {}}


def clean(s):
    """Keep only the known shape; drop anything else a device sends."""
    out = empty()
    if not isinstance(s, dict):
        return out
    for k, v in (s.get("p") or {}).items():
        if isinstance(v, dict) and isinstance(v.get("t"), (int, float)) and isinstance(v.get("at"), (int, float)) and v["t"] >= 0:
            out["p"][str(k)[:300]] = {"t": round(float(v["t"]), 1), "at": int(v["at"])}
    for k, v in (s.get("played") or {}).items():
        if isinstance(v, dict) and isinstance(v.get("on"), bool) and isinstance(v.get("at"), (int, float)):
            out["played"][str(k)[:300]] = {"on": v["on"], "at": int(v["at"])}
    return out


def merge(a, b):
    """Both states into one; per episode the newer save wins."""
    a, b = clean(a), clean(b)
    out = empty()
    for part in ("p", "played"):
        for k in set(a[part]) | set(b[part]):
            x, y = a[part].get(k), b[part].get(k)
            out[part][k] = x if y is None or (x is not None and x["at"] >= y["at"]) else y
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


def save(root, user_id, incoming):
    """Merge what a device sends into what's stored, write it, return the merged state."""
    os.makedirs(root, exist_ok=True)
    m = merge(load(root, user_id), incoming)
    p = path_for(root, user_id)
    with open(p + ".tmp", "w") as f:
        json.dump(m, f, separators=(",", ":"))
    os.replace(p + ".tmp", p)
    return m
