"""Regression tests for local tactical maps and their full-demo data contract."""

import json
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from cs2_feature_builder import events, frames, maps, tactics
from cs2_feature_builder.web import Request


class TacticalTests(unittest.TestCase):
    def setUp(self):
        self.doc = events.template("movement", nicknames=True)
        self.doc["map"] = "de_inferno"
        self.data = tactics.example("de_inferno")

    def project(self):
        return tactics.project(self.data, {})["tactical"]

    def test_all_maps_return_full_rounds(self):
        for name, places in maps.PLACES.items():
            data = tactics.project(tactics.example(name), {})["tactical"]
            self.assertEqual(data["map"], name)
            self.assertEqual(data["focus"], places[0])
            self.assertEqual(len(data["positions"]), 10668)
            self.assertEqual(len(data["rounds"]), 6)
            self.assertEqual(data["contact"][0]["victim_place"], places[0])
        self.assertEqual(tactics.example("*")["map"], "de_nuke")

    def test_observations_and_fire(self):
        data = self.project()
        selected = [
            r
            for r in data["grenades"]
            if 5 <= r["time_s"] <= 20 and r["weapon"] in events.FIRE
        ]
        self.assertEqual(len(selected), 6)
        self.assertEqual(sum(p["effect_status"] == "matched" for p in selected), 5)
        self.assertEqual(selected[2]["event_id"], "G00012")
        self.assertIsNone(selected[2]["effect_x"])
        self.assertFalse(any(p[0] == 3 and p[1] >= 14 for p in data["positions"]))
        ct = [p for p in data["positions"] if p[1] == 20 and p[3] == "CT"]
        self.assertEqual(len({p[0] for p in ct}), 5)
        self.assertEqual(sum(p[4] == "Banana" for p in ct), 8)

    def test_first_enemy_damage_before_filter(self):
        damage = self.data["datasets"]["damage"]
        damage.insert(0, dict(damage[0], tick=10005, time_s=5 / 64, relation="ally"))
        damage.insert(
            0,
            dict(damage[0], tick=10003, time_s=3 / 64, relation="enemy", dmg_health=0),
        )
        data = self.project()
        self.assertEqual([r["time_s"] for r in data["contact"]], [8, 17, 5, 26, 11])
        self.assertEqual(data["contact"][0]["victim_id"], "P05")
        self.assertEqual([r["traded"] for r in data["opening"]], [1, 0, 1, 1, 0])
        self.assertEqual([r["delay"] for r in data["opening"]], [2, None, 4, 3, None])

    def test_missing_round_and_positions(self):
        self.data["rounds"][1]["end"] = None
        self.data["datasets"]["grenades"][0]["x"] = None
        data = self.project()
        self.assertEqual(data["incomplete"], 1)
        self.assertNotIn(2, data["rounds"])
        self.assertFalse(any(p[0] == 2 for p in data["positions"]))
        for key in ["opening", "grenades", "contact"]:
            self.assertFalse(any(p["round"] == 2 for p in data[key]))
        self.assertIsNone(data["grenades"][0]["x"])

    def test_cache_requires_all_dependencies_without_writing_roster(self):
        with tempfile.TemporaryDirectory() as tmp:
            digest = "a" * 64
            self.data.update(demo=digest, version=frames.VERSION)
            path = Path(tmp) / (digest + frames.SUFFIX)
            frames.save(path, self.data)
            self.assertNotIn("roster", frames.read(path, digest))
            data, stats = frames.source(
                self.doc, path, tactical=True, rosters={digest: {}}
            )
            self.assertFalse(stats["fresh"])
            self.assertEqual(
                len(tactics.project(data, stats)["tactical"]["opening"]), 5
            )
            del self.data["datasets"]["kills"]
            frames.save(path, self.data)
            with self.assertRaises(frames.NeedsDemo):
                frames.source(self.doc, path, tactical=True, rosters={digest: {}})

    def test_map_endpoint_opt_in_and_validation(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Request) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()

            def request(doc, atlas=True):
                connection = HTTPConnection("127.0.0.1", server.server_port, timeout=10)
                headers = {"Content-Type": "application/json"}
                if atlas:
                    headers["X-CS2-View"] = "map"
                try:
                    connection.request(
                        "POST",
                        "/preview",
                        json.dumps({"template": doc, "id": "sample"}),
                        headers,
                    )
                    response = connection.getresponse()
                    return response.status, json.loads(response.read())
                finally:
                    connection.close()

            try:
                status, r = request(self.doc)
                self.assertEqual(status, 200)
                self.assertGreater(len(r["tactical"]["positions"]), 200)
                status, r = request(self.doc, False)
                self.assertNotIn("tactical", r)
                self.assertEqual(len(r["tables"]["movement"]), 200)
                self.assertEqual(request(events.template("damage"))[0], 400)
                self.assertEqual(
                    request(dict(self.doc, filters={"side": "CT"}))[0], 400
                )
            finally:
                server.shutdown()

    def test_only_missing_input_is_parsed(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.dem"
            p.write_bytes(b"synthetic placeholder")
            digest = frames.sha256(p)
            self.data.update(demo=digest, version=frames.VERSION)
            self.data["datasets"].pop("damage")
            frames.save(Path(tmp) / (digest + frames.SUFFIX), self.data)
            with patch(
                "cs2_feature_builder.events.extract", return_value=[]
            ) as extract:
                _, stats = frames.source(
                    self.doc,
                    path=p,
                    cache=Path(tmp),
                    factory=lambda path: object(),
                    tactical=True,
                    rosters={digest: {}},
                )
            self.assertTrue(stats["fresh"])
            self.assertEqual(extract.call_count, 1)
            self.assertEqual(extract.call_args.args[2], "damage")
