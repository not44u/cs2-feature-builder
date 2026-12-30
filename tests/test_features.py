import csv
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock

from cs2_feature_builder import frames
from cs2_feature_builder.exports import encode
from cs2_feature_builder.features import compute, example_template, synthetic, trade
from cs2_feature_builder.recipe import validate


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.doc = example_template()
        self.data = synthetic(self.doc)

    def row(self, index=0):
        return compute(self.doc, self.data)["features"][index]

    def test_coach_fix_refreshes_only_oversized_cached_lineups(self):
        from cs2_feature_builder import events

        tick = 11280
        participants = [
            dict(p, tick=tick, steamid=i + 1, **{frames.COACH_TEAM: 0})
            for i, p in enumerate(self.data["frames"][str(tick)])
        ]
        people = participants + [
            dict(
                participants[0],
                team_num=team,
                steamid=100 + team,
                is_alive=False,
                **{frames.COACH_TEAM: team},
            )
            for team in (2, 3)
        ]
        self.data["frames"][str(tick)].extend(people[-2:])
        self.data["datasets"] = {"loadouts-1280": [{"side": "CT", "round": 1}] * 6}
        self.doc["fields"].append(
            {"kind": "snapshot", "id": "dead", "at": 20, "life": "dead"}
        )
        parser = Mock()
        parser.parse_ticks.return_value.to_dict.return_value = people
        loadout = events.template("loadouts")
        loadout["filters"]["at_s"] = 20
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            demo = home / "sample.dem"
            demo.write_bytes(b"sample")
            digest = frames.sha256(demo)
            archive = home / (digest + frames.SUFFIX)
            self.data.update(demo=digest, version=frames.VERSION)
            frames.save(archive, self.data)

            def load(doc, path):
                return frames.source(doc, path, cache=home, factory=lambda _: parser)[0]

            with self.assertRaises(frames.NeedsDemo):
                load(self.doc, archive)
            fresh = load(self.doc, demo)
            self.assertEqual(parser.parse_ticks.call_args.kwargs["ticks"], [tick])
            self.assertIn(frames.COACH_TEAM, parser.parse_ticks.call_args.args[0])
            self.assertEqual(fresh["lineup_refresh"], ["loadouts-1280"])
            row = compute(self.doc, load(self.doc, archive))["features"][0]
            self.assertEqual((row["ct_ramp"], row["dead"]), (2, 2))
            with self.assertRaises(frames.NeedsDemo):
                load(loadout, archive)
            fresh = load(loadout, demo)
            self.assertEqual(fresh["lineup_refresh"], [])
            self.assertIn(frames.COACH_TEAM, parser.parse_ticks.call_args.args[0])
            rows = load(loadout, archive)["datasets"]["loadouts-1280"]
            self.assertEqual(len(rows), 10)
            self.assertTrue(all(r["team_equip"] is not None for r in rows))
            self.assertEqual(parser.parse_ticks.call_count, 2)

    def test_extra_unmarked_player_keeps_snapshot_unknown(self):
        tick = 11280
        squad = self.data["frames"][str(tick)]
        rows = [dict(p, tick=tick) for p in squad + [squad[0]]]
        parser = Mock()
        parser.parse_ticks.return_value.to_dict.return_value = rows
        frames.extend(self.data, parser, [tick], False)
        self.assertIsNone(self.row()["ct_ramp"])
        self.assertEqual(self.row()["t_ramp"], 0)

    def test_inferno_setup_and_later_snapshot(self):
        doc = example_template("de_inferno")
        doc["fields"].append(
            {
                "kind": "snapshot",
                "at": 30,
                "id": "t_mid_30s",
                "side": "T",
                "place": "Middle",
            }
        )
        data = synthetic(doc)
        result = compute(doc, data)
        first = result["features"][0]
        self.assertEqual(first["map"], "de_inferno")
        self.assertEqual(first["ct_banana_20s"], 2)
        self.assertEqual(first["banana_diff_20s"], 2)
        self.assertEqual(first["b_setup_20s"], 1)
        self.assertEqual(result["features"][1]["ct_banana_20s"], 0)
        self.assertIsNone(result["features"][2]["ct_banana_20s"])
        self.assertIsNone(first["t_mid_30s"])
        self.assertEqual(result["later"][0]["t_mid_30s"], 2)
        doc["cutoff"] = 30
        self.assertEqual(compute(doc, data)["features"][0]["t_mid_30s"], 2)
        self.assertFalse(any("ramp" in k or "gear" in k for k in first))
        with self.assertRaisesRegex(ValueError, "Map mismatch"):
            compute(self.doc, data)

    def test_general_preset_has_no_map_specific_filters(self):
        for name in ["*", "custom_map"]:
            doc = example_template(name)
            self.assertEqual(doc["map"], name)
            self.assertTrue(
                all("place" not in f and "box" not in f for f in doc["fields"])
            )
            result = compute(doc, synthetic(doc))["features"]
            self.assertEqual(result[0]["ct_alive_20s"], 4)
            self.assertEqual(result[0]["t_hp_20s"], 400)
            self.assertIsNone(result[2]["alive_diff_20s"])
        self.assertEqual(example_template()["fields"][0]["id"], "ct_ramp")

    def test_setup_zero_ended_and_gear(self):
        self.assertEqual(self.row()["setup"], 1)
        self.assertEqual(self.row()["gear_diff"], -1600)
        self.assertEqual(self.row(1)["ct_ramp"], 0)
        self.assertEqual(self.row(1)["setup"], 0)
        self.assertIsNone(self.row(2)["ct_ramp"])
        self.assertIsNone(self.row(2)["setup"])
        self.assertIsNotNone(self.row(2)["gear_diff"])
        self.assertNotIn("winner", self.row())
        self.assertEqual(compute(self.doc, self.data)["outcomes"][0]["winner"], "CT")

    def test_exact_end_and_incomplete(self):
        r = self.data["rounds"][0]
        r["end"] = r["start"] + 20 * 64
        self.assertIsNone(self.row()["ct_ramp"])
        self.assertEqual(compute(self.doc, self.data)["timing"][0]["status"], "ended")
        r["end"] = None
        self.assertIsNone(self.row()["ct_gear"])
        self.assertIsNone(self.row()["trade_5s"])

    def test_side_from_snapshot_not_original_roster(self):
        for p in self.data["frames"]["11280"]:
            p["team_num"] = 5 - p["team_num"]
        self.assertEqual(self.row()["ct_ramp"], 0)
        self.assertEqual(self.row()["t_ramp"], 2)

    def test_partial_frame_wrong_round_and_unknown_property(self):
        players = self.data["frames"]["11280"]
        players[0]["last_place_name"] = None
        self.assertIsNone(self.row()["ct_ramp"])
        self.assertIsNone(self.row()["ct_outside"])
        players[0]["is_alive"] = False
        self.assertEqual(self.row()["ct_ramp"], 1)
        players[0]["total_rounds_played"] = 1
        self.assertIsNone(self.row()["ct_ramp"])
        players.pop(0)
        self.assertIsNone(self.row()["ct_ramp"])
        self.assertEqual(self.row()["t_ramp"], 0)

    def test_box_is_inclusive_and_distinct_from_tag(self):
        f = self.doc["fields"][0]
        f.pop("place")
        f["box"] = [552, 604, -515, -500, -401, -400]
        self.assertEqual(self.row()["ct_ramp"], 2)
        f["box"][-2:] = [-600, -500]
        self.assertEqual(self.row()["ct_ramp"], 0)

    def test_spot_name_is_display_only_and_requires_valid_box(self):
        doc = example_template("de_inferno")
        data = synthetic(doc)
        first = doc["fields"][0]
        zone = {
            **first,
            "id": "ct_spot_1",
            "box_name": "测试点位",
            "box": [550, 570, -520, -500, -401, -399],
        }
        zone.pop("place")
        doc["fields"].append(zone)
        rows = compute(doc, data)["features"]
        self.assertEqual(rows[0]["ct_banana_20s"], 2)
        self.assertEqual(rows[0]["ct_spot_1"], 1)
        self.assertIsNone(rows[2]["ct_spot_1"])
        zone["box_name"] = "Other display name"
        self.assertEqual(rows, compute(doc, data)["features"])
        for bad in ["", "   ", "a\nb", "x" * 41, None, 42]:
            zone["box_name"] = bad
            with self.assertRaises(ValueError):
                validate(doc)
        zone.pop("box")
        zone["box_name"] = "Test"
        with self.assertRaises(ValueError):
            validate(doc)

    def test_inventory_gear_and_aggregates(self):
        f = self.doc["fields"][0]
        f.update(weapon="awp", gear="helmet", metric="health", agg="mean")
        self.assertEqual(self.row()["ct_ramp"], 100)
        f["min_value"] = 9000
        self.assertIsNone(self.row()["ct_ramp"])
        f["agg"] = "sum"
        self.assertEqual(self.row()["ct_ramp"], 0)
        f.update(min_value=0, weapon="", gear="defuser", agg="max", metric="balance")
        self.assertEqual(self.row()["ct_ramp"], 100)
        f.update(gear="any", agg="min")
        self.assertEqual(self.row()["ct_ramp"], 50)

    def test_temporal_separation_including_formulas(self):
        self.doc["fields"].append(
            {"kind": "formula", "id": "both", "expr": "trade_5s and setup"}
        )
        out = compute(self.doc, self.data)
        self.assertEqual(out["features"][0]["trade_5s"], 1)
        self.assertIsNone(out["features"][1]["trade_5s"])
        self.assertIsNone(out["features"][1]["both"])
        self.assertEqual(out["later"][1]["trade_5s"], 0)
        self.assertEqual(out["later"][1]["both"], 0)
        self.assertEqual(out["timing"][17]["available_s"], 23)
        self.assertEqual(out["timing"][17]["status"], "later")
        self.assertIsNone(out["features"][-1]["trade_5s"])
        self.doc["cutoff"] = 19
        self.assertIsNone(self.row()["setup"])
        self.assertIsNotNone(self.row()["gear_diff"])

    def test_trade_window_victim_side_and_round_boundary(self):
        r = {"start": 100, "end": 700}
        events = [[90, 8, 1, 3], [101, 1, 2, 3], [180, 7, 3, 2], [421, 4, 1, 2]]

        def value():
            return trade({"deaths": events}, r, {"window": 5})

        self.assertEqual(value(), (1, 421, "ok"))
        events[-1][-1] = 3
        self.assertEqual(value(), (0, 421, "ok"))
        events[-1] = [422, 4, 1, 2]
        self.assertEqual(value(), (0, 421, "ok"))
        r["end"] = 200
        self.assertEqual(value(), (0, 200, "ok"))
        events[1] = [101, None, None, None]
        self.assertIsNone(value()[0])

    def test_no_identifier_in_cached_deaths(self):
        row = {
            "tick": 25,
            "attacker_team_num": 2,
            "user_team_num": 3,
            "attacker_steamid": "123456789",
            "user_steamid": "987654321",
        }
        events = frames.anonymize_deaths([row, dict(row, attacker_team_num=3)])
        self.assertEqual(events, [[25, 1, 2, 2]])

    def test_formula_errors_and_operators(self):
        f = self.doc["fields"][3]
        f["expr"] = "ct_ramp / t_ramp"
        self.assertIsNone(self.row()["setup"])
        f["expr"] = "not (1 > ct_ramp) and 0 <= t_ramp < 2"
        self.assertEqual(self.row()["setup"], 1)
        for text in (
            "x",
            "1",
            "winner",
            "gear_diff",
            "ct_ramp ** 4",
            "ct_ramp[0]",
            "ct_ramp.real",
            "sum(ct_ramp)",
            "ct_ramp + '1'",
            "[ct_ramp]",
            "ct_ramp * 1e999",
            "ct_ramp or True",
            "a" * 257,
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                f["expr"] = text
                validate(self.doc)

    def test_invalid_schema(self):
        for change in (
            {"id": "winner"},
            {"id": "t_ramp"},
            {"life": "unknown"},
            {"at": True},
            {"at": -1},
            {"at": float("nan")},
            {"side": 2},
            {"box": [0, 1, 0, 1, 0, 1]},
            {"place": "", "box": [1, 0, 1, 2, 1, 2]},
            {"metric": "steamid"},
            {"code": 0},
            {"agg": "eval"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                doc = example_template()
                doc["fields"][0].update(change)
                validate(doc)
        self.doc["fields"][-1]["window"] = 0
        with self.assertRaises(ValueError):
            validate(self.doc)

    def test_csv(self):
        rows = compute(self.doc, self.data)["features"]
        csv_rows = list(
            csv.DictReader(io.StringIO(encode(rows, "csv").decode("utf-8-sig")))
        )
        self.assertEqual(csv_rows[1]["ct_ramp"], "0")
        self.assertEqual(csv_rows[2]["ct_ramp"], "")

    def test_optional_exports(self):
        try:
            import pyarrow.parquet as pq
            import xlsxwriter  # noqa: F401
        except ImportError:
            self.skipTest("Install requirements-demo.txt for binary exports")
        rows = compute(self.doc, self.data)["features"]
        self.assertEqual(
            pq.read_table(io.BytesIO(encode(rows, "parquet"))).to_pylist(), rows
        )
        with zipfile.ZipFile(io.BytesIO(encode(rows, "xlsx"))) as file:
            self.assertIn(b"autoFilter", file.read("xl/worksheets/sheet1.xml"))


class FrameTests(unittest.TestCase):
    @staticmethod
    def event(tick, played, warmup=False):
        return {"tick": tick, "total_rounds_played": played, "is_warmup_period": warmup}

    def test_warmup_restart_rollback_and_incomplete(self):
        events = {
            "round_freeze_end": [
                self.event(2, 0, True),
                self.event(5, 0),
                self.event(15, 1),
                self.event(20, 0),
                self.event(40, 1),
            ],
            "round_end": [self.event(10, 1), self.event(30, 1), self.event(42, 3)],
        }
        rows = frames.rounds(events)
        self.assertEqual([(r["start"], r["end"]) for r in rows], [(20, 30), (40, None)])

    def test_incremental_reads_cache_invalidation_and_missing_source(self):
        doc = example_template()
        doc["fields"] = doc["fields"][:2]
        parser = Mock()
        parser.parse_header.return_value = {"map_name": "de_nuke"}

        def df(rows):
            return Mock(to_dict=Mock(return_value=rows))

        parser.parse_events.return_value = [
            ("round_freeze_end", df([self.event(100, 0)])),
            ("round_end", df([self.event(2400, 1)])),
        ]
        parser.parse_ticks.return_value = df([])
        parser.parse_event.return_value = df([])
        factory = Mock(return_value=parser)
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            path = home / "sample.dem"
            path.write_bytes(b"synthetic")

            stages = []

            def load(p=path):
                stages.clear()
                return frames.source(
                    doc,
                    p,
                    cache=home,
                    factory=factory,
                    progress=lambda stage, *_: stages.append(stage),
                )

            data, stats = load()
            self.assertEqual(
                stages,
                ["fingerprint", "cache", "timeline", "snapshots", "verify", "saving"],
            )
            self.assertEqual(stats, {"ticks": 1, "deaths": False})
            archive = next(home.glob("*" + frames.SUFFIX))
            self.assertEqual(load(archive)[0], data)
            self.assertEqual(stages, ["cache"])
            doc["fields"][0]["agg"] = "sum"
            self.assertEqual(load()[1]["ticks"], 0)
            self.assertEqual(factory.call_count, 1)
            doc["fields"][0]["at"] = 15
            with self.assertRaises(frames.NeedsDemo):
                load(archive)
            self.assertEqual(load()[1]["ticks"], 1)
            self.assertEqual(parser.parse_ticks.call_args.kwargs["ticks"], [1060])
            doc["fields"].append({"id": "trade", "kind": "trade", "window": 4})
            self.assertEqual(load()[1], {"ticks": 0, "deaths": True})
            self.assertEqual(
                stages, ["fingerprint", "cache", "trades", "verify", "saving"]
            )
            self.assertEqual(parser.parse_events.call_count, 1)
            frames.save(archive, dict(data, version="obsolete"))
            with self.assertRaises(frames.NeedsDemo):
                load(archive)
            self.assertEqual(load()[1]["ticks"], 2)
            archive.write_bytes(b"partial")
            self.assertEqual(load()[1]["ticks"], 2)
            path.write_bytes(b"new content")
            self.assertNotEqual(load()[0]["demo"], data["demo"])
            self.assertNotIn(path.name.encode(), json.dumps(data).encode())

    def test_place_index_extends_old_cache_once_and_does_not_change_snapshots(self):
        doc = example_template()
        data = synthetic(doc)
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            demo = home / "synthetic.dem"
            demo.write_bytes(b"synthetic")
            digest = frames.sha256(demo)
            data.update(demo=digest, version=frames.VERSION)
            frames.save(home / (digest + frames.SUFFIX), data)
            expected = compute(doc, data)
            parser = Mock()
            labels = Mock()
            labels.dropna.return_value.unique.return_value = [
                "Outside",
                "Ramp",
                "Roof",
                "Roof",
                "",
                None,
                "x" * 65,
            ]
            parser.parse_ticks.return_value = {"last_place_name": labels}
            factory = Mock(return_value=parser)

            def load(path=None):
                return frames.source(
                    doc,
                    path,
                    digest=digest,
                    cache=home,
                    factory=factory,
                    index_places=True,
                )[0]

            with self.assertRaises(frames.NeedsDemo):
                load()
            first = load(demo)
            self.assertEqual(first["place_names"], ["Outside", "Ramp", "Roof"])
            self.assertEqual(compute(doc, first), expected)
            self.assertEqual(load(), first)
            self.assertEqual(load(demo), first)
            parser.parse_ticks.assert_called_once_with(["last_place_name"])
