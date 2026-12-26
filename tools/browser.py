"""Gemeinsames für Tests und PDFs: kleiner Webserver für docs/ und ein Browser, der VexFlow aus vendor/ lädt."""
import functools
import http.server
import threading
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@contextmanager
def session():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT / "docs"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        try:
            yield browser, f"http://127.0.0.1:{srv.server_port}/index.html"
        finally:
            browser.close()
            srv.shutdown()


def new_page(browser, width=1100, height=900, init=None):
    page = browser.new_page(viewport={"width": width, "height": height})
    page.errors = []
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    page.route("**/vexflow-bravura.js", lambda r: r.fulfill(path=ROOT / "vendor/vexflow-bravura.js", content_type="text/javascript"))
    page.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    if init:
        page.add_init_script(init)
    return page
