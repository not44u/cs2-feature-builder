import gzip
import json
import tempfile
import unittest
from pathlib import Path

from cs2kit.demos import example, export, normalize, rows, summarize


class DemoTests(unittest.TestCase):
    def test_read_export_and_reject_incomplete_file(self):
        with tempfile.TemporaryDirectory() as root:
            demo = Path(root) / "synthetic.dem"
            demo.write_bytes(b"sample")

            def load(_):
                return {"round_end": [{"tick": 11}, {"tick": 42}]}

            dest, _, _ = export(demo, root, load)
            self.assertEqual(summarize(rows(dest))["events"]["round_end"], 2)
            with gzip.open(dest, "rt") as stream:
                complete = stream.readlines()
            with gzip.open(dest, "wt") as stream:
                stream.writelines(complete[:-1])
            with self.assertRaises(ValueError):
                summarize(rows(dest))
            self.assertFalse(export(demo, root, load)[2])

    def test_summary_separates_sold_and_missing(self):
        events = example() + [
            {"event": "item_purchase", "cost": 2700, "was_sold": True, "tick": 230},
            {"event": "item_purchase", "cost": 300, "was_sold": False, "tick": 240},
            {"event": "item_purchase", "cost": 400, "tick": 250},
        ]
        result = summarize(iter(events))
        self.assertEqual(result["events"]["item_purchase"], 4)
        self.assertEqual(result["events"]["player_death"], 1)
        self.assertEqual(result["headshots"], 1)
        self.assertEqual(
            result["purchases"],
            {"kept_count": 2, "kept_cost": 600, "sold_count": 1, "unknown_count": 1},
        )

    def test_summary_rejects_bad_event(self):
        with self.assertRaises(ValueError):
            summarize([{"event": "missing"}])

    def test_pseudonyms_and_order(self):
        rows = example()
        self.assertEqual([r["tick"] for r in rows], [60, 100, 157, 220])
        self.assertEqual(rows[0]["user"], rows[2]["attacker"])
        self.assertNotEqual(rows[0]["user"], rows[2]["user"])
        self.assertNotIn("Alpha", json.dumps(rows))

    def test_dedup_and_rebuild(self):
        def frames(path):
            return {
                "player_death": [
                    {
                        "tick": 99,
                        "user_name": "Private",
                        "user_steamid": 123456789,
                        "extra": "discard me",
                    }
                ]
            }

        with tempfile.TemporaryDirectory() as root:
            a = Path(root) / "one.dem"
            b = Path(root) / "two.dem"
            for f in (a, b):
                f.write_bytes(b"synthetic test input")
            dest, count, skipped = export(a, root, frames)
            self.assertEqual((count, skipped), (1, False))
            self.assertEqual(
                export(b, root, lambda _: self.fail("duplicate parse")), (dest, 1, True)
            )
            with gzip.open(dest, "rt") as stream:
                data = [json.loads(row) for row in stream]
            self.assertEqual(
                data[1], {"event": "player_death", "tick": 99, "user": "P01"}
            )
            dest.write_bytes(b"bad")
            self.assertFalse(export(a, root, frames)[2])
            self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            normalize({})

    def test_native_buy_event(self):
        frames = {
            "item_purchase": [
                {
                    "tick": 1,
                    "name": "X",
                    "steamid": "1234",
                    "item_name": "Kevlar & Helmet",
                    "cost": 1000,
                    "was_sold": False,
                    "custom_name": "Not for export",
                }
            ],
            "player_death": [{"tick": 55, "attacker_steamid": 1234, "user_name": "Y"}],
        }
        a, b = normalize(frames)
        self.assertEqual(a["user"], b["attacker"])
        self.assertEqual(
            (a["weapon"], a["cost"], a["was_sold"]), ("Kevlar & Helmet", 1000, False)
        )
        self.assertNotIn("custom_name", a)
