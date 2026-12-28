"""Preview datasets use invented events and player traces only."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from cs2_feature_builder import events, exports, frames, tracking
from cs2_feature_builder.__main__ import main


def point(offset, place="Ramp", z=-400):
    return {
        "round": 1,
        "tick": 640 + offset,
        "time_s": offset / 64,
        "origin": 640,
        "event_id": "M" + str(offset),
        "player_id": "P1",
        "side": "CT",
        "place": place,
        "x": offset,
        "y": 0,
        "z": z,
    }


class TrackingTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "demo": "sample",
            "map": "de_nuke",
            "rounds": [{"round": 1, "start": 640, "end": 768}],
        }

    def test_round_filter_retains_event_ids(self):
        doc = events.template("grenades")
        data = exports.sample(doc)
        original = events.project(doc, data)
        doc["filters"]["round"] = 2
        self.assertEqual(
            events.project(doc, data), [r for r in original if r["round"] == 2]
        )
        for bad in (False, 0, -1, 1.5, "2"):
            doc["filters"]["round"] = bad
            with self.assertRaises(ValueError):
                events.validate(doc)

    def test_movement_interval_and_gaps(self):
        path = [point(i) for i in (0, 16, 32, 64, 80, 96)]
        rows = list(tracking.movement(path, 32))
        self.assertEqual([r["speed_xy"] for r in rows], [None, 64, None, 64])
        self.assertEqual(rows[1]["delta_xy"], 32)
        doc = events.template("movement")
        doc["filters"].update(step_s=0.5, from_s=0.5, to_s=1)
        self.data["datasets"] = {"movement": path}
        self.assertEqual(
            [r["time_s"] for r in events.project(doc, self.data)], [0.5, 1]
        )

    def test_observed_stays_not_inferred_exits(self):
        path = [
            point(0),
            point(16),
            point(32, "Outside"),
            point(48),
            point(64, None),
            point(80),
            point(112),
        ]
        rows = tracking.visits(self.data, path, None)
        self.assertEqual(
            [r["exit_reason"] for r in rows],
            ["label_change", "label_change", "signal_lost", "signal_lost", "round_end"],
        )
        self.assertEqual([r["visit_no"] for r in rows], [1, 1, 2, 3, 4])
        self.assertEqual(rows[0]["duration_s"], 0.5)
        self.assertEqual(rows[0]["exit_x"], 32)
        self.assertNotIn("exit_s", rows[2])
        self.assertNotIn("duration_s", rows[3])
        self.assertEqual(rows[4]["exit_s"], 2)

    def test_height_and_unknown_coordinates(self):
        path = [point(0), point(16, z=-600), point(32), point(48, z=None)]
        doc = events.template("visits")
        doc["filters"]["box"] = [0, 99, -10, 10, -500, -400]
        self.data["datasets"] = {"movement": path}
        rows = events.project(doc, self.data)
        self.assertEqual([r["exit_reason"] for r in rows], ["left_box", "signal_lost"])
        self.assertEqual(rows[0]["exit_s"], 0.25)
        self.assertIsNone(rows[1]["duration_s"])
        self.assertEqual(rows[1]["place"], "XYZ")

    def test_side_totals_need_complete_rosters(self):
        rows = [
            {
                "round": 1,
                "side": side,
                "player_id": str(i),
                "equip_value": 100 if side == "CT" else 80,
            }
            for side in ("CT", "T")
            for i in range(5)
        ]
        tracking.totals(rows)
        self.assertEqual((rows[0]["equip_diff"], rows[-1]["equip_diff"]), (100, -100))
        rows[-1]["player_id"] = "0"
        tracking.totals(rows)
        self.assertIsNone(rows[0]["equip_diff"])
        self.assertIsNone(rows[-1]["team_equip"])
        self.assertEqual(rows[0]["team_equip"], 500)

    def test_pre_freeze_restarts_and_bomb_site(self):
        start = {"is_warmup_period": False, "total_rounds_played": 0}
        feed = {
            "round_start": [dict(start, tick=t) for t in (100, 440)],
            "bomb_pickup": [
                {"tick": 220},
                {"tick": 500, "is_warmup_period": True},
                {"tick": 576},
            ],
            "bomb_defused": [
                {
                    "tick": 768,
                    "user_last_place_name": "BombsiteB",
                    "site": 34,
                    "user_has_defuser": True,
                },
                {"tick": 769},
            ],
        }
        rows = tracking.timeline_events(self.data, "bomb", feed)
        self.assertEqual([r["time_s"] for r in rows], [-1, 2])
        self.assertEqual(
            (rows[-1]["site"], rows[-1]["site_id"], rows[-1]["has_kit"]),
            ("B", 34, True),
        )
        self.assertNotIn("site", rows[0])

    def test_observed_costs_and_ambiguous_items(self):
        raw = [
            {
                "tick": t,
                "steamid": "1",
                "item_name": "Smoke Grenade",
                "cost": 300,
                "was_sold": (t == 660),
            }
            for t in (650, 660, 670, 680, 690, 690, 700)
        ]
        rows = tracking.timeline_events(self.data, "purchases", {"item_purchase": raw})
        pid = rows[0]["player_id"]
        cash = {}
        for t, delta in [(650, 300), (660, 300), (670, 0), (680, 100), (690, 600)]:
            cash[pid, t - 1] = 1000
            cash[pid, t] = 1000 - delta
        tracking.reconcile(rows, cash)
        self.assertEqual(
            [r["payment_status"] for r in rows],
            [
                "matched",
                "matched",
                "no_debit",
                "other",
                "shared_tick",
                "shared_tick",
                "unknown",
            ],
        )
        self.assertEqual([r["verified_cost"] for r in rows], [300] + [None] * 6)
        self.assertIsNone(rows[-2]["cash_drop"])
        self.assertEqual(rows[2]["cash_drop"], 0)

    def test_empty_requests_never_parse_all_ticks(self):
        parser = Mock()
        parser.parse_events.return_value = []
        for kind in ("purchases", "loadouts"):
            doc = events.template(kind)
            if kind == "loadouts":
                doc["filters"] = {"at_s": 2}
            self.assertEqual(tracking.extract(parser, self.data, doc), [])
        parser.parse_ticks.assert_not_called()

    def test_bad_filters(self):
        for kind, filters in [
            ("movement", {"step_s": True}),
            ("movement", {"step_s": 0.1}),
            ("visits", {"box": [1, 2, 3, 4, 5, 5]}),
            ("visits", {"place": "Ramp", "box": [1, 2, 3, 4, 5, 6]}),
            ("loadouts", {"at_s": 301}),
            ("loadouts", {"from_s": 0}),
            ("bomb", {"action": "invalid"}),
            ("purchases", {"payment_status": "paid"}),
            ("purchases", {"from_s": -4000}),
            ("kills", {"from_s": -1}),
        ]:
            with (
                self.subTest(kind=kind, filters=filters),
                self.assertRaises(ValueError),
            ):
                events.validate(dict(events.template(kind), filters=filters))

    def test_cache_reuse_without_raw_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            digest = "a" * 64
            file = Path(tmp) / (digest + frames.SUFFIX)
            self.data.update(
                demo=digest,
                version=frames.VERSION,
                datasets={"movement": [point(0)], "loadouts-0": []},
            )
            frames.save(file, self.data)
            for kind in ("visits", "movement", "loadouts"):
                doc = events.template(kind)
                data, reads = frames.source(doc, path=file)
                self.assertFalse(reads["fresh"])
                self.assertEqual(
                    len(events.project(doc, data)), int(kind != "loadouts")
                )
            doc["filters"] = {"at_s": 1}
            with self.assertRaises(frames.NeedsDemo):
                frames.source(doc, path=file)

    def test_cli_and_example_templates(self):
        for kind, n in (("visits", 9), ("loadouts", 60)):
            doc = exports.load_template(Path("examples") / f"{kind}.json")
            self.assertEqual(len(events.project(doc, exports.sample(doc))), n)
        with tempfile.TemporaryDirectory() as tmp:
            for kind, filters in [
                ("bomb", "--action pickup --to-s -1"),
                ("visits", "--box 0 2000 -2000 0 -500 -300"),
                ("purchases", "--payment-status matched --item Flashbang"),
            ]:
                self.assertEqual(
                    main(
                        [
                            "features",
                            "--example",
                            "--out",
                            tmp,
                            "--dataset",
                            kind,
                            *filters.split(),
                        ]
                    ),
                    0,
                )
                with (Path(tmp) / f"{kind}.csv").open(encoding="utf-8-sig") as file:
                    rows = list(csv.DictReader(file))
                self.assertTrue(rows)
                if kind == "bomb":
                    self.assertEqual({r["action"] for r in rows}, {"pickup"})
                if kind == "visits":
                    self.assertEqual({r["place"] for r in rows}, {"XYZ"})
                if kind == "purchases":
                    self.assertEqual({r["verified_cost"] for r in rows}, {"200"})
