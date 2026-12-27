# layer: unit
# Podcasts V1.2 (6 Dec): places and played marks kept on Whatbox per Jellyfin user; newest save wins; a bad key is refused.
# Run: python3 tests/unit/radiostate_test.py
import json, os, sys, tempfile, threading, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "radio"))
import state, server
R = []
def ok(n, c, d=""): R.append(c); print(("ok " if c else "not ok ") + n + ("" if c else "  " + str(d)))

a = {"p": {"e1": {"t": 100, "at": 10}, "e2": {"t": 50, "at": 30}}, "played": {"e3": {"on": True, "at": 5}}}
b = {"p": {"e1": {"t": 200, "at": 20}, "e2": {"t": 70, "at": 25}}, "played": {"e3": {"on": False, "at": 9}}}
m = state.merge(a, b)
ok("S1 newest save wins per episode (iPhone later than Mac)", m["p"]["e1"]["t"] == 200 and m["p"]["e2"]["t"] == 50, m)
ok("S2 unplaying an episode later wins too", m["played"]["e3"]["on"] is False, m["played"])
ok("S3 order doesn't matter (merge a,b == merge b,a)", state.merge(b, a) == m)
junk = {"p": {"x": {"t": "lots", "at": 1}, "y": {"t": -5, "at": 1}, "z": {"t": 3, "at": 2, "evil": 1}}, "played": {"w": {"on": "yes", "at": 1}}, "other": 1}
c = state.clean(junk)
ok("S4 anything off-shape is dropped (bad numbers, extra fields)", c == {"p": {"z": {"t": 3.0, "at": 2}}, "played": {}, "lists": {"now": [], "back": [], "at": 0}, "pts": {}, "sl": {}, "star": {}}, c)
d = tempfile.mkdtemp()
state.save(d, "user-A", a); state.save(d, "user-B", b)
ok("S5 each person has their own file; mine isn't touched by hers", state.load(d, "user-A")["p"]["e1"]["t"] == 100 and state.load(d, "user-B")["p"]["e1"]["t"] == 200)
ok("S6 saving merges with what's stored", state.save(d, "user-A", b)["p"]["e1"]["t"] == 200)
try:
    state.path_for(d, "../../etc"); bad = os.path.basename(state.path_for(d, "../../etc")) == "etc.json"
except ValueError:
    bad = True
ok("S7 a strange user id can't reach outside the state folder", bad)

# V1.3: Now box and Backlog
L1 = {"lists": {"now": ["a", "b"], "back": ["c"], "at": 10}}; L2 = {"lists": {"now": ["c"], "back": ["a", "b"], "at": 20}}
ok("S17 lists: the newest change wins, in either order", state.merge(L1, L2)["lists"]["now"] == ["c"] and state.merge(L2, L1)["lists"]["now"] == ["c"])
ok("S18 lists: an episode sits in one list only; junk dropped", state.clean({"lists": {"now": ["a", "a", 5], "back": ["a", "d"], "at": 1}})["lists"] == {"now": ["a"], "back": ["d"], "at": 1})
ok("S19 lists: merging places doesn't touch the lists", state.merge({"p": {"x": {"t": 1, "at": 99}}}, L1)["lists"]["now"] == ["a", "b"])

# V1.4: listening minutes for the fire balance
P1 = {"pts": {"iphone": {"2026-12-06": {"g": 600, "f": 0}}}}; P2 = {"pts": {"iphone": {"2026-12-06": {"g": 300, "f": 60}}, "mac": {"2026-12-06": {"g": 120, "f": 0}}}}
m = state.merge(P1, P2)["pts"]
ok("S20 fire minutes: the bigger count per device and day wins; devices add up", m["iphone"]["2026-12-06"] == {"g": 600, "f": 60} and m["mac"]["2026-12-06"]["g"] == 120, m)
ok("S21 fire minutes: junk dropped (bad device name, bad date, impossible seconds)", state.clean({"pts": {"bad dev!": {"2026-12-06": {"g": 1}}, "ok": {"x": {"g": 1}, "2026-12-06": {"g": 999999}}}})["pts"] == {}, state.clean({"pts": {"bad dev!": {"2026-12-06": {"g": 1}}}}))

