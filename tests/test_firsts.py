"""Check one-click event snapshots against the underlying per-event tables."""

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from cs2_feature_builder import events, exports, firsts, frames
from cs2_feature_builder.__main__ import main


class FirstEventsTests(unittest.TestCase):
    def setUp(self):
        self.doc = events.template("firsts", nicknames=True)
        self.doc["map"] = "de_inferno"
        self.data = exports.sample(self.doc)
        self.raw = self.data["datasets"]["damage"]

    def test_first_damage_uses_victim_position_and_time(self):
        self.assertEqual(
            exports.load_template(Path("examples/first-hurt.json")),
            events.template("firsts", nicknames=True),
        )
        first = self.raw[0]
        earlier = dict(
            first,
            tick=first["tick"] - 64,
            time_s=7,
            victim_place="Middle",
            victim_x=123,
            event_id="early",
        )
        self.raw.extend([earlier, dict(earlier, event_id="tie", victim_place="Other")])
        rows = events.project(self.doc, self.data)
        self.assertEqual(len(rows), 10)
        r = rows[0]
        self.assertEqual(
            (
                r["time_s"],
                r["event_id"],
                r["player_name"],
                r["place"],
                r["side"],
                r["x"],
            ),
            (7, "early", "Player 05", "Middle", "CT", 123),
        )
        self.assertEqual(
            (r["other_name"], r["other_place"]), ("Player 10", first["place"])
        )
        self.assertEqual(self.raw[0]["victim_place"], "Banana")
        self.doc["filters"].update(round=1, from_s=8, player_id="P05")
        self.assertEqual(events.project(self.doc, self.data), [])

    def test_sources_enemy_only_and_missing_location(self):
        first = self.raw[0]
        self.raw.extend(
            [
                dict(
                    first,
                    relation=None,
                    weapon="fall",
                    dmg_health=4,
                    time_s=2,
                    tick=10128,
                    player_id=None,
                    victim_place=None,
                ),
                dict(first, dmg_health=0, time_s=1, tick=10064),
                dict(first, time_s=-1, tick=9936),
            ]
        )
        self.doc["filters"]["scope"] = "round"
        rows = events.project(self.doc, self.data)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["time_s"], 2)
        self.assertIsNone(rows[0]["place"])
        self.assertIsNone(rows[0]["other_name"])
        self.doc["filters"]["event"] = "enemy_hurt"
        self.assertEqual(events.project(self.doc, self.data)[0]["time_s"], 8)
        self.doc["filters"]["event"] = "dealt"
        actor = events.project(self.doc, self.data)[0]
        self.assertEqual(
            (actor["player_name"], actor["other_name"], actor["other_place"]),
            ("Player 10", "Player 05", "Banana"),
        )

    def test_unique_id_per_round_duplicate_names_and_no_identity(self):
        self.data["roster"]["P10"] = "Player 05"
        self.raw.append(dict(self.raw[0], victim_id=None))
        self.doc["columns"].append("player_id")
        rows = events.project(self.doc, self.data)
        self.assertEqual(len(rows), 10)
        self.assertEqual({r["player_id"] for r in rows}, {"P05", "P10"})
        self.assertEqual({r["player_name"] for r in rows}, {"Player 05"})
        self.doc["filters"].update(scope="round", side="T")
        self.assertEqual(events.project(self.doc, self.data), [])

    def test_variants_and_role_specific_exports(self):
        for event in firsts.SOURCES:
            with self.subTest(event=event):
                doc = events.template("firsts", event=event)
                doc["columns"] = events.with_names(firsts.fields(event))
                rows = events.project(doc, exports.sample(doc))
                self.assertTrue(rows)
                self.assertEqual(
                    len(rows), len({(r["round"], r["player_id"]) for r in rows})
                )
                self.assertEqual({r["event"] for r in rows}, {event})
                data = exports.encode(rows, "csv", doc["columns"])
                self.assertEqual(
                    len(list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))),
                    len(rows),
                )
                try:
                    import pyarrow.parquet as pq
                except ImportError:
                    continue
                table = pq.read_table(
                    io.BytesIO(exports.encode(rows, "parquet", doc["columns"]))
                )
                self.assertEqual(rows, table.to_pylist())

    def test_first_fire_is_not_first_grenade(self):
        doc = events.template("firsts", event="fire_throw")
        data = exports.sample(doc)
        first = data["datasets"]["grenades"][0]
        data["datasets"]["grenades"].append(
            dict(first, time_s=1, tick=10064, weapon="flashbang")
        )
        self.assertEqual(events.project(doc, data)[0]["weapon"], "incgrenade")
        doc["filters"]["event"] = "throw"
        self.assertEqual(events.project(doc, data)[0]["weapon"], "flashbang")

    def test_reuses_pseudonymous_cache_and_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            digest = "b" * 64
            path = dest / (digest + frames.SUFFIX)
            self.data.update(version=frames.VERSION, demo=digest)
            frames.save(path, self.data)
            factory = Mock()
            doc = events.template("firsts")
            data, reads = frames.source(doc, path, factory=factory)
            self.assertFalse(reads["fresh"])
            self.assertNotIn("roster", data)
            self.assertNotIn("firsts", data["datasets"])
            factory.assert_not_called()
            with self.assertRaises(frames.NeedsDemo):
                frames.source(self.doc, path)
            with self.assertRaises(frames.NeedsDemo):
                frames.source(events.template("firsts", event="kill"), path)
            self.assertEqual(
                main(
                    [
                        "features",
                        str(path),
                        "--dataset",
                        "firsts",
                        "--event",
                        "enemy_hurt",
                        "--scope",
                        "round",
                        "--out",
                        tmp,
                    ]
                ),
                0,
            )
            with (dest / "firsts.csv").open(encoding="utf-8-sig") as out:
                rows = list(csv.DictReader(out))
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[0]["player_id"], "P05")
            self.assertNotIn("Player 05", json.dumps(rows))

    def test_invalid_options_and_columns(self):
        for filters in (
            {},
            {"event": "other"},
            {"event": {}},
            {"event": "hurt", "scope": "a"},
            {"event": "throw", "place": "Ramp"},
            {"event": "hurt", "from_s": 20, "to_s": 10},
        ):
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                events.validate(dict(self.doc, filters=filters, columns=["round"]))
        with self.assertRaises(ValueError):
            events.validate(dict(self.doc, filters={"event": "plant"}))
        with self.assertRaises(ValueError):
            events.validate(dict(self.doc, columns=["victim_id"]))

    def test_protected_csv_names_for_both_participants(self):
        self.data["roster"].update(P05="=test", P10="+test")
        row = events.project(self.doc, self.data)[0]
        csvdata = exports.encode([row], "csv", self.doc["columns"]).decode("utf-8-sig")
        self.assertIn("'=test", csvdata)
        self.assertIn("'+test", csvdata)
