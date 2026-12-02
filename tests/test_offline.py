"""Offline tests against a local stub that serves the API's reply shapes, nulls included.

    python -m unittest discover tests
"""

import json
import os
import sys
import threading
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

ROWS = [
    {"_id": "a", "_date": "2026-11-18", "Company": "Acme", "SEC CIK": "0002164993", "ZIP": "02139", "Revenue": None},
    {"_id": "b", "_date": "2026-11-17", "Company": "Beta", "SEC CIK": "0000320193", "ZIP": None, "Revenue": "-25597303"},
]


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))
        if url.path == "/v1/data/lists":
            return self.reply(200, {"page": q["page"], "title": "Stub", "rows": 2, "columns": ["Company", "SEC CIK", "ZIP", "Revenue"],
                                    "price_cents": 1500, "updated": None, "formats": ["csv"]})
        if url.path == "/v1/data/lists/sample":
            return self.reply(200, {"columns": ["Company", "SEC CIK", "ZIP", "Revenue"], "rows": ROWS})
        if url.path == "/v1/data/lists/search":
            return self.reply(200, {"lists": [{"page": "/data/stub", "title": "Stub", "rows": 2, "price_usd": 15.0}], "next_cursor": None})
        if url.path == "/v1/data/lists/rows":
            if self.headers.get("Authorization") != "Bearer test_key":
                return self.reply(401, {"error": {"code": "missing_api_key", "message": "no key"}})
            if q["max_cents"] == "0":
                return self.reply(200, {"rows": [], "price_cents": 0, "waiting_rows": 2})
            if not q.get("cursor"):
                return self.reply(200, {"columns": ["Company", "SEC CIK"], "rows": [["Acme", "0002164993"]], "price_cents": 5, "next_cursor": "c2"})
            if q["cursor"] == "c2":
                return self.reply(200, {"rows": [{"_id": "x", "Company": "Beta", "SEC CIK": None}], "price_cents": 5, "next_cursor": "c3"})
            return self.reply(402, {"error": {"code": "over_cap", "message": "next page costs more"}})
        self.reply(404, {"error": {"message": "not here"}})


class OfflineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        os.environ["SPECSTREAM_API_BASE"] = f"http://127.0.0.1:{cls.server.server_port}"
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        sys.modules.pop("specstream_lists", None)
        import specstream_lists
        cls.lib = specstream_lists

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_sample_keeps_text_and_nulls(self):
        rows = self.lib.sample("/data/stub")
        self.assertEqual(rows[0]["SEC CIK"], "0002164993")
        self.assertEqual(rows[0]["ZIP"], "02139")
        self.assertEqual(rows[0]["Revenue"], "")
        self.assertEqual(rows[1]["ZIP"], "")
        self.assertNotIn("_id", rows[0])

    def test_money(self):
        self.assertEqual(self.lib.money("-25597303"), "-$25.6M")
        self.assertEqual(self.lib.money(""), "")
        self.assertEqual(self.lib.money(None), "")

    def test_describe_with_null_update(self):
        self.assertEqual(self.lib.headline("/data/stub")["rows"], 2)

    def test_rows_needs_key(self):
        os.environ.pop("SPECSTREAM_API_KEY", None)
        with self.assertRaises(self.lib.SpecStreamError) as caught:
            self.lib.rows("/data/stub", max_cents=10)
        self.assertEqual(caught.exception.status, 401)

    def test_rows_follows_cursor_and_stops_at_cap(self):
        os.environ["SPECSTREAM_API_KEY"] = "test_key"
        self.assertEqual(self.lib.rows("/data/stub", max_cents=0)["waiting_rows"], 2)
        rows = self.lib.rows("/data/stub", max_cents=50)
        self.assertEqual(rows, [{"Company": "Acme", "SEC CIK": "0002164993"}, {"Company": "Beta", "SEC CIK": ""}])


if __name__ == "__main__":
    unittest.main()