# the server, with a fake Jellyfin: key "good-A" belongs to user-A
server.H.check = staticmethod(lambda k: {"good-A": "user-A", "good-B": "user-B"}.get(k))
server.H.state_dir = tempfile.mkdtemp()
srv = server.ThreadingHTTPServer(("127.0.0.1", 0), server.H); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def call(method, path, key=None, body=None):
    h = {"Content-Type": "application/json"}
    if key: h["X-Emby-Token"] = key
    rq = urllib.request.Request("http://127.0.0.1:%d%s" % (P, path), data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    try:
        r = urllib.request.urlopen(rq); return r.status, json.loads(r.read() or b"null"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, None, e.headers
ok("S8 no key: refused (401)", call("GET", "/state")[0] == 401)
ok("S9 a key Jellyfin doesn't know: refused (401)", call("PUT", "/state", "bad", a)[0] == 401)
s, body, hd = call("PUT", "/state", "good-A", a)
ok("S10 my key: saved, and the merged state comes back", s == 200 and body["p"]["e1"]["t"] == 100, (s, body))
ok("S11 my key: reading gives my places", call("GET", "/state", "good-A")[1]["p"]["e2"]["t"] == 50)
ok("S12 Chrissi's key sees none of my places", call("GET", "/state", "good-B")[1] == state.empty())
ok("S13 only FamiFlix's site may call it; PUT and the key header allowed", hd["Access-Control-Allow-Origin"] == "https://jrinconhanna.github.io" and "PUT" in hd["Access-Control-Allow-Methods"] and "X-Emby-Token" in hd["Access-Control-Allow-Headers"])
ok("S14 places are never cached", hd["Cache-Control"] == "no-store")
srv.shutdown()
# the real key check, against a fake Jellyfin that only accepts the app's own MediaBrowser header (old X-Emby-Token off)
import http.server
class FJ(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        a = s.headers.get("Authorization") or ""
        ok_ = s.path == "/Users/Me" and 'Token="real-key"' in a
        b = json.dumps({"Id": "uid-javier"}).encode() if ok_ else b"{}"
        s.send_response(200 if ok_ else 401); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s, *a): pass
fj = server.ThreadingHTTPServer(("127.0.0.1", 0), FJ); threading.Thread(target=fj.serve_forever, daemon=True).start()
server.JELLYFIN = "http://127.0.0.1:%d" % fj.server_address[1]; server._who.clear()
ok("S15 a real key is recognised with the app's own header, and remembered (no crash)", server.who_is("real-key") == "uid-javier" and server.who_is("real-key") == "uid-javier")
ok("S16 a wrong key is refused by Jellyfin", server.who_is("wrong") is None)
fj.shutdown()
# 7 Dec (found in the V2.1 spike): 40 saves at the same moment, from 40 devices, each with its own episode
import threading as _th, tempfile as _tf
_d = _tf.mkdtemp(); _err = []
def _one(i):
    try:
        state.save(_d, "uid-race", {"p": {"ep%d" % i: {"t": i, "at": 1000 + i}}})
    except Exception as e:
        _err.append(repr(e))
_ts = [_th.Thread(target=_one, args=(i,)) for i in range(40)]; [x.start() for x in _ts]; [x.join() for x in _ts]
_got = state.load(_d, "uid-race")
ok("S22 40 saves at the same moment: none fails, every place is kept, no temp files left", not _err and len(_got["p"]) == 40 and not [f for f in os.listdir(_d) if f.endswith(".tmp")], [_err[:2], len(_got["p"])])
# V2.3 (7 Dec): each other show keeps its own Now and Backlog; newest change per show wins; Founders' lists untouched
_a = {"lists": {"now": ["f1"], "back": [], "at": 5}, "sl": {"lenny": {"now": ["l1", "l2"], "back": [], "at": 10}, "rogan": {"now": ["r1"], "back": [], "at": 30}}}
_b = {"lists": {"now": ["f2"], "back": [], "at": 1}, "sl": {"lenny": {"now": ["l3"], "back": ["l1"], "at": 20}, "killtony": {"now": [], "back": ["k1"], "at": 4}}}
_m = state.merge(_a, _b)
ok("S23 per-show lists merge on their own: Lenny newest (b), Rogan only in a, Kill Tony only in b; Founders' own lists apart", _m["sl"]["lenny"]["now"] == ["l3"] and _m["sl"]["rogan"]["now"] == ["r1"] and _m["sl"]["killtony"]["back"] == ["k1"] and _m["lists"]["now"] == ["f1"], _m["sl"])
ok("S24 odd show names are dropped", state.clean({"sl": {"../x": {"now": ["a"], "back": [], "at": 1}, "Lenny": {"now": [], "back": [], "at": 1}}})["sl"] == {})
# 12 Dec (Javier): Tech-Chill seconds (gf) survive clean() and merge (bigger wins); states without gf stay as they were
_m = state.merge({"pts": {"m": {"2026-12-14": {"g": 60, "f": 30, "gf": 120}}}}, {"pts": {"m": {"2026-12-14": {"g": 90, "f": 10}}}})["pts"]["m"]["2026-12-14"]
ok("TC6 merge keeps Tech-Chill (gf), bigger count wins", _m == {"g": 90, "f": 30, "gf": 120}, _m)
# 21 Dec (Javier): stars (favourites) are kept; newest save per episode wins; a device on an old copy of the app that knows no stars never drops them
_m = state.merge({"star": {"a": {"on": True, "at": 5}, "b": {"on": True, "at": 9}}}, {"star": {"a": {"on": False, "at": 7}, "c": {"on": True, "at": 1}}})["star"]
ok("ST1 stars merge, newest save per episode wins", _m == {"a": {"on": False, "at": 7}, "b": {"on": True, "at": 9}, "c": {"on": True, "at": 1}}, _m)
_d2 = tempfile.mkdtemp(); state.save(_d2, "uid-star", {"star": {"a": {"on": True, "at": 5}}}); state.save(_d2, "uid-star", {"p": {"a": {"t": 9, "at": 6}}})
_g = state.load(_d2, "uid-star"); ok("ST2 a save without stars (old copy of the app) keeps them", _g["star"] == {"a": {"on": True, "at": 5}} and _g["p"]["a"]["t"] == 9, _g)
ok("ST3 odd stars are dropped", state.clean({"star": {"a": True, "b": {"on": "yes", "at": 1}, "c": {"on": True}}})["star"] == {})
# 22 Dec (Javier, Radio V1-F Plus 1): Tech video seconds (tv) are kept, merged like the others, and dropped when odd
_m = state.merge({"pts": {"m": {"2026-12-22": {"g": 60, "f": 0, "tv": 300}}}}, {"pts": {"m": {"2026-12-22": {"g": 90, "f": 0, "tv": 200}}}})["pts"]["m"]["2026-12-22"]
ok("TV1 merge keeps Tech video seconds, bigger count wins", _m == {"g": 90, "f": 0, "tv": 300}, _m)
_f = state.merge({"pts": {"m": {"2026-12-28": {"g": 90, "f": 0, "fo": 30}}}}, {"pts": {"m": {"2026-12-28": {"g": 60, "f": 0, "fo": 45}}}})["pts"]["m"]["2026-12-28"]
ok("FO1 merge keeps Founders seconds, bigger count wins", _f == {"g": 90, "f": 0, "fo": 45}, _f)
ok("TV2 clean keeps tv, drops it when out of range", state.clean({"pts": {"m": {"2026-12-22": {"g": 1, "f": 0, "tv": 50}, "2026-12-23": {"g": 1, "f": 0, "tv": 99999}}}})["pts"] == {"m": {"2026-12-22": {"g": 1, "f": 0, "tv": 50}}})
# 26 Dec (Podcasts Bugs 9): the Radio lock is shared, newest change wins
ok("LK1 merge keeps the newest lock", state.merge({"lock": {"on": True, "at": 5}}, {"lock": {"on": False, "at": 9}})["lock"] == {"on": False, "at": 9} and state.merge({"lock": {"on": True, "at": 9}}, {"lock": {"on": False, "at": 5}})["lock"]["on"] is True)
_d3 = tempfile.mkdtemp(); state.save(_d3, "uid-lock", {"lock": {"on": True, "at": 5}}); state.save(_d3, "uid-lock", {"p": {"a": {"t": 9, "at": 6}}})
ok("LK2 a save without a lock (old copy of the app) keeps it", state.load(_d3, "uid-lock").get("lock") == {"on": True, "at": 5})
ok("LK3 odd locks are dropped, no lock stays no lock", "lock" not in state.clean({"lock": {"on": 1, "at": 5}}) and "lock" not in state.clean({}))
# 27 Dec: Library's books, newest save per book wins
_k = lambda d, at: {"rules-of-flow": {"done": d, "got": 45, "from": "2026-12-27", "at": at}}
ok("BK1 newest save per book wins, both ways", state.merge({"books": _k(10, 9)}, {"books": _k(5, 5)})["books"] == _k(10, 9) and state.merge({"books": _k(10, 5)}, {"books": _k(5, 9)})["books"] == _k(5, 9))
_d4 = tempfile.mkdtemp(); state.save(_d4, "uid-book", {"books": _k(10, 5)}); state.save(_d4, "uid-book", {"p": {"a": {"t": 9, "at": 6}}})
ok("BK2 a save without books (old copy of the app) keeps them", state.load(_d4, "uid-book").get("books") == _k(10, 5))
ok("BK3 odd books are dropped, none stays none", "books" not in state.clean({"books": {"A b": _k(1, 1)["rules-of-flow"], "x": {"done": True, "got": 1, "from": "2026-12-27", "at": 1}, "y": {"done": 1, "got": 1, "from": "soon", "at": 1}, "z": 3}}) and "books" not in state.clean({"books": []}) and "books" not in state.clean({}))
# 27 Dec: reading points moved to movies or Radio
_v = lambda n, at, k="r": {"d1-1": {"k": k, "n": n, "day": "2026-12-30", "at": at}}
ok("MV1 newest save per run wins, both ways, different runs both stay", state.merge({"move": _v(25, 5)}, {"move": _v(0, 6)})["move"] == _v(0, 6) and state.merge({"move": _v(0, 6)}, {"move": _v(25, 5)})["move"] == _v(0, 6) and len(state.merge({"move": _v(5, 1)}, {"move": {"d2-1": _v(5, 1)["d1-1"]}})["move"]) == 2)
_d5 = tempfile.mkdtemp(); state.save(_d5, "uid-move", {"move": _v(25, 5), "books": _k(10, 5)}); state.save(_d5, "uid-move", {"p": {"a": {"t": 9, "at": 6}}})
ok("MV2 a save without moves (old copy of the app) keeps them, and the books", state.load(_d5, "uid-move").get("move") == _v(25, 5) and state.load(_d5, "uid-move").get("books") == _k(10, 5))
ok("MV3 odd moves are dropped, none stays none", "move" not in state.clean({"move": {"a b": _v(1, 1)["d1-1"], "x": dict(_v(1, 1)["d1-1"], k="z"), "y": dict(_v(1, 1)["d1-1"], n=-5), "w": dict(_v(1, 1)["d1-1"], day="soon")}}) and "move" not in state.clean({}))
print("%d of %d passed" % (sum(R), len(R))); sys.exit(0 if all(R) else 1)

