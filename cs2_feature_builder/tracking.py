"""Sampled movement, visits and observed buy / bomb data for the local preview."""

import math
from collections import defaultdict

from .frames import RATE, silent
from .recipe import check, number

STEP = RATE // 4
PAYMENT = ("matched", "no_debit", "shared_tick", "other", "unknown")
PURCHASE_FIELDS = [
    "item",
    "cost",
    "was_sold",
    "cash_drop",
    "payment_status",
    "verified_cost",
]
ACTION = {
    "bomb_pickup": "pickup",
    "bomb_dropped": "drop",
    "bomb_beginplant": "plant_start",
    "bomb_abortplant": "plant_abort",
    "bomb_planted": "plant",
    "bomb_begindefuse": "defuse_start",
    "bomb_abortdefuse": "defuse_abort",
    "bomb_defused": "defuse",
    "bomb_exploded": "explode",
}
POS = [
    "demo",
    "map",
    "round",
    "event_id",
    "time_s",
    "tick",
    "player_id",
    "side",
    "place",
    "x",
    "y",
    "z",
]
FIELDS = {
    "movement": POS
    + ["weapon", "step_s", "delta_xy", "speed_xy", "carries_bomb", "health"],
    "visits": POS
    + ["visit_no", "exit_s", "duration_s", "exit_reason", "exit_x", "exit_y", "exit_z"],
    "bomb": POS + ["action", "site_id", "site", "has_kit"],
    "loadouts": POS
    + [
        "alive",
        "balance",
        "equip_value",
        "team_equip",
        "equip_diff",
        "armor",
        "helmet",
        "has_kit",
        "weapon",
        "inventory",
        "smokes",
        "flashes",
        "he",
        "fire",
        "decoys",
        "carries_bomb",
    ],
    "purchases": POS + PURCHASE_FIELDS,
}
DEFAULTS = {
    "movement": [
        "round",
        "time_s",
        "player_id",
        "side",
        "place",
        "x",
        "y",
        "z",
        "speed_xy",
        "carries_bomb",
    ],
    "visits": [
        "round",
        "player_id",
        "side",
        "place",
        "time_s",
        "exit_s",
        "duration_s",
        "exit_reason",
        "visit_no",
    ],
    "bomb": [
        "round",
        "time_s",
        "player_id",
        "side",
        "action",
        "place",
        "site",
        "x",
        "y",
        "z",
    ],
    "loadouts": [
        "round",
        "time_s",
        "player_id",
        "side",
        "balance",
        "equip_value",
        "team_equip",
        "equip_diff",
        "armor",
        "inventory",
    ],
    "purchases": ["round", "time_s", "player_id", "side"] + PURCHASE_FIELDS,
}
TYPES = {
    **dict.fromkeys(
        ["action", "site", "item", "exit_reason", "inventory", "payment_status"], "text"
    ),
    **dict.fromkeys(
        [
            "visit_no",
            "site_id",
            "balance",
            "equip_value",
            "team_equip",
            "equip_diff",
            "health",
            "armor",
            "smokes",
            "flashes",
            "he",
            "fire",
            "decoys",
            "cost",
            "cash_drop",
            "verified_cost",
        ],
        "int",
    ),
    **dict.fromkeys(["carries_bomb", "alive", "helmet", "has_kit", "was_sold"], "bool"),
}
EXTRA = {
    "movement": {"step_s"},
    "visits": {"box"},
    "loadouts": {"at_s"},
    "bomb": {"action"},
    "purchases": {"item", "payment_status"},
}


def validate(kind, f):
    if kind == "movement":
        step = f.get("step_s", 1)
        check(
            type(step) in (int, float) and step in (0.25, 0.5, 1, 2, 5),
            "Step / 采样间隔 0.25, 0.5, 1, 2, 5 s",
        )
    if kind == "visits" and "box" in f:
        box = f["box"]
        check(
            not f.get("place")
            and isinstance(box, list)
            and len(box) == 6
            and all(number(n, -65536, 65536) for n in box)
            and all(low < high for low, high in zip(box[::2], box[1::2])),
            "Check XYZ bounds or clear the place filter / 请检查三维框范围，标签与框选二选一",
        )
    if kind == "loadouts":
        check(number(f.get("at_s", 0)), "Loadout time / 装备快照 0–300 s")
    if kind == "purchases":
        check(
            f.get("payment_status", "") in ("", *PAYMENT),
            "Invalid payment status / 扣款状态无效",
        )
    if kind == "bomb":
        check(
            f.get("action", "") in ("", *ACTION.values()),
            "Invalid bomb action / 雷包事件类型无效",
        )


