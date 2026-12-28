"""Synthetic rule, availability and incremental source checks."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from cs2_feature_builder import coach, events, exports, features, frames
from cs2_feature_builder.recipe import validate


class CoachTests(unittest.TestCase):
    def setUp(self):
        self.doc = exports.load_template(Path("examples/coach.json"))
        self.data = features.synthetic(self.doc)
        self.r = self.data["rounds"][0]
        self.start = self.r["start"]
        self.fields = self.doc["fields"]
        self.rows = coach.by_round(self.data, self.doc)[1]

    def cell(self, k, **params):
        return coach.compute(
            self.data, self.rows, self.r, dict(self.fields[k], **params)
        )

    def test_full_template_and_timing(self):
        self.doc["cutoff"] = 7
        self.fields.append(
            {"kind": "formula", "id": "derived", "expr": "ct_before_banana_hit + 1"}
        )
        result = features.compute(self.doc, self.data)
        now, later = result["features"][0], result["later"][0]
        self.assertIsNone(now["ct_before_banana_hit"])
        self.assertEqual(later["ct_before_banana_hit"], 0)
        self.assertEqual(later["derived"], 1)
        self.assertEqual(result["timing"][2]["available_s"], 8)
        self.assertEqual(result["timing"][10]["available_s"], 8)
        self.assertEqual(later["banana_fire_30s"], 1)
        self.assertEqual(later["fire_and_two_ct"], 1)
        self.assertIsNone(result["later"][2]["banana_fire_30s"])
        self.assertIsNone(result["features"][-1]["first_death_support"])
        self.assertIsNone(result["later"][-1]["hit_to_kill_5s"])
        self.assertNotIn("winner", now)

    def test_interval_closed_bounds_and_zero(self):
        first = self.rows["grenades"][0]
        at = first["time_s"]
        self.assertEqual(self.cell(1, to_s=at), (1, first["tick"], "ok"))
        self.assertEqual(self.cell(1, from_s=at)[0], 1)
        self.assertEqual(self.cell(1, from_s=at + 1)[0], 0)
        self.assertEqual(self.cell(1, from_s=at + 1, measure="first_s")[2], "no_event")
        self.assertEqual(self.cell(1, measure="players")[0], 1)
        self.assertEqual(self.cell(1, to_s=60)[2], "ended")
        self.assertEqual(
            self.cell(1, to_s=60, measure="first_s"), (at, first["tick"], "ok")
        )
        first["place"] = None
        self.assertEqual(self.cell(1)[2], "unknown")
        first["weapon"] = "fire"
        self.assertEqual(
            self.cell(1, on={"event": "grenades", "weapon": "molotov"})[2], "unknown"
        )
        self.assertEqual(self.cell(1, on={"event": "grenades", "weapon": "fire"})[0], 2)
        self.assertEqual(
            self.cell(
                1,
                on={
                    "event": "grenades",
                    "weapon": "fire",
                    "side": "T",
                    "place": "Banana",
                },
            )[0],
            0,
        )

    def test_damage_actor_vs_victim_and_exclusions(self):
        on = {"event": "damage", "place": "Banana", "side": "T"}
        self.assertEqual(self.cell(1, on=on)[0], 0)
        on["location"] = "victim"
        self.assertEqual(self.cell(1, on=on, measure="damage_sum")[0], 68)
        outer = self.rows["damage"][0]
        for rel in ("self", "ally"):
            outer["relation"] = rel
            self.assertEqual(self.cell(1, on=on)[0], 0)
        outer.update(relation=None, weapon="world")
        self.assertEqual(self.cell(1, on=on)[0], 0)
        outer.update(relation=None, weapon="ak47")
        self.assertEqual(self.cell(1, on=on)[2], "unknown")

    def test_trigger_edge_and_future_window(self):
        self.assertEqual(self.cell(2, offset=-9)[2], "before_freeze")
        self.assertEqual(self.cell(2, offset=48)[2], "ended")
        self.assertEqual(
            self.cell(2, on={"event": "damage", "place": "Unknown"})[2], "no_event"
        )
        self.assertEqual(self.cell(2, offset=12), (2, self.start + 20 * 64, "ok"))
        self.r["end"] = None
        for i in range(1, 8):
            self.assertEqual(self.cell(i)[2], "incomplete")

    def test_no_cross_round_or_same_tick(self):
        first = self.rows["damage"][0]
        at = first["tick"]
        follow = self.rows["kills"][0]
        self.rows["kills"] = [dict(follow, tick=at), dict(follow, tick=at + 320)]
        self.assertEqual(self.cell(3, measure="delay_s"), (5, at + 320, "ok"))
        self.rows["kills"][-1]["tick"] += 1
        self.assertEqual(self.cell(3), (0, at + 320, "ok"))
        self.assertEqual(self.cell(3, measure="delay_s")[2], "no_followup")
        self.r["end"] = at + 63
        self.assertEqual(self.cell(3), (0, at + 63, "ok"))
        self.rows["damage"] = []
        self.assertEqual(self.cell(3)[2], "no_event")

    def test_linked_participants_and_bomb(self):
        first = self.rows["kills"][0]
        first["player_id"] = "P08"
        self.assertEqual(self.cell(3, match="same_actor")[0], 0)
        self.assertEqual(self.cell(3, match="same_victim")[0], 1)
        self.assertEqual(self.cell(3, match="same_pair")[0], 0)
        self.assertEqual(self.cell(3, match="same_side", measure="delay_s")[0], 1)
        self.assertEqual(self.cell(3, match="opposite_side", measure="delay_s")[0], 3)
        self.rows["bomb"] = [dict(first, action="plant")]
        self.assertEqual(self.cell(3, then={"event": "plant"}, match="same_side")[0], 1)
        self.assertEqual(self.cell(1, on={"event": "defuse"})[0], 0)

    def test_xyz_nearest_live_ally_excludes_victim(self):
        first = self.rows["kills"][0]
        tick = first["tick"]
        self.assertEqual(self.cell(4, measure="duel")[0], first["distance_units"])
        players = self.data["frames"][str(tick)]
        first.update(victim_x=0, victim_y=0, victim_z=0)
        for i, p in enumerate(players):
            p.update(X=0, Y=0, Z=0, is_alive=i in (0, 1, 4, 6))
        players[0].update(X=3, Y=4, Z=12)
        players[1]["Z"] = 14
        self.assertEqual(self.cell(4), (13, tick, "ok"))
        players[0]["X"] = None
        self.assertEqual(self.cell(4)[2], "unknown")
        players[0]["is_alive"] = players[1]["is_alive"] = False
        self.assertEqual(self.cell(4)[2], "no_ally")
        players.pop(0)
        self.assertEqual(self.cell(4)[2], "missing_tick")

    def test_presence_entry_duration_and_returns(self):
        self.assertEqual(self.cell(5)[0], 7.5)
        self.assertEqual(self.cell(5, from_s=10)[2], "no_event")
        self.assertEqual(self.cell(5, from_s=10, measure="first_seen_s")[0], 10)
        self.assertEqual(self.cell(5, measure="players")[0], 2)
        self.assertEqual(self.cell(6)[0], 44.5)
        self.assertEqual(self.cell(7)[0], 0)
        gap = next(
            p
            for p in self.rows["movement"]
            if p["time_s"] == 12 and p["player_id"] == "P01"
        )
        gap["place"] = "Middle"
        self.assertEqual(self.cell(5, measure="exit_s")[0], 12)
        self.assertEqual(self.cell(6)[0], 44.25)
        self.assertEqual(self.cell(7)[0], 1)
        gap["place"] = None
        self.assertEqual(self.cell(6)[2], "unknown")
        self.rows["movement"].remove(gap)
        self.assertEqual(self.cell(7)[2], "missing_tick")
        self.assertEqual(self.cell(5)[0], 7.5)

    def test_death_is_not_exit_and_xyz_is_inclusive(self):
        for p in self.rows["movement"]:
            p["place"] = "Banana" if p["player_id"] == "P05" else "Middle"
        self.assertEqual(self.cell(5, measure="exit_s")[2], "no_event")
        self.assertEqual(self.cell(6)[0], 9)
        self.assertEqual(self.cell(7)[0], 0)
        f = self.fields[5]
        f.pop("place")
        f["box"] = [552, 604, -515, -500, -401, -400]
        self.assertEqual(self.cell(5, from_s=15, measure="players")[0], 2)
        f["box"][-2:] = [-700, -600]
        self.assertEqual(self.cell(5, from_s=15, measure="players")[0], 0)

    def test_strict_schema(self):
        for i, params in [
            (1, {"from_s": 31}),
            (1, {"to_s": True}),
            (1, {"measure": "damage_sum"}),
            (1, {"on": {"event": "grenades", "weapon": "rifle"}}),
            (2, {"offset": -301}),
            (2, {"at": 0}),
            (2, {"on": {"event": "damage", "code": "x"}}),
            (3, {"window": 0}),
            (3, {"then": {"event": "plant"}}),
            (3, {"match": "fake"}),
            (4, {"on": {"event": "plant"}}),
            (4, {"on": None}),
            (4, {"measure": "visibility"}),
            (5, {"place": ""}),
            (5, {"box": [0, 1] * 3}),
            (5, {"to_s": 1.2}),
            (5, {"side": "other"}),
        ]:
            with self.subTest(i=i, params=params), self.assertRaises(ValueError):
                validate(dict(self.doc, fields=[dict(self.fields[i], **params)]))

    def test_cached_kills_supply_legacy_opening_trades(self):
        before = features.compute(self.doc, self.data)
        with tempfile.TemporaryDirectory() as tmp:
            digest = "a" * 64
            file = Path(tmp) / (digest + frames.SUFFIX)
            self.data.update(
                demo=digest, version=frames.VERSION, projectiles_checked=True
            )
            del self.data["deaths"]
            frames.save(file, self.data)
            restored, reads = frames.source(self.doc, file)
            self.assertFalse(reads["deaths"])
            restored["demo"] = "sample"
            self.assertEqual(before, features.compute(self.doc, restored))

    def test_incremental_tables_frames_and_old_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            path = home / "mock.dem"
            path.write_bytes(b"fixture")
            digest = frames.sha256(path)
            self.data.update(
                demo=digest, version=frames.VERSION, projectiles_checked=True
            )
            file = home / (digest + frames.SUFFIX)
            frames.save(file, self.data)
            cached, reads = frames.source(self.doc, file)
            self.assertEqual(reads["ticks"], 0)
            self.assertEqual(
                features.compute(self.doc, cached),
                features.compute(self.doc, self.data),
            )
            first_tick = self.rows["kills"][0]["tick"]
            old = self.data["frames"][str(first_tick)]
            for p in old:
                p.pop("player_id")
            frames.save(file, self.data)
            with self.assertRaises(frames.NeedsDemo):
                frames.source(self.doc, file)
            only = dict(self.doc, fields=[self.fields[0], self.fields[2]])
            self.assertEqual(frames.source(only, file)[1]["ticks"], 0)
            parser = Mock()
            parser.parse_ticks.return_value.to_dict.return_value = [
                dict(p, tick=first_tick, steamid=123456789 + i)
                for i, p in enumerate(old)
            ]
            updated, reads = frames.source(
                self.doc, path, cache=home, factory=lambda _: parser
            )
            self.assertEqual(reads["ticks"], 1)
            self.assertEqual(parser.parse_ticks.call_args.kwargs["ticks"], [first_tick])
            self.assertNotIn("123456789", json.dumps(updated))
            parser.parse_events.assert_not_called()

    def test_deduplicate_event_tables_and_no_parse_all_ticks(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            path = home / "mock.dem"
            path.write_bytes(b"fixture")
            digest = frames.sha256(path)
            self.data.update(demo=digest, version=frames.VERSION)
            del self.data["datasets"]["damage"]
            file = home / (digest + frames.SUFFIX)
            frames.save(file, self.data)
            doc = dict(
                self.doc,
                fields=[self.fields[3], dict(self.fields[3], id="other", window=2)],
            )
            with self.assertRaises(frames.NeedsDemo):
                frames.source(doc, file)
            parser = Mock()
            with patch.object(events, "extract", return_value=[]) as read:
                frames.source(doc, path, cache=home, factory=lambda _: parser)
                read.assert_called_once()
                self.assertEqual(read.call_args.args[2], "damage")
            parser.parse_ticks.assert_not_called()
            self.assertEqual(
                frames.source(events.template("damage"), file)[1]["fresh"], False
            )
