# Shared: pins what comes next in a few series, so a test doesn't change with what Javier watches (26 Dec, V-Test1.5).
# The page still gets the real library.json; only these entries are swapped. Not a test file (no checks here).
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN = {
    "tv|Star Trek TNG": {'next_ep': {'e': 6, 'name': 'Phantasms', 'rt': 45, 's': 7, 'sn': 25, 'still': '/mIRiD06kLMsROtTQMQRg4xDZCea.jpg', 'sw': 5}, 'progress': [32, 176], 'status': 'progress'},
    "doc|5- Japan/Begin Japanology (2000)": {'next_ep': {'e': 15, 'name': 'Robots', 'rt': 28, 's': 3, 'sn': 43, 'still': None, 'sw': 1}, 'progress': [9, 60], 'status': 'progress'},
    "tv|Rick and Morty": {'next_ep': {'e': 2, 'name': 'Rick: A Mort Well Lived', 'rt': 23, 's': 6, 'sn': 10, 'still': '/ezzPXWo8zAKl8eW2FivYRfng0jq.jpg', 'sw': 1}, 'progress': [31, 50], 'status': 'progress'},
}
def pin(pg):
    def f(r):
        if r.request.method != "GET": return r.continue_()
        d = json.load(open(os.path.join(ROOT, "library.json"), encoding="utf-8"))
        for i in d["items"]:
            if i["key"] in PIN: i.update(PIN[i["key"]])
        r.fulfill(status=200, content_type="application/json", body=json.dumps(d))
    pg.route("**/library.json*", f)