def key(doc):
    kind = doc["dataset"]
    if kind == "visits":
        return "movement"
    if kind in ("purchases", "bomb"):
        return kind + "-v2"
    if kind == "loadouts":
        return f"loadouts-{round(doc['filters'].get('at_s', 0) * RATE)}"
    return kind


def coordinates(row):
    return [row.get(k) for k in "xyz"]


def movement(samples, interval):
    """Report horizontal displacement between consecutive live samples only."""
    previous = {}
    last_tick = {}
    for p in samples:
        k = (p["round"], p["player_id"])
        if k in last_tick and p["tick"] - last_tick[k] != STEP:
            previous.pop(k, None)
        last_tick[k] = p["tick"]
        if (p["tick"] - p["origin"]) % interval:
            continue
        before = previous.get(k)
        previous[k] = p
        dist = None
        if before and p["tick"] - before["tick"] == interval:
            a, b = coordinates(before)[:2], coordinates(p)[:2]
            if None not in a + b:
                dist = math.dist(a, b)
        yield dict(
            p,
            step_s=interval / RATE,
            delta_xy=dist,
            speed_xy=None if dist is None else dist * RATE / interval,
        )


def region_of(p, box):
    if not box:
        return p.get("place") or None
    xyz = coordinates(p)
    if None in xyz:
        return None
    return (
        "XYZ"
        if all(low <= v <= high for low, v, high in zip(box[::2], xyz, box[1::2]))
        else ""
    )


def visits(data, samples, box):
    """A lost sample cannot establish an exit. Only known transitions get a duration."""
    ends = {r["round"]: r["end"] for r in data["rounds"]}
    groups = defaultdict(list)
    for p in samples:
        groups[p["round"], p["player_id"]].append(p)
    output = []
    for (n, _), path in groups.items():
        current = None
        counts = defaultdict(int)
        for i, p in enumerate(path):
            region = region_of(p, box)
            if region and current is None:
                counts[region] += 1
                current = dict(
                    p,
                    place=region,
                    visit_no=counts[region],
                    event_id="V" + p["event_id"][1:],
                )
            if current is None:
                continue
            nxt = path[i + 1] if i + 1 < len(path) else None
            reason, stop = "signal_lost", None
            if nxt and nxt["tick"] - p["tick"] == STEP:
                xyz = coordinates(nxt)
                following = region_of(nxt, box)
                if following == region:
                    continue
                if following is not None:
                    reason, stop = ("left_box" if box else "label_change"), nxt["tick"]
                    current.update(dict(zip(("exit_x", "exit_y", "exit_z"), xyz)))
            elif p["tick"] + STEP >= ends[n]:
                reason, stop = "round_end", ends[n]
            current["exit_reason"] = reason
            if stop is not None:
                current.update(
                    exit_s=(stop - p["origin"]) / RATE,
                    duration_s=(stop - current["tick"]) / RATE,
                )
            output.append(current)
            current = None
    return sorted(output, key=lambda r: (r["tick"], r["player_id"]))


def rows(doc, data):
    kind = doc["dataset"]
    stored = data["datasets"][key(doc)]
    if kind == "movement":
        return movement(stored, round(doc["filters"].get("step_s", 1) * RATE))
    if kind == "visits":
        return visits(data, stored, doc["filters"].get("box"))
    return stored


def totals(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["round"], row["side"]].append(row)
    values = {}
    for k, squad in groups.items():
        gear = [r.get("equip_value") for r in squad]
        if (
            len(squad) == 5
            and len({r["player_id"] for r in squad}) == 5
            and None not in gear
        ):
            values[k] = sum(gear)
    for row in rows:
        n, side = row["round"], row["side"]
        own = values.get((n, side))
        other = values.get((n, "CT" if side == "T" else "T"))
        row.update(
            team_equip=own,
            equip_diff=own - other if own is not None and other is not None else None,
        )
    return rows


