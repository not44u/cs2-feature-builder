import unittest

from cs2kit.economy import BuyPlan, RoundEvent, example_match, simulate_round


class EconomyRulesTests(unittest.TestCase):
    def test_gift_or_recover_enemy_rifle_only_from_actual_drop(self):
        s = example_match()
        donor, mate = s.team("ct").players[:2]
        donor.cash = 6000
        before = mate.cash
        s.buy_for("ct", donor.name, "M4A1-S", give_to=mate.name)
        self.assertEqual((donor.cash, mate.cash), (3100, before))
        self.assertIn("m4a1-s", mate.inventory)
        with self.assertRaises(ValueError):
            s.buy_for("ct", donor.name, "AK-47", give_to=mate.name)
        enemy = s.team("t").players[0]
        for item in ("M4A4", "M4A1-S"):
            with self.assertRaises(ValueError):
                s.buy_for("t", enemy.name, item)
        s.buy_for("t", enemy.name, "AK-47")
        with self.assertRaises(ValueError):
            simulate_round(s, RoundEvent(winner="ct", pickups=[(mate.name, "AWP")]))
        self.assertEqual(s.ct_score, 7)
        simulate_round(
            s,
            RoundEvent(
                winner="ct", surviving=[mate.name], pickups=[(mate.name, "AK-47")]
            ),
        )
        self.assertIn("ak-47", mate.inventory)
        self.assertNotIn("m4a1-s", mate.inventory)
        self.assertEqual(mate.cash, before + 3250)

    def test_affordable_policies_and_limits(self):
        spend = []
        for mode in ("放掉", "半起", "强起", "全起"):
            s = example_match()
            team = s.team("ct")
            start = team.total_cash()
            s.buy_team("ct", BuyPlan(mode))
            spend.append(start - team.total_cash())
            self.assertEqual(sum(p.spent for p in team.players), spend[-1])
            self.assertTrue(all(p.cash >= 0 for p in team.players))
            if mode == "强起":
                self.assertTrue(all(p.gun() and p.armor for p in team.players))
        self.assertEqual(spend[0], 0)
        self.assertTrue(0 < spend[1] < spend[2])
        s = example_match()
        s.buy_team("t", BuyPlan("全起"))
        self.assertTrue(all(p.gun() == "ak-47" for p in s.team("t").players))
        p = s.team("ct").players[0]
        for item in ["helmet", "AWP", "molotov"]:
            with self.assertRaises(ValueError):
                s.buy_for("ct", p.name, item)
        self.assertEqual(p.cash, 2350)
        for item in ("flash", "flash", "he", "smoke"):
            s.buy_for("ct", p.name, item)
        with self.assertRaises(ValueError):
            s.buy_for("ct", p.name, "decoy grenade")
        with self.assertRaises(ValueError):
            s.buy_for("t", "B2", "kit")
        with self.assertRaises(ValueError):
            s.buy_for("ct", "A1", "kevlar", "A2")
        with self.assertRaises(ValueError):
            s.buy_for("ct", "A1", "deagle", "B1")

    def test_timeout_save_awp_death_and_ledger(self):
        s = example_match()
        s.buy_for("t", "B1", "awp")
        s.buy_for("ct", "A1", "mp9")
        r = simulate_round(
            s,
            RoundEvent(
                time_expired=True, kills=[("A1", "B2", "MP9")], surviving=["A1", "B1"]
            ),
        )
        self.assertEqual(r.round_winner, "ct")
        self.assertEqual(s.by_name("B1")[1].cash, 750)
        self.assertEqual(s.by_name("B1")[1].gun(), "awp")
        self.assertEqual(s.by_name("B2")[1].cash, 7450)
        self.assertEqual(s.by_name("A1")[1].cash, 4950)
        self.assertEqual(len(r.ledger), 10)
        self.assertEqual((r.ledger[0]["spent"], r.ledger[0]["kills"]), (1250, 600))
        self.assertEqual(s.team("ct").loss_streak, 1)
        simulate_round(s, RoundEvent(winner="ct"))
        self.assertFalse(s.by_name("B1")[1].inventory)
        self.assertEqual(s.by_name("B1")[1].cash, 2650)

    def test_objective_round_and_surviving_defender(self):
        s = example_match()
        s.buy_for("t", "B1", "awp")
        r = simulate_round(
            s,
            RoundEvent(
                defused=True,
                bomb_planted=True,
                planter="B1",
                defuser="A1",
                kills=[("B1", "A2", "awp")],
                surviving=["A1", "A5"],
            ),
        )
        self.assertEqual(s.by_name("B1")[1].cash, 3150)
        self.assertEqual(s.by_name("B2")[1].cash, 8050)
        self.assertEqual(s.by_name("A1")[1].cash, 6150)
        self.assertEqual(r.ledger[5]["plant"], 300)
        self.assertEqual(r.ledger[0]["defuse"], 300)
        self.assertEqual(r.ledger[5]["extra"], 600)
        self.assertEqual(r.ledger[5]["kills"], 100)
        s.buy_for("ct", "A1", "awp")
        s.by_name("B1")[1].cash = 15900
        r = simulate_round(
            s,
            RoundEvent(
                bomb_planted=True, exploded=True, planter="B1", surviving=["A1"]
            ),
        )
        self.assertEqual(s.by_name("A1")[1].gun(), "awp")
        self.assertEqual(s.by_name("A1")[1].cash, 3300)
        self.assertEqual(s.by_name("B1")[1].cash, 16000)
        self.assertEqual(r.ledger[5]["capped"], 3700)
        self.assertEqual(r.ledger[5]["extra"], 0)

    def test_half_overtime_repeat_finish_and_undo(self):
        s = example_match()
        a, b = s.teams.values()
        a.score, b.score = 5, 6
        s.save_checkpoint()
        r = simulate_round(s, RoundEvent(winner="ct"))
        self.assertEqual((a.score, b.score, a.side, s.half), (6, 6, "t", 2))
        self.assertEqual([p.cash for p in s.players()], [800] * 10)
        self.assertEqual(r.ledger[0]["next"], 800)
        for i in range(6):
            simulate_round(s, RoundEvent(winner="ct"))
            simulate_round(s, RoundEvent(winner="t"))
        self.assertEqual(
            (s.round_number, s.overtime_round, s.target, a.side), (25, 1, 16, "t")
        )
        self.assertEqual([p.cash for p in s.players()], [10000] * 10)
        for i in range(6):
            simulate_round(s, RoundEvent(winner="ct"))
            if i == 2:
                self.assertEqual(a.side, "ct")
                self.assertEqual(a.players[0].cash, 10000)
        self.assertEqual(
            (s.ct_score, s.t_score, s.target, s.overtime_round), (15, 15, 19, 1)
        )
        self.assertEqual(a.players[0].cash, 10000)
        for side in ("ct", "ct", "ct", "t"):
            simulate_round(s, RoundEvent(winner=side))
        self.assertTrue(s.done)
        self.assertEqual((a.score, b.score), (19, 15))
        with self.assertRaises(ValueError):
            simulate_round(s, RoundEvent(winner="ct"))
        for i in range(23):
            s.undo()
        self.assertEqual((s.round_number, s.ct_score, s.t_score), (12, 5, 6))
        fork = s.branch()
        simulate_round(fork, RoundEvent(winner="t"))
        self.assertEqual(s.branch().round_number, 12)
        self.assertEqual(s.round_number, 12)
