"""Round features over the same event and live movement tables as the detail view."""

import math
from collections import defaultdict

from . import events, tracking
from .frames import RATE
from .recipe import check, number, validate_snapshot

KINDS = ("interval", "trigger", "link", "distance", "region")
COMBAT = ("damage", "kills")
SOURCES = {
    "grenades": "grenades",
    "kills": "kills",
    "damage": "damage",
    "plant": "bomb",
    "defuse": "bomb",
}
ZONE = {"place", "box", "box_name"}
BASE = {"id", "kind"}


def zone_check(obj):
    validate_snapshot({"at": 0, **{k: obj[k] for k in ZONE & obj.keys()}})


def check_event(spec):
    check(
        isinstance(spec, dict)
        and isinstance(spec.get("event"), str)
        and spec["event"] in SOURCES,
        "Select an event / 请选择事件",
    )
    event = spec["event"]
    allowed = {"event", "side"} | ZONE
    if event in COMBAT:
        allowed.add("location")
        check(
            spec.get("location", "actor") in ("actor", "victim"),
            "Invalid location / 位置对象无效",
        )
    if event == "grenades":
        allowed.add("weapon")
        check(
            spec.get("weapon", "") in ("", *events.FIRE, *events.START.values()),
            "Invalid grenade / 道具无效",
        )
    check(
        spec.keys() <= allowed and spec.get("side", "any") in ("CT", "T", "any"),
        "Invalid event filter / 事件条件无效",
    )
    zone_check(spec)


def validate_field(f):
    kind = f["kind"]
    if kind != "region":
        check_event(f.get("on"))
    if kind in ("interval", "region"):
        a, b = f.get("from_s"), f.get("to_s")
        if "period" in f:
            check(
                f["period"] in ("round", "match") and not {"from_s", "to_s"} & f.keys(),
                "Use a full period or seconds / 整小局、整场比赛与自定义秒数只能选一种",
            )
        else:
            check(
                number(a) and number(b) and round(a * RATE) < round(b * RATE),
                "Choose a start before the end (0–300 s) / 开始要早于结束，范围 0–300 秒",
            )
    if kind == "trigger":
        check(
            number(f.get("offset"), -300, 300) and "at" not in f,
            "Trigger offset / 相对触发偏移 −300 至 300 秒",
        )
        validate_snapshot(
            {"at": 0, **{k: v for k, v in f.items() if k not in ("on", "offset")}}
        )
        return
    keys = BASE | {"on", "measure"}
    if kind == "interval":
        keys |= {"from_s", "to_s", "period"}
        measures = ["count", "first_s", "players"]
        if f["on"]["event"] == "damage":
            measures.append("damage_sum")
    elif kind == "link":
        keys |= {"then", "window", "match"}
        check_event(f.get("then"))
        check(number(f.get("window"), 0.1, 60), "Event window / 关联窗口 0.1–60 秒")
        matches = ["any", "same_actor", "same_side", "opposite_side"]
        if f["on"]["event"] in COMBAT and f["then"]["event"] in COMBAT:
            matches += ["same_victim", "same_pair"]
        check(f.get("match", "any") in matches, "Invalid relation / 关联关系无效")
        measures = ["occurred", "delay_s"]
    elif kind == "distance":
        check(f["on"]["event"] in COMBAT, "Choose damage or kills / 请选择伤害或击杀")
        measures = ["nearest_ally", "duel"]
    else:
        keys = BASE | ZONE | {"side", "from_s", "to_s", "measure", "period"}
        check(
            f.get("side", "any") in ("CT", "T", "any")
            and bool(f.get("place") or f.get("box")),
            "Select a region / 请选择具体区域",
        )
        zone_check(f)
        check(
            "period" in f or all((s * 4).is_integer() for s in (float(a), float(b))),
            "Region times use 0.25 s steps / 区域行为起止时间为 0.25 秒的倍数",
        )
        measures = [
            "first_seen_s",
            "entry_s",
            "exit_s",
            "person_s",
            "returns",
            "players",
        ]
    check(
        f.keys() <= keys and f.get("measure") in measures,
        "Check field options / 请检查统计方式与字段参数",
    )


def dependencies(doc):
    needed = set()
    for f in doc["fields"]:
        if f["kind"] == "region":
            needed.update(("movement", "kills"))
        for key in ("on", "then"):
            if key in f:
                needed.add(SOURCES[f[key]["event"]])
    return sorted(needed)


def by_round(data, doc):
    index = defaultdict(lambda: defaultdict(list))
    for source in dependencies(doc):
        key = tracking.key({"dataset": source})
        for row in data["datasets"][key]:
            index[row["round"]][source].append(row)
    return index


def location(row, zone):
    if "box" in zone:
        value = tracking.region_of(row, zone["box"])
        return None if value is None else bool(value)
    if "place" in zone:
        return row.get("place") == zone["place"] if row.get("place") else None
    return True


