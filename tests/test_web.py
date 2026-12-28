import unittest

from cs2kit.web import calculate


class UiTests(unittest.TestCase):
    def test_rounds_replayed_from_same_state(self):
        payload = {"start": "mid", "rounds": []}
        baseline = calculate(payload)
        for key in ("time", "bomb", "defuse", "ct", "t"):
            payload["rounds"].append({"ct": "放掉", "t": "放掉", "result": key})
            current = calculate(payload)
            self.assertEqual(len(current["ledger"]), 10)
        self.assertEqual([x["score"] for x in current["teams"]], [10, 11])
        payload["rounds"].clear()
        self.assertEqual(baseline, calculate(payload))

    def test_custom_cash_and_validation(self):
        calc = calculate({"start": "pistol", "cash": [900] * 10})
        self.assertEqual(calc["teams"][0]["players"][0]["cash"], 900)
        with self.assertRaises(ValueError):
            calculate({"start": "mid", "cash": [-1] * 10})
