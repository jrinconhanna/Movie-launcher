#!/usr/bin/env python3
"""Map <-> code sync check (How we build v1.7, 10 Dec 2026).
Reads every switch in index.html (var NAME = true/false) and every sub-release / item status on the slice map,
links them (switch name found in the item's text, or tools/mapsync.json), and lists mismatches:
  switch on  but the map says staged / doing / planned  -> map is behind (went live, map not updated)
  switch off but the map says live                      -> map is ahead (or a switch was turned off)
Run: python3 tools/mapsync.py <slice-map index.html>   (exit 1 when there are mismatches)
When: before any go-live plan, right after every go-live, at the end of each session."""
import re, sys, json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
SW = {}
for m in re.finditer(r"var ([A-Z][A-Z0-9]{1,6}) = (true|false);", code): SW[m.group(1)] = m.group(2) == "true"
LINKS = json.load(open(os.path.join(ROOT, "tools", "mapsync.json"), encoding="utf-8"))
mp = sys.argv[1]
src = open(mp, encoding="utf-8").read()
i = src.rfind("(function(){var R=(typeof POD")  # expose the Radio map's data for reading (copy only)
if i > 0: src = src[:i] + "window.__P=(typeof POD!=='undefined')?POD:null;\n " + src[i:]
tmp = "/tmp/_mapsync.html"; open(tmp, "w", encoding="utf-8").write(src)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg = b.new_page()
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
    pg.goto("file://" + tmp); pg.wait_for_timeout(1500)
    items = pg.evaluate("""(()=>{var o=[];function add(map,rows){(rows||[]).forEach(function(r){(r.subs||[]).forEach(function(x){
      o.push({map:map,row:r.tg,code:x[0],name:x[1],st:x[3],txt:[x[1],x[7]||'',(x[8]&&x[8].h)||'',JSON.stringify((x[8]&&x[8].ok)||[])].join(' ')});
      Object.keys(x[5]||{}).forEach(function(k){((x[5][k]||{}).needs||[]).forEach(function(n){if(Array.isArray(n)&&typeof n[1]==='string')o.push({map:map,row:r.tg+' '+x[0],code:'',name:n[1],st:n[0],txt:JSON.stringify(n)});});});});});}
      add('Movies',typeof S!=='undefined'?S:[]);add('Radio',window.__P?window.__P.S:[]);return o;})()""")
    b.close()
def linked(sw):
    ign = LINKS.get(sw, {}).get("ignore", [])
    out = [it for it in items if re.search(r"\b%s\b" % sw, it["txt"]) and it["name"] not in ign]
    mv = re.match(r"^V(\d)(\d)(\d?)$", sw)
    if mv:
        cd = "V%s.%s" % (mv.group(1), mv.group(2)) + ("." + mv.group(3) if mv.group(3) else "")
        out += [it for it in items if it["code"] == cd and it["map"] == "Movies" and it not in out]
    for nm in LINKS.get(sw, {}).get("items", []):
        out += [it for it in items if it["name"] == nm and it not in out]
    return out
LIVE = {"live", "ok", "done"}; STG = {"staged", "stok", "doing", "plan", "planned", "x"}
ITSW = {}
for sw0 in SW:
    for it0 in linked(sw0): ITSW.setdefault(it0["row"] + "|" + it0["name"], set()).add(sw0)
bad = []; seen = 0
for sw, on in sorted(SW.items()):
    if LINKS.get(sw, {}).get("skip"): continue
    for it in linked(sw):
        seen += 1
        if it["name"] in LINKS.get("_staging_only", []): continue
        mix = any(not SW[o] for o in ITSW.get(it["row"] + "|" + it["name"], ()))
        if on and it["st"] in STG and not (mix and it["st"] == "doing") and "deprecated" not in it["txt"].lower():
            bad.append("%s is ON (live) but the map says %s: %s › %s › %s" % (sw, it["st"], it["map"], it["row"], it["name"]))
        if not on and it["st"] in LIVE:
            bad.append("%s is OFF (staging) but the map says live: %s › %s › %s" % (sw, it["map"], it["row"], it["name"]))
unlinked = [sw for sw in SW if not linked(sw) and not LINKS.get(sw, {}).get("skip")]
print("Map <-> code sync: %d switches (%d on, %d off), %d links checked" % (len(SW), sum(SW.values()), len(SW) - sum(SW.values()), seen))
print("\n".join("MISMATCH " + x for x in bad) if bad else "In sync: no mismatches")
if unlinked: print("Not linked to any map item yet: " + ", ".join(sorted(unlinked)))
sys.exit(1 if bad else 0)