def matches(row, spec):
    event = spec["event"]
    checks = []
    if event in COMBAT:
        if row.get("weapon") in ("world", "worldspawn", "fall", "planted_c4"):
            return False
        checks.append(
            None if row.get("relation") is None else row["relation"] == "enemy"
        )
    elif event == "grenades":
        w = spec.get("weapon")
        if w:
            actual = row.get("weapon")
            checks.append(
                None
                if not actual or (actual == "fire" and w in events.FIRE)
                else actual == w or (w == "fire" and actual in events.FIRE)
            )
    elif row.get("action") != event:
        return False
    if spec.get("side", "any") != "any":
        checks.append(row["side"] == spec["side"] if row.get("side") else None)
    if spec.get("location") == "victim":
        row = {key: row.get("victim_" + key) for key in ("place", "x", "y", "z")}
    checks.append(location(row, spec))
    return conjunction(checks)


def conjunction(checks):
    return False if False in checks else None if None in checks else True


def relation(first, row, match):
    if match == "any":
        return True
    if match == "same_pair":
        return conjunction(
            [relation(first, row, "same_actor"), relation(first, row, "same_victim")]
        )
    k = {"same_actor": "player_id", "same_victim": "victim_id"}.get(match, "side")
    if not row.get(k) or not first.get(k):
        return None
    return (row[k] == first[k]) != (match == "opposite_side")


def select(rows, spec, start, stop, first=None, match="any"):
    for row in rows.get(SOURCES[spec["event"]], ()):
        if start <= row["tick"] <= stop:
            hit = matches(row, spec)
            if first is not None:
                hit = conjunction([hit, relation(first, row, match)])
            if hit is not False:
                yield row if hit else None


def bounds(r, f):
    if "period" in f:
        return r["start"], r["end"]
    return tuple(r["start"] + round(f[k] * RATE) for k in ("from_s", "to_s"))


def opening(rows, r, f):
    return next(select(rows, f["on"], r["start"], r["end"]), False)


def followup(rows, r, f, first):
    start = first["tick"]
    stop = min(r["end"], start + round(f["window"] * RATE))
    hit = next(
        select(rows, f["then"], start + 1, stop, first, f.get("match", "any")), False
    )
    return hit, stop


def review_events(doc, data):
    """Web-only context for each rule. Keep observations out of model tables."""
    fields = [f for f in doc["fields"] if "on" in f and f.get("period") != "match"]
    if not fields:
        return {}
    groups = by_round(data, {"fields": fields})
    details = {f["id"]: {} for f in fields}
    for r in data["rounds"]:
        if not r["end"]:
            continue
        rows = groups[r["round"]]
        for f in fields:
            if f["kind"] == "interval":
                start, stop = bounds(r, f)
                first = next(select(rows, f["on"], start, min(stop, r["end"])), False)
            else:
                first = opening(rows, r, f)
            if not first:
                continue
            matches = [first]
            if f["kind"] == "link":
                hit, _ = followup(rows, r, f, first)
                if hit:
                    matches.append(hit)
            details[f["id"]][r["round"]] = [
                {k: row.get(k) for k in ("time_s", "place", "victim_place")}
                for row in matches
            ]
    return details


def observation_tick(row, f):
    return row["tick"] + round(f.get("offset", 0) * RATE)


def dynamic_ticks(data, doc):
    fields = [
        f
        for f in doc["fields"]
        if f["kind"] == "trigger"
        or (f["kind"] == "distance" and f["measure"] == "nearest_ally")
    ]
    if not fields:
        return
    grouped = by_round(data, {"fields": fields})
    for r in data["rounds"]:
        if r["end"]:
            for f in fields:
                row = opening(grouped[r["round"]], r, f)
                if row:
                    tick = observation_tick(row, f)
                    if r["start"] <= tick < r["end"]:
                        yield tick, f["kind"] == "distance"


UNKNOWN = (None, None, "unknown")


def interval(rows, r, f, *, distinct=None):
    start, stop = bounds(r, f)
    hits = select(rows, f["on"], start, min(stop, r["end"]))
    m = f["measure"]
    if m == "first_s":
        first = next(hits, False)
        if first is None:
            return UNKNOWN
        if first:
            return first["time_s"], first["tick"], "ok"
    if stop > r["end"]:
        return None, r["end"], "ended"
    if m == "first_s":
        return None, stop, "no_event"
    values = []
    key = {"damage_sum": "dmg_health", "players": "player_id"}.get(m)
    for row in hits:
        if row is None or (key and row.get(key) is None):
            return UNKNOWN
        values.append(row[key] if key else 1)
    if m == "players" and distinct is not None:
        distinct.update(values)
    return (len(set(values)) if m == "players" else sum(values)), stop, "ok"


def linked(rows, r, f, first):
    start = first["tick"]
    hit, stop = followup(rows, r, f, first)
    if hit is None:
        return UNKNOWN
    if not hit:
        return (
            (0, stop, "ok")
            if f["measure"] == "occurred"
            else (None, stop, "no_followup")
        )
    value = 1 if f["measure"] == "occurred" else (hit["tick"] - start) / RATE
    return value, hit["tick"], "ok"


