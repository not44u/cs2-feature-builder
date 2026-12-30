"""Only invented textures, metadata and VPK entries are used by these tests."""

import base64
import json
import struct
import tempfile
import threading
import unittest
import zlib
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from cs2_feature_builder import overviews
from cs2_feature_builder.web import Request

HEADER = b'''// "scale" "50"
"pos_x" "-300" "pos_y" "1800" "scale" "3.5"
"default" { "AltitudeMin" "-12.5" }
"lower" { "AltitudeMax" "-12.5" }
"bombA_x" "0.5" "bombA_y" "0.25"'''


def fixture(root):
    pixels = bytes([5, 14, 38, 255]) * (256**2)
    raster = bytearray(68)
    struct.pack_into("<IHHII", raster, 0, 68, 12, 1, 8, 1)
    struct.pack_into("<4sII", raster, 16, b"DATA", 8, 40)
    struct.pack_into("<HHHBB", raster, 48, 256, 256, 1, 28, 1)
    blob = bytes(raster) + pixels

    def entry(name, offset, content):
        return (
            name
            + b"\0"
            + struct.pack(
                "<IHHIIH", zlib.crc32(content), 0, 2, offset, len(content), 65535
            )
        )

    index = (
        b"txt\0resource/overviews\0"
        + entry(b"de_test", 0, HEADER)
        + b"\0\0vtex_c\0panorama/images/overheadmaps\0"
        + entry(b"de_test_radar_psd", len(HEADER), blob)
        + entry(b"de_test_lower_radar_psd", len(HEADER), blob)
        + b"\0\0\0"
    )
    (root / "pak01_dir.vpk").write_bytes(
        struct.pack("<7I", 0x55AA1234, 2, len(index), 0, 0, 0, 0) + index
    )
    (root / "pak01_002.vpk").write_bytes(HEADER + blob)


class OverviewTests(unittest.TestCase):
    def test_raw_lz4(self):
        self.assertEqual(
            overviews.unpack_block(b"\x22ab\x02\x00\x50hello", 13), b"ababababhello"
        )
        self.assertEqual(
            overviews.unpack_block(b"\x1fz\x01\x00\x02\x50hello", 27),
            b"z" * 22 + b"hello",
        )
        for b in (b"", b"\xf0", b"\x20A", b"\x00\0\0", b"\x00\1\0", b"\x1fA\1\0\xff"):
            with self.assertRaises(ValueError):
                overviews.unpack_block(b, 8)
        with self.assertRaises(ValueError):
            overviews.unpack_block(b"\x1ex\x01\0", 8)

    def test_read_local_only(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict("os.environ", {"CS2FB_CSGO": tmp}),
        ):
            root = Path(tmp)
            self.assertEqual(overviews.local_radar("de_test")["reason"], "missing")
            fixture(root)
            result = overviews.local_radar("de_test")
            self.assertEqual(result["split"], -12.5)
            self.assertEqual(result["sites"], [["A", 0.5, 0.25]])
            self.assertEqual(result["scale"], 3.5)
            for key in ("main", "lower"):
                png = base64.b64decode(result[key])
                self.assertEqual(png[:4], b"\x89PNG")
                self.assertEqual(
                    zlib.decompress(png[41:-16])[:5], b"\0\x26\x0e\x05\xff"
                )
            self.assertEqual(len(list(root.iterdir())), 2)
            self.assertEqual(
                overviews.local_radar("de_absent")["reason"], "unsupported"
            )
            (root / "pak01_dir.vpk").write_bytes(b"truncated")
            self.assertEqual(overviews.local_radar("de_test")["reason"], "unsupported")

    def test_invalid_metadata_and_missing_assets(self):
        with self.assertRaises(ValueError):
            overviews.metadata(b'"scale" "0" "pos_x" "2" "pos_y" "4"')
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict("os.environ", {"CS2FB_CSGO": tmp}),
        ):
            root = Path(tmp)
            fixture(root)
            (root / "pak01_002.vpk").write_bytes(b"truncated")
            self.assertEqual(overviews.local_radar("de_test")["reason"], "unsupported")
        for name in ("../test", "de_../../", None, "de_x.txt", "de_t\n"):
            with self.assertRaises(ValueError):
                overviews.local_radar(name)

    def test_loopback_api(self):
        with (
            ThreadingHTTPServer(("127.0.0.1", 0), Request) as server,
            patch.object(overviews, "installations", return_value=[]),
        ):
            threading.Thread(target=server.serve_forever, daemon=True).start()

            def submit(body, origin=None):
                headers = {"Content-Type": "application/json"}
                if origin:
                    headers["Origin"] = origin
                conn = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                try:
                    conn.request("POST", "/local-radar", json.dumps(body), headers)
                    response = conn.getresponse()
                    return response.status, json.loads(response.read())
                finally:
                    conn.close()

            try:
                self.assertEqual(
                    submit({"map": "de_test"}), (200, {"reason": "missing"})
                )
                self.assertEqual(submit({"map": "de_test", "path": "extra"})[0], 400)
                self.assertEqual(
                    submit({"map": "de_test"}, "https://example.org")[0], 403
                )
            finally:
                server.shutdown()
