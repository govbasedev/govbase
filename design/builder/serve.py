import functools, http.server, sys

class Fresh(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

http.server.ThreadingHTTPServer(("127.0.0.1", 4177), functools.partial(Fresh, directory=sys.argv[1])).serve_forever()
