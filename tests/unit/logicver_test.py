# layer: unit
# 8 Dec (Javier 13:36): logic.js changed but its ?v= in index.html didn't, so the phone kept the old cached copy and Radio broke.
# This fails when logic.js changes and ?v= stays the same. When you bump ?v=, record the new pair in tests/logic_version.json.
# Run: python3 tests/unit/logicver_test.py
import os, re, json, hashlib
H = os.path.join(os.path.dirname(__file__), "..", "..")
sha = hashlib.sha256(open(os.path.join(H, "logic.js"), "rb").read()).hexdigest()[:16]
v = re.search(r'logic\.js\?v=([^"]+)"', open(os.path.join(H, "index.html")).read()).group(1)
rec = json.load(open(os.path.join(H, "tests", "logic_version.json")))
c = sha == rec["sha"] or v != rec["v"]
print(("ok " if c else "not ok ") + "V1 logic.js changed together with its ?v= in index.html" + ("" if c else "  logic.js changed (sha %s) but ?v= is still %s: bump it, then write {\"v\":\"<new>\",\"sha\":\"%s\"} to tests/logic_version.json" % (sha, v, sha)))
c2 = v == rec["v"] or sha != rec["sha"]
print(("ok " if c2 else "not ok ") + "V2 tests/logic_version.json records the current ?v= (update it after a bump)" + ("" if c2 else "  ?v= is %s, recorded %s" % (v, rec["v"])))
