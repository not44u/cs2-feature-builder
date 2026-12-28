"""Per-round features and observation times. The winner is never a formula input."""

import json
from pathlib import Path

from .frames import RATE, needed, target
from .recipe import check, evaluate, validate

TABLES = ("features", "later", "timing", "outcomes")
EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "nuke.json"


def example_template(map_name="de_nuke"):
    name = {"de_nuke": "nuke.json", "de_inferno": "inferno.json"}.get(
        map_name, "general.json"
    )
    doc = json.loads(EXAMPLE.with_name(name).read_text(encoding="utf-8"))
    doc["map"] = map_name
    return doc


def sample_place(map_name, tag):
    """Assign invented labels only in the built-in fixtures."""
    if map_name == "de_nuke":
        return tag
    if map_name == "de_inferno":
        return {
            "Ramp": "Banana",
            "Outside": "Middle",
            "Lobby": "BombsiteB",
            "Silo": "SecondMid",
            "Garage": "Apartments",
        }.get(tag, tag)
    return None


def synthetic(doc):
    """Invented positions and events for trying the editor without game files."""
    rounds = [
        {
            "round": i,
            "start": i * 10000,
            "end": i * 10000 + length * RATE,
            "winner": "CT" if i % 2 else "T",
        }
        for i, length in enumerate([56, 39, 14, 49, 78, 61], 1)
    ]
    map_name = doc.get("map", "de_nuke")
    data = {
        "demo": "sample",
        "map": "sample" if map_name == "*" else map_name,
        "frames": {},
        "rounds": rounds,
        "deaths": [],
    }
    for r, count, opening, delay in zip(
        rounds, [2, 0, 1, 1, 3, 2], [9, 18, 6, 27, 12, None], [2, 7, 4, 3, 9, None]
    ):
        start = r["start"]
        if opening:
            data["deaths"].extend(
                [
                    [start + opening * RATE, 10, 5, 2],
                    [start + (opening + delay) * RATE, 4, 10, 3],
                ]
            )
        for tick in needed(data, doc)[0]:
            if not start <= tick < r["end"]:
                continue
            rows = data["frames"][str(tick)] = []
            for i in range(1, 11):
                alive = (
                    not opening
                    or i not in (5, 10)
                    or tick < start + (opening + (delay if i == 10 else 0)) * RATE
                )
                ramp = i <= count or (i == 6 and r["round"] == 4)
                place = "Ramp" if ramp else "Outside" if i in (4, 7, 8) else "Lobby"
                x, y = {
                    "Ramp": (500, -550),
                    "Outside": (860, -1800),
                    "Lobby": (-380, -800),
                }[place]
                label = sample_place(map_name, place)
                if map_name == "de_inferno" and i == 9:
                    label = "Apartments"
                rows.append(
                    {
                        "team_num": 3 if i <= 5 else 2,
                        "is_alive": alive,
                        "last_place_name": label,
                        "X": x + i * 52,
                        "Y": y + r["round"] * 35,
                        "Z": -400 if i != 3 else -600,
                        "current_equip_value": (
                            3000 + i * 100 + (r["round"] * 180 if i <= 5 else 0)
                        )
                        if alive
                        else 0,
                        "health": 100 if alive else 0,
                        "armor_value": 85 if alive else 0,
                        "balance": i * 50,
                        "has_helmet": alive,
                        "has_defuser": alive and i == 2,
                        "inventory": (
                            ["AWP" if i in (1, 8) else "M4A1-S" if i <= 5 else "AK-47"]
                            if alive
                            else []
                        ),
                        "total_rounds_played": r["round"] - 1,
                    }
                )
    return data


def matches(p, f):
    """Three-valued conjunction. A known false predicate can exclude an unknown."""
    checks = []

    def test(k, predicate):
        checks.append(None if p.get(k) is None else predicate(p[k]))

    life = f.get("life", "alive")
    if life != "any":
        test("is_alive", lambda x: x == (life == "alive"))
    if f.get("place"):
        test("last_place_name", lambda x: x == f["place"] if x else None)
    if "box" in f:
        for i, k in enumerate("XYZ"):
            low, high = f["box"][i * 2 : i * 2 + 2]
            test(k, lambda x, low=low, high=high: low <= x <= high)
    if f.get("min_value"):
        test("current_equip_value", lambda x: x >= f["min_value"])
    gear = f.get("gear", "any")
    if gear != "any":
        test(
            {"armor": "armor_value", "defuser": "has_defuser", "helmet": "has_helmet"}[
                gear
            ],
            bool,
        )
    if f.get("weapon"):
        test(
            "inventory",
            lambda items: f["weapon"].casefold() in [x.casefold() for x in items],
        )
    if False in checks:
        return False
    return None if None in checks else True


