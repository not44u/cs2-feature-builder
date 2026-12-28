"""Ten-player economy for scripted CS2 rounds. Prices are editable assumptions."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field

MAX_CASH = 16_000
START_CASH = 800
WIN_REWARD = 3_250
BOMB_PLANT_REWARD = 300
DEFUSE_REWARD = 300

KILL_REWARDS = {
    "knife": 1_500,
    "zeus x27": 100,
    "awp": 100,
    "ak-47": 300,
    "m4a1-s": 300,
    "m4a4": 300,
    "famas": 300,
    "galil ar": 300,
    "aug": 300,
    "sg 553": 300,
    "glock-18": 300,
    "usp-s": 300,
    "p2000": 300,
    "p250": 300,
    "deagle": 300,
    "mac-10": 600,
    "mp9": 600,
    "mp7": 600,
    "mp5-sd": 600,
    "ump-45": 600,
    "p90": 300,
    "bizon": 600,
    "nova": 900,
    "xm1014": 600,
    "mag-7": 900,
    "sawed-off": 900,
    "he grenade": 300,
}

ITEMS = {
    # item: price, slot, allowed side. A side of None is unrestricted.
    "kevlar": (650, "armor", None),
    "helmet": (350, "helmet", None),
    "defuse kit": (400, "kit", "ct"),
    "glock-18": (200, "pistol", "t"),
    "usp-s": (200, "pistol", "ct"),
    "p2000": (200, "pistol", "ct"),
    "dual berettas": (300, "pistol", None),
    "p250": (300, "pistol", None),
    "cz75-auto": (500, "pistol", None),
    "five-seven": (500, "pistol", "ct"),
    "tec-9": (500, "pistol", "t"),
    "deagle": (700, "pistol", None),
    "mac-10": (1_050, "smg", "t"),
    "mp9": (1_250, "smg", "ct"),
    "mp7": (1_500, "smg", None),
    "mp5-sd": (1_500, "smg", None),
    "ump-45": (1_200, "smg", None),
    "p90": (2_350, "smg", None),
    "bizon": (1_400, "smg", None),
    "nova": (1_050, "shotgun", None),
    "xm1014": (2_000, "shotgun", None),
    "mag-7": (1_300, "shotgun", "ct"),
    "sawed-off": (1_100, "shotgun", "t"),
    "galil ar": (1_800, "rifle", "t"),
    "famas": (1_950, "rifle", "ct"),
    "ak-47": (2_700, "rifle", "t"),
    "m4a4": (2_900, "rifle", "ct"),
    "m4a1-s": (2_900, "rifle", "ct"),
    "aug": (3_300, "rifle", "ct"),
    "sg 553": (3_000, "rifle", "t"),
    "awp": (4_750, "sniper", None),
    "scar-20": (5_000, "sniper", "ct"),
    "g3sg1": (5_000, "sniper", "t"),
    "flashbang": (200, "grenade", None),
    "smoke grenade": (300, "grenade", None),
    "he grenade": (300, "grenade", None),
    "molotov": (400, "grenade", "t"),
    "incendiary grenade": (500, "grenade", "ct"),
    "decoy grenade": (50, "grenade", None),
}

ALIASES = {
    "m4a1-s": "m4a1-s",
    "m4a1s": "m4a1-s",
    "m4a4": "m4a4",
    "ak": "ak-47",
    "ak47": "ak-47",
    "desert eagle": "deagle",
    "kit": "defuse kit",
    "smoke": "smoke grenade",
    "flash": "flashbang",
    "he": "he grenade",
    "incendiary": "incendiary grenade",
}


def normalize_item(item: str) -> str:
    value = str(item).strip().lower()
    value = ALIASES.get(value, value)
    if value not in ITEMS:
        raise ValueError("未知或不可购买的物品: " + str(item))
    return value


ITEMS.update(
    {
        "ssg 08": (1700, "sniper", None),
        "r8 revolver": (600, "pistol", None),
        "negev": (1700, "rifle", None),
        "m249": (5200, "rifle", None),
        "zeus x27": (200, "zeus", None),
    }
)
KILL_REWARDS.update({"cz75-auto": 100, "molotov": 300, "incendiary grenade": 300})
MODES = ("放掉", "半起", "强起", "全起")
# Server profile, deliberately not bound to an installed game build.
RULES = {
    "ot": ("加时起始金", 10000),
    "win": ("歼灭 / 守时胜", WIN_REWARD),
    "objective": ("拆包 / 爆炸胜", 3500),
    "plant": ("下包个人", BOMB_PLANT_REWARD),
    "defuse": ("拆包个人", DEFUSE_REWARD),
    "plantLoss": ("下包败方每人", 600),
    "ctKill": ("CT 每杀全队每人", 0),
    "first": ("半场初始败补档 0–4", 1),
}
DEFAULTS = {key: info[1] for key, info in RULES.items()}
PRIMARY = {"smg", "shotgun", "rifle", "sniper"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, label, lo=0, hi=MAX_CASH):
    require(
        type(value) is int and lo <= value <= hi, f"{label}须为 {lo} 到 {hi} 的整数"
    )
    return value


def slot(item):
    category = ITEMS[item][1]
    return "primary" if category in PRIMARY else category


def cost(item, rules):
    return rules.get("cost:" + item, ITEMS[item][0])


def reward(item, rules):
    return rules.get("kill:" + item, KILL_REWARDS.get(item, 300))


def loss(team):
    return 1400 + 500 * team.loss_streak


def cash_reset(player, amount):
    player.cash = amount
    player.inventory = []
    player.armor = player.helmet = player.kit = False
    player.alive = True
    player.spent = 0
    player.purchases = []


@dataclass
class Player:
    name: str
    side: str
    cash: int
    inventory: list = field(default_factory=list)
    armor: bool = False
    helmet: bool = False
    kit: bool = False
    alive: bool = True
    spent: int = 0
    purchases: list = field(default_factory=list)

    def gun(self, kind="primary"):
        return next((i for i in self.inventory if slot(i) == kind), None)

    @property
    def pistol(self):
        return self.gun("pistol") or ("usp-s" if self.side == "ct" else "glock-18")

    def items(self):
        return self.inventory + [
            i
            for i, active in (
                ("kevlar", self.armor),
                ("helmet", self.helmet),
                ("defuse kit", self.kit),
            )
            if active
        ]

    def value(self, rules):
        return sum(cost(i, rules) for i in self.items())

    def equip(self, key, *, replace=False):
        kind = slot(key)
        if kind in ("primary", "pistol", "zeus"):
            old = self.gun(kind)
            if old:
                require(replace and key != old, "该装备槽已占用，请先调整初始库存")
                self.inventory.remove(old)
            self.inventory.append(key)
        elif kind == "grenade":
            count = sum(slot(i) == "grenade" for i in self.inventory)
            require(count < 4, "每人最多携带 4 枚投掷物")
            require(
                self.inventory.count(key) < (2 if key == "flashbang" else 1),
                "同类道具已满",
            )
            require(
                not (key in FIRES and FIRES.intersection(self.inventory)),
                "只能带一枚火",
            )
            self.inventory.append(key)
        else:
            require(key not in self.items(), "装备已持有")
            if kind == "kit":
                require(self.side == "ct", "T 不能携带拆弹器")
                self.kit = True
            elif kind == "helmet":
                require(self.armor, "需要先有防弹衣")
                self.helmet = True
            else:
                self.armor = True


FIRES = {"molotov", "incendiary grenade"}


@dataclass
class Team:
    name: str
    side: str
    score: int
    players: list
    loss_streak: int = 0

    def total_cash(self):
        return sum(p.cash for p in self.players)

    def active(self):
        return [p for p in self.players if p.alive]


@dataclass
class BuyPlan:
    mode: str


@dataclass
class BuyReceipt:
    purchases: list = field(default_factory=list)
    skipped: list = field(default_factory=list)


@dataclass
class RoundEvent:
    winner: str = ""
    time_expired: bool = False
    bomb_planted: bool = False
    defused: bool = False
    exploded: bool = False
    planter: str = ""
    defuser: str = ""
    surviving: list | None = None
    kills: list = field(default_factory=list)
    pickups: list = field(default_factory=list)
    used: list = field(default_factory=list)


@dataclass
class RoundReceipt:
    round_winner: str
    round_number: int
    ledger: list
    note: str
    reason: str
    winning_team: str


@dataclass
class MatchState:
    teams: dict
    rules: dict = field(default_factory=lambda: DEFAULTS.copy())
    last: RoundReceipt | None = None
    _history: list = field(default_factory=list, repr=False)
    _checkpoints: dict = field(default_factory=dict, repr=False)

    def clone(self):
        # The history is owned by the session only. Snapshots are always flat.
        return MatchState(
            deepcopy(self.teams), self.rules.copy(), last=deepcopy(self.last)
        )

    def save_checkpoint(self, name="start"):
        self._checkpoints[name] = self.clone()

    def branch(self, name="start"):
        require(name in self._checkpoints, "请先保存比较起点")
        return self._checkpoints[name].clone()

    def undo(self):
        require(self._history, "没有可撤销的回合")
        history, saves = self._history, self._checkpoints
        self.__dict__.update(history.pop().__dict__)
        self._history, self._checkpoints = history, saves

    def team(self, side):
        require(side in ("ct", "t"), "未知阵营")
        return next(t for t in self.teams.values() if t.side == side)

    def by_name(self, name):
        for team in self.teams.values():
            for p in team.players:
                if p.name == name:
                    return team, p
        raise ValueError("选手不存在")

    @property
    def ct_score(self):
        return self.team("ct").score

    @property
    def t_score(self):
        return self.team("t").score

    @property
    def round_number(self):
        return self.ct_score + self.t_score + 1

    @property
    def overtime(self):
        return min(self.ct_score, self.t_score) >= 12

    @property
    def overtime_round(self):
        return (self.round_number - 25) % 6 + 1 if self.overtime else 0

    @property
    def half(self):
        return 3 if self.overtime else (2 if self.round_number > 12 else 1)

    @property
    def target(self):
        return target(self.ct_score, self.t_score)

    @property
    def done(self):
        return max(self.ct_score, self.t_score) >= self.target

    def players(self):
        return [p for team in self.teams.values() for p in team.players]

    def buy_for(self, side, player_name, item, give_to=None):
        require(not self.done, "本图已结束")
        key = normalize_item(item)
        team = self.team(side)
        buyer_team, buyer = self.by_name(player_name)
        receiver_team, receiver = self.by_name(give_to or player_name)
        require(buyer_team is team and team is receiver_team, "必须是同队选手")
        require(buyer.alive and receiver.alive, "已出局选手无法购买或收枪")
        require(ITEMS[key][2] in (None, side), "商店不出售对方阵营装备")
        require(
            receiver is buyer or slot(key) in ("primary", "pistol"), "只能给同队发枪"
        )
        amount = cost(key, self.rules)
        require(buyer.cash >= amount, f"现金不足，需要 ${amount}")
        receiver.equip(key)
        buyer.cash -= amount
        buyer.spent += amount
        note = f"{key} −${amount}" + (
            f" → {receiver.name}" if receiver is not buyer else ""
        )
        buyer.purchases.append(note)
        if buyer is not receiver:
            receiver.purchases.append(f"{buyer.name} 发来 {key}")
        return note

    def buy_team(self, side, plan):
        return purchase(self, side, plan.mode)


def target(a, b):
    return 13 if min(a, b) < 12 else 16 + 3 * ((min(a, b) - 12) // 3)


def example_match():
    teams = {}
    for key, name, side, score, cash in (
        ("a", "Azure", "ct", 7, [2350, 2050, 2600, 1950, 2200]),
        ("b", "Ember", "t", 9, [5500, 6050, 7600, 5300, 6450]),
    ):
        teams[key] = Team(
            name,
            side,
            score,
            [
                Player(key.upper() + str(i + 1), side, amount)
                for i, amount in enumerate(cash)
            ],
            2 if key == "a" else 0,
        )
    return MatchState(teams)


def purchase(state, side, mode):
    """Purchase from the same shop as manual buys. Never sell carried inventory."""
    mode = {"eco": "放掉", "half": "半起", "force": "强起", "full": "全起"}.get(
        mode, mode
    )
    require(mode in MODES and not state.done, "请选择有效购买方案")
    team = state.team(side)
    ct = side == "ct"
    rifle, cheap, smg, pistol, fire = (
        ("m4a1-s", "famas", "mp9", "five-seven", "incendiary grenade")
        if ct
        else ("ak-47", "galil ar", "mac-10", "tec-9", "molotov")
    )
    report = BuyReceipt()
    if mode == "放掉":
        return report
    for p in team.active():
        floor = max(p.cash - min(1500, p.cash // 2), 0) if mode == "半起" else 0

        def take(item, p=p, floor=floor):
            if cost(item, state.rules) > p.cash - floor:
                return False
            if item in p.items() and item != "flashbang":
                return False
            if item in FIRES and FIRES.intersection(p.inventory):
                return False
            if (
                slot(item) == "grenade"
                and sum(slot(x) == "grenade" for x in p.inventory) >= 4
            ):
                return False
            if item == "flashbang" and p.inventory.count(item) >= 2:
                return False
            report.purchases.append(state.buy_for(side, p.name, item))
            return True

        if not p.armor:
            take("kevlar")
        if mode != "半起" and not p.gun():
            for item in (
                (rifle, cheap, smg, "nova")
                if mode == "强起"
                else (rifle, cheap, "ssg 08", smg, "nova")
            ):
                if take(item):
                    break
        if not p.gun() and not p.gun("pistol"):
            for item in ("deagle", pistol, "p250"):
                if take(item):
                    break
        if not p.gun() and mode != "半起":
            report.skipped.append(p.name + " 预算不足，使用手枪")
        if mode != "半起" and p.armor:
            take("helmet")
        take("smoke grenade")
        if ct and mode != "半起" and sum(q.kit for q in team.active()) < 2:
            take("defuse kit")
        take("flashbang")
        if mode != "半起":
            take(fire)
            take("he grenade")
    return report


def _settle(state, event):
    """The settlement candidate is private until all event constraints pass."""
    require(not state.done, "本图已经结束")
    require(
        sum((event.defused, event.time_expired, event.exploded)) <= 1,
        "回合结束原因冲突",
    )
    require(not event.bomb_planted or not event.time_expired, "已下包不能判守时")
    require(
        event.bomb_planted or not (event.defused or event.exploded or event.planter),
        "未下包",
    )
    require(not event.defuser or event.defused, "未选择拆包")
    require(
        not event.bomb_planted
        or event.exploded
        or event.defused
        or event.winner == "t",
        "已下包时 CT 必须完成拆包",
    )
    winner = (
        "ct"
        if event.time_expired or event.defused
        else "t"
        if event.exploded
        else event.winner
    )
    require(winner in ("ct", "t"), "请选择回合胜方")
    require(not event.winner or event.winner == winner, "回合胜方与事件冲突")
    team = state.team(winner)
    loser = state.team("t" if winner == "ct" else "ct")
    objective = event.defused or event.exploded
    reason = (
        "拆包"
        if event.defused
        else "爆炸"
        if event.exploded
        else "超时"
        if event.time_expired
        else "歼灭"
    )
    players = {p.name: p for p in state.players()}
    active = {p.name for p in players.values() if p.alive}
    survivors = {p.name for p in team.active()}
    if event.time_expired:
        survivors |= {p.name for p in loser.active()}
    rows = {
        p.name: {
            "player": p.name,
            "side": p.side,
            "start": p.cash + p.spent,
            "spent": p.spent,
            "gear": p.value(state.rules),
            "actions": p.purchases.copy(),
            "kills": 0,
            "plant": 0,
            "defuse": 0,
            "extra": 0,
            "team": 0,
            "capped": 0,
        }
        for p in players.values()
    }
    if event.bomb_planted:
        planter = event.planter or state.team("t").active()[0].name
        require(
            planter in active and players[planter].side == "t",
            "下包者须为本回合在场的 T",
        )
        rows[planter]["plant"] = state.rules["plant"]
    for killer, victim, raw in event.kills:
        require(
            killer in active and victim in active, "已出局或不存在的选手无法参与击杀"
        )
        actor = players[killer]
        require(actor.side != players[victim].side, "击杀对象必须来自对方")
        weapon = "knife" if raw == "knife" else normalize_item(raw)
        require(
            weapon in {"knife", actor.pistol, actor.gun()}
            or (
                weapon in actor.inventory
                and weapon in ("zeus x27", "he grenade", *FIRES)
            ),
            f"{killer} 没有该武器",
        )
        if actor.side == "ct":
            for mate in state.team("ct").players:
                rows[mate.name]["extra"] += state.rules["ctKill"]
        active.remove(victim)
        survivors.discard(victim)
        rows[killer]["kills"] += reward(weapon, state.rules)
        rows[killer]["actions"].append(f"{weapon} 击杀 {victim}")
    if event.surviving is not None:
        survivors = set(event.surviving)
        require(
            len(survivors) == len(event.surviving) and survivors <= active,
            "存活名单重复、未知或包含已死亡选手",
        )
    require(
        event.exploded or any(p.name in survivors for p in team.players),
        "胜方至少需要一名存活选手",
    )
    if event.defused:
        defuser = event.defuser or next(
            p.name for p in team.players if p.name in survivors
        )
        require(
            defuser in survivors and players[defuser].side == "ct",
            "拆包者必须为存活 CT",
        )
        rows[defuser]["defuse"] = state.rules["defuse"]
    has_loser = any(p.name in survivors for p in loser.players)
    require(
        objective or has_loser == event.time_expired,
        "歼灭不能有败方保枪，超时需有存活 T",
    )
    for name, raw in event.used:
        key = normalize_item(raw)
        require(
            name in players
            and key in players[name].inventory
            and slot(key) == "grenade",
            "没有该投掷物",
        )
        players[name].inventory.remove(key)
        rows[name]["actions"].append("投出 " + key)
    drops = [
        i
        for p in players.values()
        if p.name not in survivors
        for i in p.inventory
        if slot(i) in ("primary", "pistol")
    ]
    for name, raw in event.pickups:
        key = normalize_item(raw)
        require(
            name in survivors and key in drops, "捡枪必须来自实际掉落，且接收者存活"
        )
        drops.remove(key)
        players[name].equip(key, replace=True)
        rows[name]["actions"].append("捡起 " + key)
    for p in players.values():
        row = rows[p.name]
        row["alive"] = p.name in survivors
        row["team"] = (
            state.rules["objective" if objective else "win"]
            if p.side == winner
            else loss(loser)
        )
        if event.defused and p.side == "t":
            row["extra"] += state.rules["plantLoss"]
        if event.time_expired and row["alive"] and p.side == "t":
            row["team"] = 0
            row["actions"].append("超时存活，取消败补")
        total = p.cash + sum(
            row[key] for key in ("team", "kills", "plant", "defuse", "extra")
        )
        p.cash = min(total, MAX_CASH)
        row["capped"] = total - p.cash
        row["end"] = p.cash
        if not row["alive"]:
            cash_reset(p, p.cash)
        p.spent, p.purchases = 0, []
        row["kept"] = p.items()
    receipt = RoundReceipt(
        winner, state.round_number, list(rows.values()), "", reason, team.name
    )
    team.score += 1
    team.loss_streak = max(team.loss_streak - 1, 0)
    loser.loss_streak = min(loser.loss_streak + 1, 4)
    if state.done:
        receipt.note = team.name + " 赢下本图"
    elif state.round_number == 13 or state.overtime_round in (1, 4):
        swap = state.round_number == 13 or state.overtime_round == 4
        amount = state.rules["ot"] if state.overtime else START_CASH
        receipt.note = ("换边" if swap else "新加时") + f" · 清空装备，每人 ${amount}"
        for squad in state.teams.values():
            if swap:
                squad.side = "t" if squad.side == "ct" else "ct"
            squad.loss_streak = state.rules["first"]
            for p in squad.players:
                p.side = squad.side
                cash_reset(p, amount)
    state.last = receipt
    for p in players.values():
        rows[p.name]["next"] = p.cash
    return receipt


def simulate_round(state, event, *, record=True):
    trial = state.clone()
    receipt = _settle(trial, event)
    if record:
        state._history.append(state.clone())
    # Preserve player handles for consumers of the public engine.
    for k, changed in trial.teams.items():
        original = state.teams[k]
        for p, updated in zip(original.players, changed.players):
            p.__dict__.update(updated.__dict__)
        changed.players = original.players
        original.__dict__.update(changed.__dict__)
    state.last = receipt
    return receipt
