import io
import json
from pathlib import Path
import tempfile
import unittest

from catalog import Catalog
from server import handler_for


ROOT = Path(__file__).resolve().parents[1]


class HttpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        catalog = Catalog(Path(self.temp.name) / "test.sqlite3")
        catalog.import_json(ROOT / "data" / "sample_catalog.json")
        self.handler = handler_for(catalog)

    def request(self, path):
        handler = self.handler.__new__(self.handler)
        handler.path = path
        handler.wfile = io.BytesIO()
        handler.status = None
        handler.headers_out = {}
        handler.send_response = lambda status: setattr(handler, "status", status)
        handler.send_header = lambda key, value: handler.headers_out.__setitem__(
            key, value
        )
        handler.end_headers = lambda: None
        handler.do_GET()
        return handler.status, handler.headers_out, handler.wfile.getvalue()

    def test_search_api(self):
        status, headers, body = self.request("/api/search?q=accessible")
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["results"][0]["id"], "B001")
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_empty_query_error(self):
        status, _, body = self.request("/api/search?q=")
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(body)["error"], "empty_query")

    def test_record_and_missing_record(self):
        status, _, body = self.request("/api/records/B004")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["available_copies"], 4)
        status, _, body = self.request("/api/records/missing")
        self.assertEqual(status, 404)
        self.assertEqual(json.loads(body)["error"], "invalid_selection")

    def test_web_accessibility_hooks_and_security(self):
        status, headers, body = self.request("/")
        page = body.decode("utf-8")
        self.assertEqual(status, 200)
        self.assertIn('label for="query"', page)
        self.assertIn('role="status"', page)
        self.assertIn('class="skip"', page)
        self.assertIn('tabindex="-1"', page)
        self.assertIn("default-src 'self'", headers["Content-Security-Policy"])
        _, _, body = self.request("/app.js")
        js = body.decode("utf-8")
        self.assertIn("textContent", js)
        self.assertNotIn("innerHTML", js)

    def test_backend_failure_is_not_no_results(self):
        class BrokenCatalog:
            def search(self, query):
                raise RuntimeError("private database detail")

        self.handler = handler_for(BrokenCatalog())
        status, _, body = self.request("/api/search?q=anything")
        data = json.loads(body)
        self.assertEqual(status, 503)
        self.assertEqual(data["error"], "service_failure")
        self.assertNotIn("private database detail", body.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