def read_samples(parser, data, offset=None):
    from .events import alias, base, text, val

    select = {}
    for r in data["rounds"]:
        if not r["end"]:
            continue
        start = r["start"]
        ticks = range(start, r["end"], STEP) if offset is None else [start + offset]
        select.update({tick: r for tick in ticks if tick < r["end"]})
    if not select:
        return []
    props = [
        "X",
        "Y",
        "Z",
        "team_num",
        "is_alive",
        "total_rounds_played",
        "last_place_name",
        "active_weapon_name",
        "health",
        "inventory",
    ]
    if offset is not None:
        props += [
            "current_equip_value",
            "balance",
            "armor_value",
            "has_helmet",
            "has_defuser",
        ]
    df = parser.parse_ticks(props, ticks=sorted(select))
    out = []
    for raw in df.to_dict("records"):
        tick = int(raw["tick"])
        r = select.get(tick)
        if not r or raw.get("total_rounds_played") != r["round"] - 1:
            continue
        pid = alias(data["demo"], raw.get("steamid"))
        side = {2: "T", 3: "CT"}.get(raw.get("team_num"))
        alive = val(raw, "is_alive")
        if not pid or not side or (offset is None and not alive):
            continue
        items = val(raw, "inventory")
        inventory = None if items is None else [text(str(item)) for item in items]
        if inventory is not None and None in inventory:
            inventory = None
        prefix = "M" if offset is None else "L"
        row = base(r, tick, f"{prefix}{tick}-{pid}")
        row.update(
            player_id=pid,
            side=side,
            place=text(raw.get("last_place_name")),
            origin=r["start"],
            x=val(raw, "X"),
            y=val(raw, "Y"),
            z=val(raw, "Z"),
            weapon=text(raw.get("active_weapon_name")),
            health=val(raw, "health"),
            carries_bomb=None if inventory is None else "C4 Explosive" in inventory,
        )
        if offset is not None:
            row.update(
                alive=alive,
                balance=val(raw, "balance"),
                equip_value=val(raw, "current_equip_value"),
                armor=val(raw, "armor_value"),
                helmet=val(raw, "has_helmet"),
                has_kit=val(raw, "has_defuser"),
            )
            if inventory is not None:
                row.update(
                    inventory=" | ".join(inventory),
                    smokes=inventory.count("Smoke Grenade"),
                    flashes=inventory.count("Flashbang"),
                    he=inventory.count("High Explosive Grenade"),
                    fire=inventory.count("Molotov")
                    + inventory.count("Incendiary Grenade"),
                    decoys=inventory.count("Decoy Grenade"),
                )
        out.append(row)
    out.sort(key=lambda r: (r["tick"], r["player_id"]))
    return totals(out) if offset is not None else out


def timeline_events(data, kind, frames):
    from .events import alias, base, player, text, val

    starts = [
        s for s in frames.get("round_start", []) if s.get("is_warmup_period") is False
    ]
    bounds = []
    for r in data["rounds"]:
        if not r["end"]:
            continue
        lower = max(
            (
                a["tick"]
                for a in starts
                if a.get("total_rounds_played") == r["round"] - 1
                and a["tick"] <= r["start"]
            ),
            default=r["start"],
        )
        bounds.append((lower, r))
    out = []
    purchases = kind == "purchases"
    feed = [
        (name, row)
        for name, group in frames.items()
        if name != "round_start"
        for row in group
    ]
    for name, raw in sorted(feed, key=lambda p: p[1]["tick"]):
        if raw.get("is_warmup_period"):
            continue
        tick = int(raw["tick"])
        match = next((r for start, r in bounds if start <= tick <= r["end"]), None)
        if not match:
            continue
        prefix = "P" if purchases else "B"
        row = base(match, tick, f"{prefix}{len(out) + 1:05}")
        row.update(player(raw, "user_", data["demo"]))
        if purchases:
            row.update(
                player_id=alias(data["demo"], raw.get("steamid")),
                item=text(raw.get("item_name")),
                cost=val(raw, "cost"),
                was_sold=val(raw, "was_sold"),
            )
        else:
            row.update(
                action=ACTION[name],
                site_id=val(raw, "site"),
                has_kit=val(raw, "haskit")
                if val(raw, "haskit") is not None
                else val(raw, "user_has_defuser"),
            )
            if (
                row.get("place") in ("BombsiteA", "BombsiteB")
                and row["site_id"] is not None
            ):
                row["site"] = row["place"][-1]
        out.append(row)
    return out


