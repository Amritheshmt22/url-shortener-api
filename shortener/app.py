"""HTTP API built on the standard library.

POST   /api/links        {"url": "...", "alias": "optional"} -> 201 {"code", "short_url"}
GET    /api/links/<code> -> stats (url, clicks)
DELETE /api/links/<code> -> 204
GET    /<code>           -> 302 redirect to the long url
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .store import LinkStore, StoreError


def make_handler(store: LinkStore):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _json(self, status, payload=None):
            body = b"" if payload is None else json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if self.path != "/api/links":
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(length) or b"{}")
                code = store.create(data.get("url", ""), data.get("alias"))
            except (ValueError, StoreError) as exc:
                return self._json(400, {"error": str(exc)})
            host = self.headers.get("Host", "localhost")
            self._json(201, {"code": code, "short_url": f"http://{host}/{code}"})

        def do_GET(self):
            if self.path.startswith("/api/links/"):
                info = store.stats(self.path.rsplit("/", 1)[1])
                return self._json(200, info) if info else self._json(404, {"error": "not found"})
            url = store.resolve(self.path.lstrip("/"))
            if not url:
                return self._json(404, {"error": "not found"})
            self.send_response(302)
            self.send_header("Location", url)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_DELETE(self):
            if self.path.startswith("/api/links/") and store.delete(self.path.rsplit("/", 1)[1]):
                return self._json(204)
            self._json(404, {"error": "not found"})

    return Handler


def make_server(store, host="127.0.0.1", port=8000):
    return ThreadingHTTPServer((host, port), make_handler(store))