def snapshot(data, r, f):
    tick = target(r, f)
    if not r["end"]:
        return None, None, "incomplete"
    if tick >= r["end"]:
        return None, r["end"], "ended"
    players = data["frames"].get(str(tick), [])
    sides = {"any": (2, 3), "CT": (3,), "T": (2,)}[f.get("side", "any")]
    players = [p for p in players if p["team_num"] in sides]
    if any(sum(p["team_num"] == s for p in players) != 5 for s in sides) or any(
        p.get("total_rounds_played") != r["round"] - 1 for p in players
    ):
        return None, None, "missing_tick"
    selected = []
    for p in players:
        keep = matches(p, f)
        if keep is None:
            return None, None, "unknown"
        if keep:
            selected.append(p)
    agg = f.get("agg", "count")
    if agg == "count":
        return len(selected), tick, "ok"
    values = [p.get(f.get("metric", "current_equip_value")) for p in selected]
    if None in values:
        return None, None, "unknown"
    if not values and agg != "sum":
        return None, tick, "empty"
    fn = {"sum": sum, "mean": lambda xs: sum(xs) / len(xs), "min": min, "max": max}[agg]
    return fn(values), tick, "ok"


def trade(data, r, f):
    if not r["end"]:
        return None, None, "incomplete"
    kills = [e for e in data["deaths"] if r["start"] <= e[0] <= r["end"]]
    if not kills:
        return None, r["end"], "no_opening"
    tick, killer, victim, side = kills[0]
    if killer is None:
        return None, None, "unknown"
    stop = min(r["end"], tick + round(f["window"] * RATE))
    for when, attacker, dead, team in kills[1:]:
        if when > stop:
            break
        if attacker is None:
            return None, None, "unknown"
        if dead == killer and attacker != victim and team != side:
            return 1, when, "ok"
    return 0, stop, "ok"


def derive(formula, cells):
    node, refs = formula
    if any(cells[k][0] is None for k in refs):
        return None, None, "missing_input"
    tick = max(cells[k][1] for k in refs)
    try:
        return evaluate(node, {k: cells[k][0] for k in refs}), tick, "ok"
    except ArithmeticError:
        return None, tick, "math_error"


def compute(doc, data):
    formulas = validate(doc)
    check(doc["map"] in ("*", data["map"]), "Map mismatch / 地图不匹配 " + data["map"])
    result = {k: [] for k in TABLES}
    for r in data["rounds"]:
        key = {"demo": data["demo"], "map": data["map"], "round": r["round"]}
        end = (r["end"] - r["start"]) / RATE if r["end"] else None
        result["outcomes"].append(dict(key, end_s=end, winner=r["winner"]))
        cells = {}
        current, later = key.copy(), key.copy()
        for f in doc["fields"]:
            name = f["id"]
            if f["kind"] == "formula":
                cell = derive(formulas[name], cells)
            elif f["kind"] == "trade":
                cell = trade(data, r, f)
            else:
                cell = snapshot(data, r, f)
            cells[name] = cell
            value, tick, status = cell
            seconds = (tick - r["start"]) / RATE if tick is not None else None
            future = seconds is not None and seconds > doc["cutoff"]
            current[name] = None if future else value
            later[name] = value if future else None
            result["timing"].append(
                dict(
                    key,
                    field=name,
                    available_s=seconds,
                    status="later" if future and status == "ok" else status,
                )
            )
        result["features"].append(current)
        result["later"].append(later)
    return result


def positions(data, doc):
    """Only expose coordinates at the requested ticks, without identifiers."""
    dots = {}
    for f in doc["fields"]:
        if f["kind"] != "snapshot" or str(f["at"]) in dots:
            continue
        dots[str(f["at"])] = [
            [p["X"], p["Y"], p["Z"], p["team_num"], p["last_place_name"], r["round"]]
            for r in data["rounds"]
            if r["end"] and target(r, f) < r["end"]
            for p in data["frames"].get(str(target(r, f)), [])
            if p["is_alive"] and all(p[k] is not None for k in "XYZ")
        ]
    return dots
