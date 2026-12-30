"""Full round and full match modes share the same cached inputs."""

import csv
import io
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from cs2_feature_builder import exports, features, study, web
from cs2_feature_builder.frames import RATE


def sample():
    return exports.load_template(
        Path(__file__).resolve().parents[1] / "examples/periods.json"
    )


class PeriodTests(unittest.TestCase):
    def setUp(self):
        self.doc = sample()
        self.data = features.synthetic(self.doc)

    def test_full_totals_and_deduplication(self):
        out = features.compute(self.doc, self.data)
        match = {r["field"]: r for r in out["summary"] if r["period"] == "match"}
        self.assertEqual(match["fire_match"]["value"], 12)
        self.assertEqual(match["fire_throwers_match"]["value"], 2)
        self.assertEqual(match["banana_ct_match"]["value"], 3)
        self.assertEqual(
            match["fire_match"]["available_tick"], self.data["rounds"][-1]["end"]
        )
        self.assertEqual(
            [r["value"] for r in out["summary"] if r["field"] == "fire_per_round"],
            [2] * 6,
        )
        self.assertIsNone(out["features"][0]["fire_per_round"])
        self.assertEqual(out["later"][0]["fire_per_round"], 2)
        self.assertEqual(out["features"][2]["fire_per_round"], 2)
        self.assertNotIn("fire_match", out["features"][2])
        self.assertFalse(any(row["field"] in match for row in out["timing"]))
        self.assertEqual(
            len(
                list(
                    csv.DictReader(
                        io.StringIO(
                            exports.encode(out["summary"], "csv").decode("utf-8-sig")
                        )
                    )
                )
            ),
            15,
        )

    def test_end_inclusive_and_no_ceiling(self):
        doc = dict(self.doc, fields=self.doc["fields"][:2])
        data = self.data
        rounds = data["rounds"] = data["rounds"][:1]
        r = rounds[0]
        r["end"] = r["start"] + 315 * RATE
        event = data["datasets"]["grenades"][0]
        data["datasets"]["grenades"] = [
            dict(event, tick=t, weapon="molotov")
            for t in (r["start"] - 1, r["start"], r["end"], r["end"] + 1)
        ]
        self.assertEqual(
            [x["value"] for x in features.compute(doc, data)["summary"]], [2, 2]
        )
        data["datasets"]["grenades"] = []
        self.assertEqual(
            [x["value"] for x in features.compute(doc, data)["summary"]], [0, 0]
        )
        r["end"] = None
        self.assertTrue(
            all(
                x["status"] == "incomplete" and x["value"] is None
                for x in features.compute(doc, data)["summary"]
            )
        )

    def test_first_occurrence_and_missing_round(self):
        doc = dict(self.doc, fields=[dict(self.doc["fields"][1], measure="first_s")])
        self.assertEqual(exports.tables(doc), ("summary",))
        self.data["datasets"]["grenades"] = [
            r for r in self.data["datasets"]["grenades"] if r["round"] > 1
        ]
        first = features.compute(doc, self.data)["summary"][0]
        self.assertEqual(first["round"], 2)
        self.assertGreater(first["value"], 0)
        self.data["rounds"].pop(0)
        self.assertEqual(
            features.compute(doc, self.data)["summary"][0]["status"], "incomplete"
        )

    def test_fractional_final_segment(self):
        f = dict(self.doc["fields"][-1], measure="person_s", place="CTSpawn")
        doc = dict(self.doc, fields=[f])
        self.data["rounds"] = self.data["rounds"][:1]
        r = self.data["rounds"][0]
        r["end"] = r["start"] + 7
        self.assertEqual(
            features.compute(doc, self.data)["summary"][0]["value"], 5 * 7 / RATE
        )

    def test_validation_and_time_boundaries(self):
        f = self.doc["fields"][0]
        for bad in (
            dict(f, period="unknown"),
            dict(f, to_s=20),
            dict(f, from_s=0),
            dict(f, period=None),
        ):
            with self.assertRaises(ValueError):
                exports.validate(dict(self.doc, fields=[bad]))
        with self.assertRaisesRegex(ValueError, "match totals"):
            exports.validate(
                dict(
                    self.doc,
                    fields=[
                        *self.doc["fields"],
                        {"kind": "formula", "id": "leak", "expr": "fire_match + 1"},
                    ],
                )
            )
        filters = {
            "side": "any",
            "event": "grenades",
            "place": "",
            "weapon": "fire",
            "from_s": 0,
            "to_s": 300,
        }
        cfg = dict(
            self.doc,
            workspace="dataset",
            include=["features"],
            step=1,
            cell=128,
            normalize=False,
            filters=filters,
        )
        with self.assertRaisesRegex(ValueError, "Match totals"):
            study.validate(cfg)
        cfg.update(fields=[f])
        study.validate(cfg)
        rows = study.build(cfg, self.data, "D001")[0]["features"]
        self.assertTrue(rows and all(row["fire_per_round"] is None for row in rows))
        cfg["filters"]["to_s"] = None
        with self.assertRaises(ValueError):
            study.validate(cfg)
        cfg.update(workspace="review", include=["events"], fields=[])
        study.validate(cfg)
        self.assertTrue(study.relevant({"time_s": 400}, cfg["filters"]))

    def test_running_older_preview_cannot_share_port(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), web.Request) as previous:
            with web.local_server(previous.server_port, True) as current:
                self.assertNotEqual(previous.server_port, current.server_port)
            with (
                self.assertRaises(OSError),
                web.local_server(previous.server_port, False),
            ):
                pass
