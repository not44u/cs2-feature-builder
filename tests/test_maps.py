"""Cross-map coverage without any recorded demos."""

import unittest
from pathlib import Path

from cs2_feature_builder import events, exports, features, maps

FOCUS = {
    "de_nuke": "Ramp",
    "de_inferno": "Banana",
    "de_mirage": "Middle",
    "de_dust2": "LongA",
    "de_ancient": "Middle",
    "de_anubis": "Canal",
    "de_train": "Ivy",
    "de_overpass": "Connector",
    "de_vertigo": "BombsiteA",
}


class PresetTests(unittest.TestCase):
    def test_files_and_schema(self):
        self.assertEqual(set(maps.COACH), set(FOCUS))
        self.assertEqual(set(maps.BASIC), set(FOCUS) | {"*"})
        for name, tag in FOCUS.items():
            tags = maps.PLACES[name]
            self.assertEqual(tag, tags[0])
            self.assertEqual(len(tags), len(set(tags)))
            for coach in [False, True]:
                with self.subTest(name=name, coach=coach):
                    doc = features.example_template(name, coach=coach)
                    path = Path("examples") / (
                        ("coach-" if coach else "") + name[3:] + ".json"
                    )
                    self.assertEqual(exports.load_template(path), doc)
                    self.assertEqual(doc["fields"][0]["place"], tag)
                    self.assertEqual(len(doc["fields"]), 10 if coach else 8)
                    for f in doc["fields"]:
                        for obj in (f, f.get("on", {}), f.get("then", {})):
                            if obj.get("place"):
                                self.assertIn(obj["place"], tags)
        self.assertEqual(
            features.example_template("de_inferno", coach=True),
            exports.load_template(Path("examples/coach.json")),
        )

    def test_counts_difference_and_early_rounds(self):
        for name in FOCUS:
            with self.subTest(name=name):
                doc = features.example_template(name)
                result = features.compute(doc, features.synthetic(doc))
                first, second, short = result["features"][:3]
                ct, t = [f["id"] for f in doc["fields"][:2]]
                self.assertEqual(
                    (first[ct], first[t], second[ct], short[ct]), (2, 0, 0, None)
                )
                if name != "de_nuke":
                    diff = doc["fields"][5]["id"]
                    self.assertEqual(first[diff], 2)
                    self.assertEqual(second[diff], 0)
                    self.assertIsNone(short[diff])
                else:
                    self.assertEqual(first["gear_diff"], -1600)

    def test_coach_results_and_details(self):
        for name, place in FOCUS.items():
            with self.subTest(name=name):
                doc = features.example_template(name, coach=True)
                result = features.compute(doc, features.synthetic(doc))
                first = result["features"][0]
                ids = [f["id"] for f in doc["fields"]]
                self.assertEqual(
                    [first[ids[i]] for i in [1, 5, 6, 8]], [1, 7.5, 44.5, 1]
                )
                self.assertIsNone(result["features"][2][ids[1]])
                grenade = events.template("grenades")
                grenade.update(
                    map=name,
                    filters={"place": place, "weapon": "fire", "to_s": 30, "round": 1},
                )
                self.assertEqual(
                    len(events.project(grenade, exports.sample(grenade))), first[ids[1]]
                )
                for key in ("movement", "damage", "kills", "grenades"):
                    detail = events.template(key)
                    detail["map"] = name
                    rows = exports.sample(detail)["datasets"][key]
                    self.assertFalse(
                        {r["place"] for r in rows} - set(maps.PLACES[name])
                    )
                    self.assertIn(place, {r["place"] for r in rows})

    def test_unknown_and_wildcard_cannot_select_arbitrary_file(self):
        for name in ["*", "de_custom", "de_../test"]:
            self.assertFalse(
                any("place" in f for f in features.example_template(name)["fields"])
            )
            with self.assertRaises(ValueError):
                features.example_template(name, coach=True)
