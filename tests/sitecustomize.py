# V4.2 piece 1 (4 Dec): every test page opens as Javier's device that has already picked "Javier" (who's watching),
# so the picker doesn't cover the app. tests/profiles.py opts out (FF_NO_PROFILE=1) to test the picker itself.
# Loaded automatically when tests run with PYTHONPATH=tests (run_all.sh does this).
import os
if not os.environ.get("FF_NO_PROFILE"):
    try:
        from playwright.sync_api._generated import Browser, BrowserContext
        JS = "try{if(!localStorage.getItem('ff-profile'))localStorage.setItem('ff-profile','javier')}catch(e){}"
        _np, _nc, _cnp = Browser.new_page, Browser.new_context, BrowserContext.new_page
        def new_page(self, *a, **k):
            pg = _np(self, *a, **k); pg.add_init_script(JS); return pg
        def new_context(self, *a, **k):
            c = _nc(self, *a, **k); c.add_init_script(JS); return c
        Browser.new_page, Browser.new_context = new_page, new_context
    except Exception:
        pass