def distance(data, r, f, first):
    tick = first["tick"]
    if f["measure"] == "duel":
        d = first.get("distance_units")
        return UNKNOWN if d is None else (d, tick, "ok")
    if tick >= r["end"]:
        return None, r["end"], "ended"
    side = {"CT": 3, "T": 2}.get(first.get("victim_side"))
    players = [p for p in data["frames"].get(str(tick), []) if p["team_num"] == side]
    ids = {p.get("player_id") for p in players}
    if (
        len(players) != 5
        or len(ids) != 5
        or None in ids
        or first.get("victim_id") not in ids
        or any(p.get("total_rounds_played") != r["round"] - 1 for p in players)
    ):
        return None, None, "missing_tick"
    point = [first.get("victim_" + k) for k in "xyz"]
    values = []
    for p in players:
        if p["player_id"] == first["victim_id"]:
            continue
        if p.get("is_alive") is None:
            return UNKNOWN
        if p["is_alive"]:
            xyz = [p.get(k) for k in "XYZ"]
            if None in point + xyz:
                return UNKNOWN
            values.append(math.dist(point, xyz))
    return (min(values), tick, "ok") if values else (None, tick, "no_ally")


def region(rows, r, f, *, distinct=None):
    """Require complete live coverage. A death is never counted as an exit."""
    start, stop = bounds(r, f)
    first_only = f["measure"] in ("entry_s", "exit_s", "first_seen_s")
    if start >= r["end"] or (not first_only and stop > r["end"]):
        return None, r["end"], "ended"
    sides = ("CT", "T") if f.get("side", "any") == "any" else (f["side"],)
    samples = defaultdict(dict)
    for row in rows.get("movement", ()):
        if row["side"] in sides and row["tick"] <= stop:
            samples[row["tick"]][row["player_id"]] = row
    live = samples[r["start"]].copy()
    if any(sum(row["side"] == s for row in live.values()) != 5 for s in sides):
        return None, None, "missing_tick"
    deaths = {
        e["victim_id"]: e["tick"] for e in rows.get("kills", ()) if e.get("victim_id")
    }
    previous = {}
    left = set()
    seen = set()
    returns = person_s = 0
    m = f["measure"]
    # Event times include the right boundary. Occupancy uses left-endpoint samples.
    for tick in range(start, min(stop + 1, r["end"]), tracking.STEP):
        if m == "person_s" and tick == stop:
            break
        frame = samples[tick]
        expected = {pid for pid in live if deaths.get(pid, r["end"]) > tick}
        if expected - frame.keys() or frame.keys() - live.keys():
            return None, None, "missing_tick"
        states = {pid: location(frame[pid], f) for pid in expected}
        if None in states.values():
            return UNKNOWN
        for pid, inside in states.items():
            if inside:
                seen.add(pid)
                person_s += min(tracking.STEP, stop - tick) / RATE
                if m == "first_seen_s":
                    return (tick - r["start"]) / RATE, tick, "ok"
                if previous.get(pid) is False:
                    if m == "entry_s":
                        return (tick - r["start"]) / RATE, tick, "ok"
                    if pid in left:
                        returns += 1
                        left.remove(pid)
            elif previous.get(pid) is True:
                if m == "exit_s":
                    return (tick - r["start"]) / RATE, tick, "ok"
                left.add(pid)
            previous[pid] = inside
    if stop > r["end"]:
        return None, r["end"], "ended"
    if first_only:
        return None, stop, "no_event"
    if distinct is not None:
        distinct.update(seen)
    return (
        {"person_s": person_s, "returns": returns, "players": len(seen)}[m],
        stop,
        "ok",
    )


def match_total(grouped, rounds, f):
    """One replay-only value. Reset movement state each round, deduplicate IDs across rounds."""
    if not rounds or any(
        not r["end"] or r["round"] != n for n, r in enumerate(rounds, 1)
    ):
        return None, None, None, "incomplete"
    end = rounds[-1]["end"]
    first = f["measure"] in ("first_s", "entry_s", "exit_s", "first_seen_s")
    calculate = interval if f["kind"] == "interval" else region
    distinct = set()
    total = 0
    for r in rounds:
        value, _, status = calculate(grouped[r["round"]], r, f, distinct=distinct)
        if first and status == "no_event":
            continue
        if status != "ok":
            return None, None, end, status
        if first:
            return value, r["round"], end, "ok"
        total += value
    if first:
        return None, None, end, "no_event"
    return (len(distinct) if f["measure"] == "players" else total), None, end, "ok"


def compute(data, rows, r, f):
    from .features import snapshot

    if not r["end"]:
        return None, None, "incomplete"
    if f["kind"] == "region":
        return region(rows, r, f)
    if f["kind"] == "interval":
        return interval(rows, r, f)
    first = opening(rows, r, f)
    if first is None:
        return UNKNOWN
    if not first:
        return None, r["end"], "no_event"
    if f["kind"] == "link":
        return linked(rows, r, f, first)
    if f["kind"] == "distance":
        return distance(data, r, f, first)
    tick = observation_tick(first, f)
    if tick < r["start"]:
        return None, first["tick"], "before_freeze"
    value, when, status = snapshot(data, r, dict(f, at=(tick - r["start"]) / RATE))
    return value, max(first["tick"], when) if when is not None else None, status
