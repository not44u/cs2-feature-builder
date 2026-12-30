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

    def test_spot_filters_release_even_when_coordinates_are_not_exported(self):
        self.doc["columns"] = ["event_id"]
        self.doc["filters"] = {
            "weapon": "fire",
            "box_name": "B",
            "box": [-10, 10, -10, 10, -65536, -495.000001],
        }
        base = dict(
            self.data["datasets"]["grenades"][0],
            weapon="molotov",
            x=10,
            y=-10,
            effect_z=-400,
        )
        self.data["datasets"]["grenades"] = [
            dict(base, z=-600, event_id="lower"),
            dict(base, z=-495, effect_z=-600, event_id="upper"),
            dict(base, z=None, event_id="unknown"),
            dict(base, z=-600, x=11, event_id="outside"),
        ]
        self.assertEqual(events.project(self.doc, self.data), [{"event_id": "lower"}])
        self.doc["filters"]["box"][-2:] = [-495, 65536]
        self.assertEqual(events.project(self.doc, self.data), [{"event_id": "upper"}])

    def test_spot_validation_and_event_tables(self):
        area = [-15, 15, -25, 25, -500, 500]
        for bad in [
            {"box_name": "No box"},
            {"box": area, "box_name": "a\nb"},
            {"box": area, "box_name": "a" * 41},
            {"box": area, "place": "Ramp"},
            {"box": area[:-1]},
            {"box": [1, 2, 3, 4, 6, 5]},
            {"box": [0, 1, 2, 3, 4, True]},
        ]:
            with self.subTest(filters=bad), self.assertRaises(ValueError):
                events.validate(dict(self.doc, filters=bad))
        for kind in events.FIELDS:
            doc = events.template(kind)
            doc["filters"].update(box=area, box_name="B")
            if kind == "firsts":
                with self.assertRaises(ValueError):
                    events.validate(doc)
            else:
                events.validate(doc)

    def test_spot_preview_uses_bounded_anonymous_context(self):
        from cs2_feature_builder.web import spot_points

        row = {"x": 0, "y": -4, "z": -400, "place": "Ramp", "player_id": "private"}
        data = {"datasets": {"movement": [row] * 6100}}
        points = spot_points(data)
        self.assertLessEqual(len(points), 3000)
        self.assertEqual(points[0], [0, -4, -400, "Ramp"])
        self.assertEqual(spot_points({}, [dict(row, z=None)]), [])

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

    def test_roster_from_original_keeps_disk_cache_and_template_anonymous(self):
        with tempfile.TemporaryDirectory() as root:
            cache = Path(root)
            path = cache / "sample.dem"
            path.write_bytes(b"sample")
            digest = frames.sha256(path)
            target = cache / (digest + frames.SUFFIX)
            pid = events.alias(digest, "42")
            self.data["datasets"]["grenades"][0]["player_id"] = pid
            frames.save(
                target, {**self.data, "demo": digest, "version": frames.VERSION}
            )
            original = target.read_bytes()
            parser = Mock()
            parser.parse_player_info.return_value.to_dict.return_value = [
                {"steamid": "42", "name": "队员 Alpha"}
            ]
            factory = Mock(return_value=parser)
            doc = events.template("grenades", nicknames=True)
            doc["filters"] = {"player_id": pid, "from_s": 4.0625, "to_s": 4.0625}
            rosters = {}
            with self.assertRaises(frames.NeedsDemo):
                frames.source(doc, target, rosters=rosters)
            data, stats = frames.source(
                doc, path, cache=cache, factory=factory, rosters=rosters
            )
            self.assertFalse(stats["fresh"])
            self.assertEqual(target.read_bytes(), original)
            self.assertNotIn("roster", frames.read(target, digest))
            self.assertNotIn("Alpha", json.dumps(doc))
            self.assertEqual(events.project(doc, data)[0]["player_name"], "队员 Alpha")
            data, _ = frames.source(doc, target, rosters=rosters)
            self.assertEqual(events.project(doc, data)[0]["player_name"], "队员 Alpha")
            parser.parse_player_info.assert_called_once()
            parser.parse_events.assert_not_called()

    def test_names_in_combat_missing_names_and_safe_csv(self):
        doc = events.template("kills", nicknames=True)
        doc["columns"] = ["player_id", "player_name", "victim_name", "assister_name"]
        data = exports.sample(doc)
        row = data["datasets"]["kills"][0]
        row["assister_id"] = "P09"
        data["roster"] = {row["player_id"]: "=1+2", row["victim_id"]: "队员乙"}
        shown = events.project(doc, data)[0]
        self.assertEqual(shown["player_name"], "=1+2")
        self.assertEqual(shown["victim_name"], "队员乙")
        self.assertEqual(shown["assister_name"], "P09")
        exported = exports.encode([shown], "csv", doc["columns"]).decode("utf-8-sig")
        self.assertIn("'=1+2", exported)
        self.assertEqual(shown["player_name"], "=1+2")

    def test_nickname_selector_keeps_duplicate_names_separate(self):
        doc = events.template("grenades", nicknames=True)
        data = exports.sample(doc)
        data["roster"] = {"P02": "Same", "P06": "Same"}
        doc["filters"] = {"player_id": "P02", "weapon": "fire", "from_s": 0, "to_s": 15}
        rows = events.project(doc, data)
        self.assertEqual(len(rows), 6)
        self.assertEqual({r["player_name"] for r in rows}, {"Same"})
        self.assertEqual({r["side"] for r in rows}, {"CT"})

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
