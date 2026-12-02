"""Local static server with the CORS and MIME rules used by sandboxed editors."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent


class SiteHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        path = urlsplit(self.path).path
        if path.startswith("/assets/free-tools/") or path == "/assets/fonts/manrope-latin-ext-500-800.woff2":
            self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 4173), SiteHandler) as server:
        print("Serving http://127.0.0.1:4173/")
        server.serve_forever()
