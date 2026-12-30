"""Per-round features and observation times. The winner is never a formula input."""

from statistics import median, pstdev

from . import coach, events, tracking
from .frames import RATE, needed, target
from .maps import EXAMPLES, example_template, sample_place
from .recipe import check, evaluate, validate

TABLES = ("features", "later", "timing", "outcomes")
__all__ = [
    "EXAMPLE",
    "TABLES",
    "compute",
    "example_template",
    "positions",
    "sample_rows",
    "synthetic",
]
EXAMPLE = EXAMPLES / "nuke.json"


def sample_position(n, i, s):
    """Shared synthetic positions for both point-in-time fields and sampled visits."""
    ramp = i <= (2, 0, 1, 1, 3, 2)[n - 1] or (i == 6 and n == 4)
    target = "Ramp" if ramp else "Outside" if i in (4, 7, 8) else "Lobby"
    x, y = {"Ramp": (500, -550), "Outside": (860, -1800), "Lobby": (-380, -800)}[target]
    progress = min(1, s / (7 + i * 0.5)) if s < 30 else max(0, 1 - (s - 30) / 10)
    place = (
        target
        if progress == 1
        else ("CTSpawn" if i <= 5 else "TSpawn")
        if not progress
        else "Lobby"
    )
    return (
        place,
        (100 + i * 25) * (1 - progress) + (x + i * 52) * progress,
        (-700 + i * 15) * (1 - progress) + (y + n * 35) * progress,
        -400 if i != 3 else -600,
    )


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
    plan = list(zip(rounds, [9, 18, 6, 27, 12, None], [2, 7, 4, 3, 9, None]))
    for r, opening, delay in plan:
        start = r["start"]
        if opening:
            data["deaths"].extend(
                [
                    [start + opening * RATE, 10, 5, 2],
                    [start + (opening + delay) * RATE, 4, 10, 3],
                ]
            )
    for kind in coach.dependencies(doc):
        data.setdefault("datasets", {})[tracking.key({"dataset": kind})] = sample_rows(
            data, {"dataset": kind, "filters": {}}, map_name
        )
    ticks = needed(data, doc)[0]
    for r, opening, delay in plan:
        start = r["start"]
        for tick in ticks:
            if not start <= tick < r["end"]:
                continue
            rows = data["frames"][str(tick)] = []
            for i in range(1, 11):
                alive = (
                    not opening
                    or i not in (5, 10)
                    or tick < start + (opening + (delay if i == 10 else 0)) * RATE
                )
                place, x, y, z = sample_position(r["round"], i, (tick - start) / RATE)
                label = sample_place(map_name, place, f"P{i:02}")
                rows.append(
                    {
                        "player_id": f"P{i:02}",
                        "team_num": 3 if i <= 5 else 2,
                        "is_alive": alive,
                        "last_place_name": label,
                        "X": x,
                        "Y": y,
                        "Z": z,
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


def sample_rows(data, doc, map_name):
    kind = doc["dataset"]
    rows = (
        tracking.synthetic(data, doc)
        if kind in tracking.FIELDS
        else events.synthetic(data, kind)
    )
    for row in rows:
        for key in ("place", "victim_place"):
            if key in row:
                row[key] = sample_place(
                    map_name,
                    row[key],
                    row.get("player_id") if kind in ("movement", "loadouts") else None,
                )
    return rows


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
    fn = {
        "sum": sum,
        "mean": lambda xs: sum(xs) / len(xs),
        "min": min,
        "max": max,
        "median": median,
        "std": pstdev,
    }[agg]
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
    grouped = coach.by_round(data, doc)
    if any("period" in f for f in doc["fields"]):
        result["summary"] = []
    for f in doc["fields"]:
        if f.get("period") == "match":
            value, n, tick, status = coach.match_total(grouped, data["rounds"], f)
            result["summary"].append(
                {
                    "demo": data["demo"],
                    "map": data["map"],
                    "field": f["id"],
                    "period": "match",
                    "round": n,
                    "value": value,
                    "available_tick": tick,
                    "status": status,
                }
            )
    for r in data["rounds"]:
        key = {"demo": data["demo"], "map": data["map"], "round": r["round"]}
        end = (r["end"] - r["start"]) / RATE if r["end"] else None
        result["outcomes"].append(dict(key, end_s=end, winner=r["winner"]))
        cells = {}
        current, later = key.copy(), key.copy()
        for f in doc["fields"]:
            if f.get("period") == "match":
                continue
            name = f["id"]
            if f["kind"] == "formula":
                cell = derive(formulas[name], cells)
            elif f["kind"] == "trade":
                cell = trade(data, r, f)
            elif f["kind"] in coach.KINDS:
                cell = coach.compute(data, grouped[r["round"]], r, f)
            else:
                cell = snapshot(data, r, f)
            cells[name] = cell
            value, tick, status = cell
            if f.get("period") == "round":
                result["summary"].append(
                    dict(
                        key,
                        field=name,
                        period="round",
                        value=value,
                        available_tick=tick,
                        status=status,
                    )
                )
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
