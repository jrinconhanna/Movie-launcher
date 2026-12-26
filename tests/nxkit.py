# Shared setup for the Next-page tests (V3-Fix2 item 11): Javier with 11 Docs (Djokovic, Icons, ... ) and Chrissi.
import http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(s, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), Q); P = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
D = ["i:doc|2- Sports/2- Tennis/(--) Singles/Djokovic - The wolf in winter (2026).mp4", "i:doc|1- Business/G4 Icons", "i:doc|4- Machines:Science/Extreme Engineering (2003)", "i:doc|5- Japan/Begin Japanology (2000)", "i:doc|2- Sports/2- Tennis/Rafa", "i:doc|2- Sports/3- Football/Becoming Champions (2018)", "i:doc|2- Sports/2- Tennis/(--) Singles/Federer - Twelve final days (2024).mp4", "i:doc|2- Sports/2- Tennis/Rafa Nadal Academy", "i:doc|2- Sports/1- American Football/(--) Singles/Untold Sign Stealer.mp4", "i:doc|1- Business/(-) Singles/Becoming Warren Buffett (2017).mp4", "i:doc|2- Sports/2- Tennis/(--) Singles/Federer- A Champions Journey (2023).mp4"]
LISTS = {"javier": {"lists": {"Tech": ["f:TOC/GSP Series"], "Playlists": [], "Docu-series": D, "Series": ["i:tv|Rick and Morty", "i:tv|Friends"], "Movies": [], "Other": []}},
         "chrissi": {"lists": {"Tech": [], "Playlists": [], "Docu-series": D[:3], "Series": ["i:tv|Friends", "i:tv|Rick and Morty"], "Movies": [], "Other": []}}}
def init(who):
    key = "proto2" if who == "javier" else who + ":proto2"
    return "localStorage.setItem('ff-profile','%s');localStorage.setItem('%s', %s);" % (who, key, json.dumps(json.dumps(LISTS[who])))
def open_next(b, q, who="javier", chip="Docs"):
    pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith(f"http://127.0.0.1:{P}/") else r.abort())
    pg.add_init_script(init(who)); pg.goto(f"http://127.0.0.1:{P}/index.html{q}"); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{var b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&/^Next\\d*$/.test(x.textContent.trim()))[0];if(b)b.click();}"); pg.wait_for_timeout(1500)
    PAR = {"Docs": "Tech-Chill", "Series": "Chill", "Movies": "Chill", "Tech": "Tech", "Playlists": "Tech"}  # PC24, 24 Dec: on the phone the category sits under its parent chip
    if chip in PAR: pg.evaluate("(c)=>{var b=[...document.querySelectorAll('.p2par button')].filter(x=>x.offsetParent&&x.textContent.replace(/[^A-Za-z-]/g,'')===c)[0];if(b)b.click();}", PAR[chip]); pg.wait_for_timeout(400)
    if chip: pg.evaluate("(c)=>{var b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&x.textContent.replace(/\\d+/g,'').trim().endsWith(c))[0];if(b)b.click();}", chip); pg.wait_for_timeout(1000)
    return pg, errs
