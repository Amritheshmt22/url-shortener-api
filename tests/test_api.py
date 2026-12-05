import http.client
import json
import threading
import unittest

from shortener.app import make_server
from shortener.store import LinkStore


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(LinkStore(), port=0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def call(self, method, path, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port)
        data = json.dumps(body) if body is not None else None
        c.request(method, path, body=data)
        r = c.getresponse()
        raw = r.read()
        return r.status, dict(r.getheaders()), (json.loads(raw) if raw else None)

    def test_full_flow(self):
        st, _, out = self.call("POST", "/api/links", {"url": "https://example.com/x"})
        self.assertEqual(st, 201)
        code = out["code"]
        st, headers, _ = self.call("GET", "/" + code)
        self.assertEqual(st, 302)
        self.assertEqual(headers["Location"], "https://example.com/x")
        st, _, info = self.call("GET", "/api/links/" + code)
        self.assertEqual(info["clicks"], 1)
        self.assertEqual(self.call("DELETE", "/api/links/" + code)[0], 204)
        self.assertEqual(self.call("GET", "/" + code)[0], 404)

    def test_bad_requests(self):
        self.assertEqual(self.call("POST", "/api/links", {"url": "ftp://x"})[0], 400)
        self.assertEqual(self.call("GET", "/missing")[0], 404)

    def test_alias_conflict(self):
        self.call("POST", "/api/links", {"url": "https://a.example", "alias": "taken"})
        st, _, _ = self.call("POST", "/api/links", {"url": "https://b.example", "alias": "taken"})
        self.assertEqual(st, 400)


if __name__ == "__main__":
    unittest.main()
