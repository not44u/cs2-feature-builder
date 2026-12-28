"""Exercise the local Feature Builder entry points with no game files."""

import csv
import io
import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from cs2_feature_builder.__main__ import main
from cs2_feature_builder.exports import sample
from cs2_feature_builder.features import example_template
from cs2_feature_builder.web import Request


class BuilderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Request)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, path, payload=None):
        conn = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            if payload is None:
                conn.request("GET", path)
            else:
                conn.request(
                    "POST",
                    path,
                    json.dumps(payload),
                    {"Content-Type": "application/json"},
                )
            res = conn.getresponse()
            return res.status, res.read()
        finally:
            conn.close()

    @patch("cs2_feature_builder.web.serve")
    def test_default_command_starts_builder(self, serve):
        main([])
        serve.assert_called_once_with(18913, True)
        main(["builder", "--no-browser", "--port", "18888"])
        serve.assert_called_with(18888, False)

    def test_root_and_bookmarks(self):
        status, html = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"<title>CS2 Feature Builder</title>", html)
        self.assertEqual(self.request("/builder"), (200, html))
        for url in (
            "/builder.css",
            "/builder.js",
            "/strings.js",
            "/nuke.json",
            "/progress.js",
        ):
            self.assertEqual(self.request(url)[0], 200)
        self.assertEqual(self.request("/ui.js")[0], 404)
        self.assertEqual(self.request("/calculate", {})[0], 404)

    def upload(self, parse, stream=True):
        doc = json.dumps(example_template()).encode()
        body = len(doc).to_bytes(4, "big") + doc + b"demo"
        headers = {"Content-Type": "application/octet-stream"}
        if stream:
            headers["Accept"] = "application/x-ndjson"
        conn = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            with patch("cs2_feature_builder.web.source", parse):
                conn.request("POST", "/extract", body, headers)
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                return [json.loads(line) for line in response.read().splitlines()]
        finally:
            conn.close()

    def test_stream_and_legacy_preview_match(self):
        def parse(doc, path, progress, **kwargs):
            self.assertEqual(path.read_bytes(), b"demo")
            progress("timeline")
            progress("snapshots", 5)
            return sample(doc), {"ticks": 5}

        records = self.upload(parse)
        self.assertEqual(
            [r["stage"] for r in records[:-1]], ["timeline", "snapshots", "building"]
        )
        self.assertEqual(records[1]["count"], 5)
        self.assertEqual(
            records[-1], {"status": 200, "result": self.upload(parse, False)[0]}
        )

    def test_late_failure_is_not_success(self):
        def parse(doc, path, progress, **kwargs):
            progress("timeline")
            raise ValueError("Missing rounds")

        records = self.upload(parse)
        self.assertEqual(
            records[-1], {"status": 400, "result": {"error": "Missing rounds"}}
        )

    def test_preview(self):
        body = {"template": example_template(), "id": "sample"}
        status, raw = self.request("/preview", body)
        self.assertEqual(status, 200)
        rows = json.loads(raw)["tables"]["features"]
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]["setup"], 1)
        self.assertIsNone(rows[2]["ct_ramp"])

    def test_export_tables(self):
        for table, count in (
            ("features", 6),
            ("later", 6),
            ("outcomes", 6),
            ("timing", 48),
        ):
            body = {
                "template": example_template(),
                "ids": ["sample", "sample"],
                "format": "csv",
                "table": table,
            }
            status, raw = self.request("/download", body)
            self.assertEqual(status, 200)
            rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
            self.assertEqual(len(list(rows)), count)

    def test_invalid_template_is_not_previewed(self):
        bad = example_template()
        bad["fields"][0]["at"] = -1
        for path in ("/validate", "/preview", "/download"):
            self.assertEqual(self.request(path, {"template": bad})[0], 400)