def reconcile(rows, balances):
    """Distinguish recorded item prices from attributable debits, without prorating."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["player_id"], row["tick"]].append(row)
    for (pid, tick), items in groups.items():
        before = balances.get((pid, tick - 1))
        after = balances.get((pid, tick))
        for row in items:
            delta = None
            if not pid:
                status = "unknown"
            elif len(items) > 1:
                status = "shared_tick"
            elif before is None or after is None:
                status = "unknown"
            else:
                delta = before - after
                if delta <= 0:
                    status = "no_debit"
                elif row.get("cost") is None:
                    status = "unknown"
                elif delta == row["cost"]:
                    status = "matched"
                else:
                    status = "other"
            row.update(
                payment_status=status,
                cash_drop=delta,
                verified_cost=delta
                if status == "matched" and row.get("was_sold") is False
                else None,
            )


def extract(parser, data, doc, progress=silent):
    from .events import PROPS

    kind = doc["dataset"]
    if kind in ("movement", "visits"):
        return read_samples(parser, data)
    if kind == "loadouts":
        return read_samples(parser, data, round(doc["filters"].get("at_s", 0) * RATE))
    names = ["item_purchase"] if kind == "purchases" else list(ACTION)
    records = parser.parse_events(
        ["round_start", *names],
        player=PROPS + (["has_defuser"] if kind == "bomb" else []),
        other=["total_rounds_played", "is_warmup_period"],
    )
    out = timeline_events(data, kind, {k: v.to_dict("records") for k, v in records})
    if kind == "purchases" and out:
        from .events import alias, val

        ticks = sorted({t for r in out for t in (r["tick"] - 1, r["tick"]) if t >= 0})
        progress("payments", len(ticks))
        values = parser.parse_ticks(["balance"], ticks=ticks)
        balances = {
            (alias(data["demo"], r.get("steamid")), r["tick"]): val(r, "balance")
            for r in values.to_dict("records")
        }
        reconcile(out, balances)
    return out


def synthetic(data, doc):
    from .events import base
    from .features import synthetic as round_example

    kind = doc["dataset"]
    rows = []
    targets = round_example({"fields": [{"kind": "snapshot", "at": 0}]})["frames"]
    deaths = {
        (r["round"], victim): tick
        for r in data["rounds"]
        for tick, _, victim, _ in data["deaths"]
        if r["start"] <= tick < r["end"]
    }
    for r in data["rounds"]:
        origin = r["start"]
        n = r["round"]
        if kind in ("bomb", "purchases"):
            items = (
                [(-7, "AK-47"), (-3, "Flashbang"), (10, "Smoke Grenade")]
                if kind == "purchases"
                else [(-5, "pickup"), (8, "drop"), (9, "pickup"), (24, "plant")]
            )
            for s, item in items:
                tick = origin + s * RATE
                if tick >= r["end"]:
                    continue
                row = base(r, tick, f"{kind[0].upper()}{len(rows) + 1:05}")
                row.update(
                    player_id="P07" if s >= 9 else "P06",
                    side="T",
                    place="TSpawn" if s < 0 else "Lobby" if s < 24 else "BombsiteB",
                    x=430,
                    y=-730,
                    z=-400,
                )
                if kind == "bomb":
                    row.update(
                        action=item,
                        site="B" if s == 24 else None,
                        site_id=10 if s == 24 else None,
                    )
                else:
                    price = {-7: 2700, -3: 200, 10: 300}[s]
                    row.update(
                        item=item,
                        cost=price,
                        was_sold=False,
                        cash_drop=price if s < 0 else 0,
                        payment_status="matched" if s < 0 else "no_debit",
                        verified_cost=price if s < 0 else None,
                    )
                rows.append(row)
            continue
        ticks = (
            range(origin, r["end"], STEP)
            if kind != "loadouts"
            else [origin + round(doc["filters"].get("at_s", 0) * RATE)]
        )
        for tick in ticks:
            if tick >= r["end"]:
                continue
            s = (tick - origin) / RATE
            for i in range(1, 11):
                side = "CT" if i <= 5 else "T"
                target = targets[str(origin)][i - 1]
                alive = tick < deaths.get((n, i), r["end"])
                if not alive and kind != "loadouts":
                    continue
                progress = min(1, s / (7 + i * 0.5))
                if s >= 30:
                    progress = max(0, 1 - (s - 30) / 10)
                x = 100 + i * 25
                y = -700 + i * 15
                place = (
                    target["last_place_name"]
                    if progress == 1
                    else side + "Spawn"
                    if progress == 0
                    else "Lobby"
                )
                pid = f"P{i:02}"
                row = base(
                    r,
                    tick,
                    ("L" if kind == "loadouts" else "M") + str(tick) + "-" + pid,
                )
                row.update(
                    player_id=pid,
                    side=side,
                    origin=origin,
                    x=x + progress * (target["X"] - x),
                    y=y + progress * (target["Y"] - y),
                    z=target["Z"],
                    place=place,
                    weapon=target["inventory"][0] if alive else None,
                    health=100 if alive else 0,
                    carries_bomb=(i == 6 and s < 8 or i == 7 and 9 <= s < 24),
                )
                if kind == "loadouts":
                    items = target["inventory"] + ["Smoke Grenade"] if alive else []
                    if row["carries_bomb"]:
                        items.append("C4 Explosive")
                    row.update(
                        alive=alive,
                        equip_value=target["current_equip_value"] if alive else 0,
                        balance=target["balance"],
                        helmet=alive,
                        armor=85 if alive else 0,
                        has_kit=alive and i == 2,
                        inventory=" | ".join(items),
                        smokes=int(alive),
                        flashes=0,
                        he=0,
                        fire=0,
                        decoys=0,
                    )
                rows.append(row)
    return totals(rows) if kind == "loadouts" else rows
