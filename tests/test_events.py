import csv
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock

from cs2_feature_builder import events, exports, frames


class EventTests(unittest.TestCase):
    def setUp(self):
        self.doc = events.template("grenades")
        self.data = exports.sample(self.doc)

    def test_fire_example_and_stable_ids(self):
        fire = exports.load_template(Path("examples/fire.json"))
        rows = events.project(fire, self.data)
        self.assertEqual(len(rows), 12)
        self.assertEqual({r["weapon"] for r in rows}, set(events.FIRE))
        self.assertEqual(len({r["event_id"] for r in rows}), 12)
        self.assertIsNone(
            next(r["effect_s"] for r in rows if r["effect_status"] == "unmatched")
        )
        fire["filters"].update(
            side="CT", player_id="P02", place="Ramp", from_s=4.0625, to_s=4.0625
        )
        fire["columns"] = ["event_id", "time_s"]
        self.assertEqual(
            events.project(fire, self.data),
            [{"event_id": rows[0]["event_id"], "time_s": 4.0625}],
        )

    def test_same_tick_distinct_throw_and_ambiguous_match(self):
        a = {
            "user_steamid": "12345",
            "user_team_num": 2,
            "tick": 10100,
            "weapon": "molotov",
            "user_name": "private",
            "user_X": 3,
            "user_Y": 7,
            "user_Z": 19,
            "user_last_place_name": "Lobby",
        }
        hit = {**a, "entityid": 8, "tick": 10200, "x": 77, "y": 4, "z": 12}
        raw = {
            "grenade_thrown": [a, dict(a, tick=9999), dict(a, is_warmup_period=True)],
            "inferno_startburn": [hit],
            "inferno_expire": [dict(hit, tick=10300)],
        }
        rows = events.normalize("grenades", raw, self.data)
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            (rows[0]["x"], rows[0]["effect_x"], rows[0]["duration_s"]),
            (3, 77, 100 / 64),
        )
        self.assertNotIn("private", json.dumps(rows))
        self.assertNotIn("12345", json.dumps(rows))
        raw["grenade_thrown"].append(a)
        rows = events.normalize("grenades", raw, self.data)
        self.assertEqual([r["effect_status"] for r in rows], ["ambiguous", "ambiguous"])
        self.assertNotEqual(rows[0]["event_id"], rows[1]["event_id"])

    def test_projectile_fallback_uses_release_tick_not_weapon_fire(self):
        # No grenade_thrown event. A second attempted throw never spawned.
        def records(rows):
            return Mock(to_dict=Mock(return_value=rows))

        parser = Mock()
        fire = {
            "user_steamid": "123",
            "tick": 10001,
            "user_X": 1,
            "weapon": "weapon_incgrenade",
        }
        parser.parse_events.return_value = [
            (
                "weapon_fire",
                records(
                    [fire, dict(fire, tick=10400), dict(fire, weapon="weapon_ak47")]
                ),
            ),
            (
                "inferno_startburn",
                records([dict(fire, tick=10090, x=701, entityid=88)]),
            ),
        ]
        actor = {
            "steamid": "123",
            "tick": 10008,
            "team_num": 3,
            "last_place_name": "Banana",
            "X": 31,
            "Y": 52,
            "Z": -10,
        }
        parser.parse_ticks.return_value = records([actor])
        spawn = {
            "steamid": "123",
            "tick": 10008,
            "grenade_type": "CMolotovProjectile",
            "grenade_entity_id": 88,
        }
        with unittest.mock.patch.object(
            events, "projectile_starts", return_value=[spawn, dict(spawn, tick=9980)]
        ):
            rows = events.extract(parser, self.data, "grenades")
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual(
            (r["tick"], r["weapon"], r["place"], r["x"], r["effect_x"]),
            (10008, "incgrenade", "Banana", 31, 701),
        )
        self.assertEqual(r["throw_source"], "projectile")
        self.assertEqual(parser.parse_ticks.call_args.kwargs["ticks"], [10008])

    def test_native_grenades_do_not_trigger_second_count(self):
        parser = Mock()
        a = {"tick": 10010, "weapon": "molotov", "user_steamid": "123"}
        parser.parse_events.return_value = [
            ("grenade_thrown", Mock(to_dict=Mock(return_value=[a]))),
            (
                "weapon_fire",
                Mock(to_dict=Mock(return_value=[dict(a, weapon="weapon_molotov")])),
            ),
        ]
        rows = events.extract(parser, self.data, "grenades")
        self.assertEqual([r["throw_source"] for r in rows], ["grenade_thrown"])
        parser.parse_grenades.assert_not_called()

    def test_projectile_segments_ignore_inventory_and_reused_id(self):
        try:
            import pandas as pd
        except ImportError:
            self.skipTest("pandas not installed")
        parser = Mock()
        parser.parse_grenades.return_value = pd.DataFrame(
            {
                "tick": [11, 10, 12, 33, 35, 35, 80],
                "steamid": ["1"] * 6 + ["2"],
                "grenade_entity_id": [42] * 7,
                "grenade_type": ["CMolotovProjectile"] * 6 + ["CMolotovGrenade"],
            }
        )
        self.assertEqual(
            [s["tick"] for s in events.projectile_starts(parser)], [10, 33, 35]
        )

    def test_unknown_fire_subtype_and_missing_player_stay_unknown(self):
        parser = Mock()
        parser.parse_events.return_value = []
        parser.parse_ticks.return_value.to_dict.return_value = []
        spawn = {
            "steamid": "123",
            "tick": 10008,
            "grenade_type": "CMolotovProjectile",
            "grenade_entity_id": 88,
        }
        with unittest.mock.patch.object(
            events, "projectile_starts", return_value=[spawn]
        ):
            self.data["datasets"]["grenades"] = events.extract(
                parser, self.data, "grenades"
            )
        self.doc["filters"] = {"weapon": "fire"}
        (row,) = events.project(self.doc, self.data)
        self.assertEqual(row["weapon"], "fire")
        self.assertIsNone(row["x"])
        self.doc["filters"] = {"weapon": "molotov"}
        self.assertFalse(events.project(self.doc, self.data))

    def test_stale_empty_grenade_cache_requests_original_only_once(self):
        with tempfile.TemporaryDirectory() as root:
            cache = Path(root)
            path = cache / "synthetic.dem"
            path.write_bytes(b"synthetic")
            digest = frames.sha256(path)
            target = cache / (digest + frames.SUFFIX)
            frames.save(
                target,
                {
                    **self.data,
                    "demo": digest,
                    "version": frames.VERSION,
                    "datasets": {"grenades": [], "damage": []},
                },
            )
            with self.assertRaises(frames.NeedsDemo):
                frames.source(self.doc, target)
            with unittest.mock.patch.object(
                events, "extract", return_value=[]
            ) as extract:
                frames.source(self.doc, path, cache=cache, factory=Mock())
                data, stats = frames.source(self.doc, target)
            self.assertIn("damage", data["datasets"])
            self.assertFalse(stats["fresh"])
            extract.assert_called_once()

    def test_combat_damage_and_pseudonyms(self):
        raw = {
            "tick": 10400,
            "user_steamid": "12",
            "attacker_steamid": "56",
            "user_team_num": 2,
            "attacker_team_num": 3,
            "weapon": "ak47",
            "hitgroup": "head",
            "headshot": True,
            "dmg_health": 130,
            "health": 0,
            "user_X": 0,
            "user_Y": 0,
            "user_Z": 0,
            "attacker_X": 3,
            "attacker_Y": 4,
            "attacker_Z": 0,
        }
        kill = events.normalize("kills", {"player_death": [raw]}, self.data)[0]
        hurt = events.normalize("damage", {"player_hurt": [raw]}, self.data)[0]
        self.assertEqual(kill["player_id"], hurt["player_id"])
        self.assertNotEqual(kill["player_id"], events.alias("another", "56"))
        self.assertEqual(
            (kill["relation"], kill["distance_units"], kill["headshot"]),
            ("enemy", 5, True),
        )
        self.assertEqual(
            (hurt["dmg_health"], hurt["hp_after"], hurt["hitgroup"]), (130, 0, "head")
        )
        self.assertIsNone(events.text("=formula"))

    def test_invalid_event_templates(self):
        for change in (
            {"dataset": "missing"},
            {"columns": []},
            {"columns": ["tick", "tick"]},
            {"columns": ["steamid"]},
            {"filters": {"from_s": 4, "to_s": 3}},
            {"filters": {"weapon": "unknown"}},
            {"filters": {"any": "x"}},
            {"map": ".."},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                exports.validate({**self.doc, **change})

    def test_empty_and_full_exports(self):
        for kind, keys in events.FIELDS.items():
            doc = events.template(kind)
            doc["columns"] = keys
            rows = events.project(doc, exports.sample(doc))
            for batch in (rows, []):
                b = exports.encode(batch, "csv", keys)
                self.assertEqual(
                    next(csv.reader(io.StringIO(b.decode("utf-8-sig")))), keys
                )
                try:
                    import pyarrow.parquet as pq
                    import xlsxwriter  # noqa: F401
                except ImportError:
                    continue
                self.assertTrue(
                    zipfile.is_zipfile(io.BytesIO(exports.encode(batch, "xlsx", keys)))
                )
                data = pq.read_table(io.BytesIO(exports.encode(batch, "parquet", keys)))
                self.assertEqual(data.column_names, keys)
                self.assertEqual(data.to_pylist(), batch)

    def test_cached_event_filters_no_reparse(self):
        with tempfile.TemporaryDirectory() as root:
            cache = Path(root)
            path = cache / "test.dem"
            path.write_bytes(b"fake")
            digest = frames.sha256(path)
            target = cache / (digest + frames.SUFFIX)
            frames.save(
                target, {**self.data, "demo": digest, "version": frames.VERSION}
            )
            factory = Mock()
            self.doc["filters"]["weapon"] = "fire"
            _, stats = frames.source(self.doc, target, factory=factory)
            self.assertFalse(stats["fresh"])
            factory.assert_not_called()
            with self.assertRaises(frames.NeedsDemo):
                frames.source(events.template("kills"), target, factory=factory)
