"""Serves a made-up hotel site before or after its relaunch: python3 demo/serve.py before|after [port]"""
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AFTER = sys.argv[1] == "after"
GTM = "<script src='https://www.googletagmanager.com/gtm.js?id=GTM-DEMO123'></script>"
NAV = "<a href='/'>Home</a> <a href='/rooms'>Rooms</a> <a href='/spa'>Spa</a> <a href='/offers'>Offers</a> <a href='/contact'>Contact</a> <a href='/imprint'>Imprint</a>"
LONG = "Mountains, fresh air and quiet nights. " * 30


def page(title, body=LONG, head="", gtm=GTM, nav=NAV):
    return 200, {}, f"<!doctype html><title>{title}</title>{head}{gtm}<nav>{nav}</nav><h1>{title}</h1><p>{body}</p>"


BEFORE_PAGES = {
    "/": page("Hotel Example"),
    "/rooms": page("Rooms &amp; Rates"),
    "/spa": page("Spa"),
    "/offers": page("Offers"),
    "/contact": page("Contact"),
    "/imprint": page("Imprint"),
    "/robots.txt": (200, {}, "User-agent: *\nDisallow: /admin\n"),
}
AFTER_PAGES = {
    **BEFORE_PAGES,
    "/": page("Hotel Example", nav=NAV.replace("/spa", "/wellness").replace("/offers", "/deals")),
    "/rooms": page("Rooms"),
    "/wellness": page("Wellness"),
    "/spa": (301, {"Location": "/wellness"}, ""),
    "/deals": page("Deals", head="<meta name='robots' content='noindex'>"),
    "/contact": page("Contact", gtm=""),
    "/imprint": page("Imprint", head="<meta name='robots' content='noindex'>", body="Soon."),
}
del AFTER_PAGES["/offers"]
PAGES = AFTER_PAGES if AFTER else BEFORE_PAGES


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        status, headers, body = PAGES.get(self.path, (404, {}, "not found"))
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain" if self.path.endswith(".txt") else "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2]) if len(sys.argv) > 2 else 8099), Handler).serve_forever()
