"""Tests for the shared coach and dataset workspaces."""

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from cs2_feature_builder import frames, maps, package, study


def template():
    return {
        **maps.example_template("de_inferno"),
        "workspace": "dataset",
        "include": list(study.TABLES),
        "step": 1,
        "cell": 128,
        "normalize": True,
        "filters": {
            "side": "any",
            "event": "all",
            "place": "",
            "weapon": "",
            "from_s": 0,
            "to_s": 300,
        },
    }


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.doc = template()
        self.data, _ = study.load(self.doc, key="sample")

    def tables(self):
        return study.build(self.doc, self.data, "D001")[0]

    def test_cutoff_and_unknown(self):
        self.data["rounds"][0]["end"] = (
            self.data["rounds"][0]["start"] + 20 * frames.RATE
        )
        self.data["rounds"][1]["winner"] = None
        self.data["rounds"][-1]["end"] = None
        out, labels, why = study.build(self.doc, self.data, "D001")
        self.assertEqual(why, {"ended": 2, "incomplete": 1})
        self.assertIsNone(labels[2])
        self.assertEqual(set(labels), {2, 4, 5})
        self.assertEqual(out["features"][0]["ct_banana_20s"], 0)
        self.assertIsNone(out["features"][0]["trade_5s"])
        for table, rows in out.items():
            self.assertTrue(all(r["round"] in labels for r in rows))
            if table not in ("labels", "timing"):
                self.assertFalse(
                    any(
                        "ct_win" in r
                        or "winner" in r
                        or "available_s" in r
                        or r.get("time_s", 0) > 20
                        for r in rows
                    )
                )

    def test_post_cutoff_changes_do_not_change_inputs(self):
        initial = self.tables()
        for kind, rows in self.data["datasets"].items():
            for p in rows:
                if p["time_s"] > 20:
                    p.update(x=-10000, place="NEW")
                if kind == "grenades":
                    p.update(effect_s=45, effect_x=99999, duration_s=400)
        self.data["rounds"][0]["winner"] = "T"
        after = self.tables()
        for key in study.TABLES:
            self.assertEqual(initial[key], after[key])
        self.assertNotEqual(initial["labels"], after["labels"])

    def test_player_distance_grid_and_encoding(self):
        out = self.tables()
        self.assertEqual(len(out["players"]), 50)
        self.assertEqual(
            sum(r["ct_n"] + r["t_n"] for r in out["grid"]), len(out["positions"])
        )
        self.assertTrue(any(r["cell_z"] < 0 for r in out["grid"]))
        self.assertTrue(
            all(
                r["is_ct"] == int(r["side"] == "CT") and r["x_scaled"] == r["x"] / 1024
                for r in out["positions"]
            )
        )
        self.assertTrue(any(p["distance_xy"] > 0 for p in out["players"]))
        self.assertTrue(all(r["event_id"] for r in out["events"]))
        self.assertNotIn("effect_s", out["events"][0])

    def test_adjacent_labels_only(self):
        p = {"round": 1, "player_id": "P1", "side": "CT", "place": "A", "tick": 0}
        samples = [
            p,
            dict(p, place="B", tick=16),
            dict(p, place="C", tick=48),
            dict(p, place=None, tick=64),
            dict(p, place="A", tick=80),
            dict(p, round=2, place="B", tick=96),
        ]
        rows = list(study.transitions(samples))
        self.assertEqual([(r["from_place"], r["place"]) for r in rows], [("A", "B")])

    def test_filtered_review_and_prediction_are_different(self):
        self.doc.update(workspace="review", include=["events"], fields=[])
        self.doc["filters"].update(event="grenades", weapon="fire", from_s=5, to_s=20)
        self.assertEqual(study.sources(self.doc), ["grenades"])
        self.assertEqual(len(self.tables()["events"]), 6)
        self.doc["workspace"] = "dataset"
        self.assertEqual(len(self.tables()["events"]), 5)
        self.doc["filters"].update(event="contact", weapon="", side="CT", from_s=0)
        self.assertEqual(self.tables()["events"], [])

    def test_statistics_and_schema(self):
        self.doc["fields"] = [
            {
                "kind": "snapshot",
                "id": k,
                "at": 0,
                "side": "CT",
                "metric": "balance",
                "agg": k,
            }
            for k in ("mean", "median", "std")
        ]
        data = study.load(self.doc, key="sample")[0]
        row = study.build(self.doc, data, "D001")[0]["features"][0]
        self.assertEqual(row["median"], 150)
        self.assertAlmostEqual(row["std"], (5000) ** 0.5)
        schema = package.dictionary(self.doc)
        for k, cols in study.columns(self.doc).items():
            self.assertEqual([d["column"] for d in schema if d["table"] == k], cols)

    def test_archive_has_no_roster_and_roundtrips(self):
        raw = package.archive(self.doc, ["sample", "sample"], "csv")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(json.loads(z.read("template.json")), self.doc)
            meta = json.loads(z.read("metadata.json"))
            self.assertTrue(meta["synthetic"])
            self.assertEqual(len(meta["sources"]), 1)
            self.assertEqual(meta["totals"]["labels"], 5)
            self.assertNotIn(b"Player 01", b"".join(z.read(p) for p in z.namelist()))
            self.assertIn(b"ct_win", z.read("labels.csv"))
            self.assertNotIn(b"ct_win", z.read("features.csv"))

    def test_two_demos_isolated(self):
        self.data["roster"] = {"P01": "Private nickname"}
        with patch.object(study, "load", return_value=(self.data, {})):
            raw = package.archive(self.doc, ["a" * 64, "b" * 64, "a" * 64], "csv")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertIn(b"D001", z.read("D001/features.csv"))
            self.assertIn(b"D002", z.read("D002/labels.csv"))
            payload = b"".join(z.read(k) for k in z.namelist())
            self.assertNotIn(b"Private nickname", payload)
            self.assertNotIn(b"a" * 64, payload)

    def test_empty_parquet_has_schema(self):
        try:
            import pyarrow.parquet as pq
        except ImportError:
            self.skipTest("optional Parquet")
        self.doc["cutoff"] = 300
        z = zipfile.ZipFile(
            io.BytesIO(package.archive(self.doc, ["sample"], "parquet"))
        )
        for key, columns in study.columns(self.doc).items():
            table = pq.read_table(io.BytesIO(z.read(key + ".parquet")))
            self.assertEqual(table.num_rows, 0)
            self.assertEqual(table.column_names, columns)

    def test_invalid_template_rejected(self):
        for update in (
            {"fields": []},
            {"map": "../test"},
            {"step": True},
            {"cell": 0},
            {"cutoff": float("nan")},
            {"include": ["events", "events"]},
            {"normalize": 1},
            {"bad": 1},
        ):
            with self.assertRaises(ValueError):
                study.validate(dict(self.doc, **update))
        with self.assertRaises(ValueError):
            package.archive(self.doc, ["sample", "a" * 64], "csv")
        with self.assertRaises(ValueError):
            study.validate(
                dict(self.doc, filters=dict(self.doc["filters"], from_s=9, to_s=1))
            )
        with self.assertRaises(ValueError):
            study.validate(
                dict(
                    self.doc,
                    fields=[{"kind": "formula", "id": "bad", "expr": "open('foo')"}],
                )
            )

    def test_selective_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            digest = "a" * 64
            data = dict(self.data, demo=digest, version=frames.VERSION)
            del data["datasets"]["grenades"]
            frames.save(folder / (digest + frames.SUFFIX), data)
            cfg = dict(self.doc, include=["transitions"], fields=[])
            _, stats = study.load(cfg, key=digest, cache=folder)
            self.assertEqual(stats["ticks"], 0)
            with self.assertRaises(frames.NeedsDemo):
                study.load(self.doc, key=digest, cache=folder)
