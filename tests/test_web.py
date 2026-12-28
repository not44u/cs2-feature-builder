import unittest
from unittest.mock import Mock

from cs2kit.web import Request, calculate


class UiTests(unittest.TestCase):
    def test_web_assets(self):
        for path, mime in (
            ("/", "text/html"),
            ("/ui.js", "text/javascript"),
            ("/strings.js", "text/javascript"),
        ):
            with self.subTest(path=path):
                handler = Mock(path=path)
                Request.do_GET(handler)
                status, content, content_type = handler.send_body.call_args.args
                self.assertEqual((status, content_type), (200, mime))
                self.assertTrue(content.decode("utf-8").strip())
        handler = Mock(path="/web.py")
        Request.do_GET(handler)
        handler.send_body.assert_called_once_with(404, {})

    def test_language_independent_round_details(self):
        a = {"ct": "放掉", "t": "放掉", "result": "ct"}
        b = {**a, "result": "t"}
        rounds = [a, b] * 12
        state = calculate({"start": "pistol", "rounds": rounds})
        self.assertEqual(state["log"][0]["result"], "ct")
        self.assertIsNone(state["log"][0]["transition"])
        self.assertEqual(state["log"][11]["transition"], {"kind": "swap", "cash": 800})
        self.assertEqual(
            state["log"][23]["transition"], {"kind": "overtime", "cash": 10000}
        )
        preview = calculate(
            {"start": "mid", "rounds": [b] * 3, "compare": {**b, "side": "ct"}}
        )
        self.assertEqual(
            preview["comparison"][0]["transition"], {"kind": "end", "winner": "Ember"}
        )

    def test_compare_does_not_spend_or_advance(self):
        state = {"start": "mid", "rounds": []}
        preview = {"side": "ct", "ct": "强起", "t": "全起", "result": "time"}
        comparison = calculate({**state, "compare": preview})
        plans = comparison.pop("comparison")
        self.assertEqual(comparison, calculate(state))
        self.assertEqual(
            [row["mode"] for row in plans], ["放掉", "半起", "强起", "全起"]
        )
        self.assertEqual(plans[0]["spent"], 0)
        self.assertGreater(plans[2]["kept"], plans[0]["kept"])
        for plan in plans:
            move = {**preview, "ct": plan["mode"]}
            actual = calculate({**state, "rounds": [move]})
            ledger = [row for row in actual["ledger"] if row["side"] == "ct"]
            self.assertEqual(plan["spent"], sum(row["spent"] for row in ledger))
            self.assertEqual(plan["next_cash"], sum(row["next"] for row in ledger))
            self.assertEqual(plan["spent"] + plan["next_cash"], 27400)

    def test_compare_tracks_team_at_side_switch_and_end(self):
        move = {"ct": "放掉", "t": "放掉", "result": "t"}
        rounds = [{**move, "result": "ct"}] * 6 + [move] * 5
        comp = {"start": "pistol", "rounds": rounds, "compare": {**move, "side": "t"}}
        for plan in calculate(comp)["comparison"]:
            self.assertEqual((plan["next_cash"], plan["kept"]), (4000, 0))
        final = {**comp, "start": "mid", "rounds": [move] * 3}
        for plan in calculate(final)["comparison"]:
            self.assertIsNone(plan["next_cash"])
            self.assertIsNone(plan["kept"])
        final["rounds"].append(move)
        self.assertEqual(calculate(final)["comparison"], [])

    def test_compare_validates_input(self):
        for preview in (
            "bad",
            {"side": "bad"},
            {"side": "ct", "t": "bad", "result": "t"},
        ):
            with self.assertRaises((ValueError, KeyError)):
                calculate({"start": "mid", "compare": preview})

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
