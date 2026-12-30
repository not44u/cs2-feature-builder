"""Coach observations and cutoff-safe model tables over the same local cache."""

from collections import Counter, defaultdict
from math import floor

from . import events, features, firsts, frames, recipe, tracking
from .recipe import check, number

TABLES = ("features", "players", "positions", "events", "grid", "transitions")
EVENTS = ("grenades", "damage", "kills", "bomb")
SOURCES = {
    "players": ("movement", "kills", "damage", "grenades"),
    "positions": ("movement",),
    "grid": ("movement",),
    "transitions": ("movement",),
}
FIRST = {"contact": "enemy_hurt", "opener": "kill"}
KEY = ["demo", "map", "round"]
POINT = ["time_s", "player_id", "side", "place", "x", "y", "z"]
COLUMNS = {
    "players": [
        "player_id",
        "side",
        "samples",
        "distance_xy",
        "damage",
        "kills",
        "throws",
        "first_damage_s",
    ],
    "positions": POINT + ["health", "delta_xy", "speed_xy", "carries_bomb"],
    "events": POINT
    + [
        "event",
        "event_id",
        "weapon",
        "victim_id",
        "victim_place",
        "victim_side",
        "victim_x",
        "victim_y",
        "victim_z",
        "relation",
        "dmg_health",
        "action",
    ],
    "grid": ["time_s", "cell_x", "cell_y", "cell_z", "ct_n", "t_n"],
    "transitions": POINT + ["from_place", "from_x", "from_y", "from_z"],
    "labels": ["ct_win"],
    "timing": ["field", "available_s", "status"],
}


def round_doc(doc):
    return {k: doc[k] for k in ("version", "map", "fields", "cutoff")}


def validate(doc):
    check(
        isinstance(doc, dict)
        and set(doc)
        == {
            "version",
            "workspace",
            "map",
            "cutoff",
            "fields",
            "include",
            "filters",
            "step",
            "cell",
            "normalize",
        },
        "Invalid workspace template / 工作区模板格式错误",
    )
    include = doc["include"]
    review = doc["workspace"] == "review"
    check(
        (review or doc["workspace"] == "dataset")
        and isinstance(include, list)
        and 0 < len(include) <= len(TABLES)
        and all(key in TABLES for key in include)
        and len(set(include)) == len(include),
        "Choose output tables / 请勾选数据表",
    )
    if review:
        check(
            set(include)
            in ({"features"}, {"transitions"}, {"events"}, {"events", "transitions"}),
            "Invalid review / 复盘选项无效",
        )
    config = round_doc(doc)
    if "features" not in include:
        check(config["fields"] == [], "Unexpected fields / 请检查逐回合字段")
        config["fields"] = [{"kind": "snapshot", "id": "test", "at": 0}]
    recipe.validate(config)
    check(
        all(f.get("period") != "match" for f in config["fields"]),
        "Match totals are for Classic Tag review only / 整场汇总只供经典 Tag 复盘",
    )
    check(
        not any(f["id"] == "ct_win" for f in config["fields"]),
        "ct_win is reserved for labels / ct_win 是胜负标签的保留名",
    )
    check(
        number(doc["step"])
        and doc["step"] in (0.25, 0.5, 1, 2, 5)
        and type(doc["cell"]) is int
        and doc["cell"] in (64, 128, 256, 512)
        and type(doc["normalize"]) is bool,
        "Invalid sampling options / 采样参数无效",
    )
    f = doc["filters"]
    check(
        isinstance(f, dict)
        and set(f) == {"side", "place", "weapon", "event", "from_s", "to_s"}
        and f["event"] in ("all", *EVENTS, *FIRST)
        and number(f["from_s"])
        and (
            (review and f["to_s"] is None and f["from_s"] == 0)
            or (number(f["to_s"]) and f["from_s"] <= f["to_s"])
        )
        and f["side"] in ("any", "CT", "T")
        and f["weapon"] in ("", *events.FIRE, *events.START.values())
        and (not f["weapon"] or f["event"] == "grenades"),
        "Check time and event filters / 请检查时间与事件筛选",
    )
    check(isinstance(f["place"], str), "Invalid place / 地点无效")
    if f["place"]:
        recipe.validate_snapshot({"at": 0, "place": f["place"]})


def sources(doc):
    keys = set()
    for table in doc["include"]:
        if table == "events":
            kind = doc["filters"]["event"]
            if kind == "all":
                keys.update(EVENTS)
            elif kind in FIRST:
                keys.add(firsts.SOURCES[FIRST[kind]])
            else:
                keys.add(kind)
        else:
            keys.update(SOURCES.get(table, ()))
    return sorted(keys)


def load(doc, *, key=None, path=None, rosters=None, **kwargs):
    validate(doc)
    cfg = round_doc(doc)
    review = doc["workspace"] == "review"
    if key == "sample":
        if cfg["map"] == "*":
            cfg["map"] = "de_nuke"
        data = features.synthetic(cfg)
        if review:
            data["roster"] = {f"P{i:02}": f"Player {i:02}" for i in range(1, 11)}
        for name in sources(doc):
            request = {"dataset": name, "filters": {}}
            tables = data.setdefault("datasets", {})
            if tracking.key(request) not in tables:
                tables[tracking.key(request)] = features.sample_rows(
                    data, request, cfg["map"]
                )
        return data, {"ticks": 0}
    return frames.source(
        cfg,
        path=path,
        digest=key,
        rosters=rosters if review else None,
        extra_sources=sources(doc),
        display_names=review and "features" not in doc["include"],
        **kwargs,
    )


def columns(doc):
    cols = {}
    for k in doc["include"]:
        names = [f["id"] for f in doc["fields"]] if k == "features" else COLUMNS[k]
        cols[k] = KEY + names
        if doc["normalize"] and k in ("positions", "events", "transitions"):
            cols[k] += [
                x + "_scaled"
                for x in names
                if x
                in (
                    "x",
                    "y",
                    "z",
                    "from_x",
                    "from_y",
                    "from_z",
                    "victim_x",
                    "victim_y",
                    "victim_z",
                )
            ]
        if doc["normalize"] and k in ("positions", "events", "transitions", "players"):
            cols[k] += ["is_ct"]
    if doc["workspace"] == "dataset":
        cols["labels"] = KEY + COLUMNS["labels"]
        if "features" in cols:
            cols["timing"] = KEY + COLUMNS["timing"]
    return cols


def movement(data, live):
    return (
        p
        for p in data["datasets"]["movement"]
        if p["round"] in live
        and live[p["round"]]["start"] <= p["tick"] <= live[p["round"]]["stop"]
    )


def transitions(samples):
    # A new label after a missing tick is not evidence of a known route.
    prev = {}
    for row in samples:
        pid = row["player_id"]
        if not pid:
            continue
        k = (row["round"], pid)
        old = prev.get(k)
        prev[k] = row
        if (
            old
            and old["side"] == row["side"]
            and row["tick"] - old["tick"] == tracking.STEP
            and old.get("place")
            and row.get("place")
            and old["place"] != row["place"]
        ):
            yield dict(
                row, **{"from_" + c: old.get(c) for c in ("place", "x", "y", "z")}
            )


def relevant(row, f):
    return (
        f["from_s"] <= row["time_s"]
        and (f["to_s"] is None or row["time_s"] <= f["to_s"])
        and f["side"] in ("any", row.get("side"))
        and (not f["place"] or row.get("place") == f["place"])
    )


def event_rows(data, live, kind):
    for source in (
        EVENTS
        if kind == "all"
        else [firsts.SOURCES[FIRST[kind]] if kind in FIRST else kind]
    ):
        seen = set()
        rows = data["datasets"][tracking.key({"dataset": source})]
        for p in sorted(rows, key=lambda row: row["tick"]):
            n = p["round"]
            if n not in live or not live[n]["start"] <= p["tick"] <= live[n]["stop"]:
                continue
            if kind in FIRST:
                if n in seen or not firsts.qualifies(p, FIRST[kind]):
                    continue
                seen.add(n)
            yield dict(p, event=source)


def player_rows(data, live):
    # Observed distance sums adjacent 0.25 s segments only. Never interpolate gaps.
    people = {}

    def get(p):
        return people.setdefault(
            (p["round"], p["player_id"]),
            {
                "round": p["round"],
                "player_id": p["player_id"],
                "side": p["side"],
                "samples": 0,
                "distance_xy": None,
                "damage": 0,
                "kills": 0,
                "throws": 0,
                "first_damage_s": None,
            },
        )

    for p in tracking.movement(movement(data, live), tracking.STEP):
        if not p.get("player_id"):
            continue
        row = get(p)
        row["samples"] += 1
        if p["delta_xy"] is not None:
            row["distance_xy"] = (row["distance_xy"] or 0) + p["delta_xy"]
    for kind in ("kills", "damage", "grenades"):
        for p in event_rows(data, live, kind):
            if not p.get("player_id"):
                continue
            row = get(p)
            if kind == "grenades":
                row["throws"] += 1
            elif kind == "kills" and firsts.qualifies(p, "kill"):
                row["kills"] += 1
            elif kind == "damage" and firsts.qualifies(p, "dealt"):
                row["damage"] += p["dmg_health"]
                if row["first_damage_s"] is None:
                    row["first_damage_s"] = p["time_s"]
    return list(people.values())


def cells(samples, size):
    counts = defaultdict(Counter)
    for p in samples:
        xyz = tracking.coordinates(p)
        if None not in xyz:
            k = (p["round"], p["time_s"], *(floor(x / size) for x in xyz))
            counts[k][p["side"]] += 1
    for (n, time, x, y, z), cnt in sorted(counts.items()):
        yield {
            "round": n,
            "time_s": time,
            "cell_x": x,
            "cell_y": y,
            "cell_z": z,
            "ct_n": cnt["CT"],
            "t_n": cnt["T"],
        }


def detail(doc, data, live, name):
    f = doc["filters"]
    if name == "players":
        return player_rows(data, live)
    if name == "events":
        w = f["weapon"]
        return sorted(
            (
                p
                for p in event_rows(data, live, f["event"])
                if relevant(p, f)
                and (
                    not w
                    or p.get("weapon") == w
                    or (w == "fire" and p.get("weapon") in events.FIRE)
                )
            ),
            key=lambda p: p["tick"],
        )
    samples = movement(data, live)
    if name == "transitions":
        return (p for p in transitions(samples) if relevant(p, f))
    rows = tracking.movement(samples, round(doc["step"] * frames.RATE))
    if name == "grid":
        return cells(rows, doc["cell"])
    return rows


def prepare(doc, data):
    review = doc["workspace"] == "review"
    live = {}
    excluded = Counter(ended=0, incomplete=0)
    for r in data["rounds"]:
        if r["end"] is None:
            excluded["incomplete"] += 1
            continue
        stop = r["end"] if review else r["start"] + floor(doc["cutoff"] * frames.RATE)
        if not review and stop >= r["end"]:
            excluded["ended"] += 1
            continue
        live[r["round"]] = dict(r, stop=stop)
    return live, excluded


def build(doc, data, demo):
    """Never include a row after the prediction cutoff or copy a whole source row."""
    live, excluded = prepare(doc, data)
    review = doc["workspace"] == "review"
    labels = {
        n: int(r["winner"] == "CT") if r["winner"] in ("CT", "T") else None
        for n, r in live.items()
    }
    output = {}
    times = {}
    if "features" in doc["include"]:
        result = features.compute(round_doc(doc), data)
        times = {(p["round"], p["field"]): p for p in result["timing"]}
    for name, keys in columns(doc).items():
        if name == "labels":
            rows = ({"round": n, "ct_win": v} for n, v in labels.items())
        elif name == "features":
            rows = result["features"]
        elif name == "timing":
            rows = result["timing"]
        else:
            rows = detail(doc, data, live, name)
        items = output[name] = []
        for p in rows:
            n = p["round"]
            if n not in live:
                continue
            record = {k: p.get(k) for k in keys}
            record.update(demo=demo, map=data["map"])
            if name == "features" and not review:
                for k in keys[3:]:
                    info = times[n, k]
                    if (
                        info["available_s"] is None
                        or info["available_s"] > doc["cutoff"]
                        or info["status"] != "ok"
                    ):
                        record[k] = None
            elif name == "features" and review:
                for k in keys[3:]:
                    record[k + "_status"] = times[n, k]["status"]
            if name != "features" and "is_ct" in keys:
                record["is_ct"] = (
                    int(p["side"] == "CT") if p.get("side") in ("CT", "T") else None
                )
                for k in keys:
                    if k.endswith("_scaled") and p.get(k[:-7]) is not None:
                        record[k] = p[k[:-7]] / 1024
            items.append(record)
    return output, labels, excluded


def preview(doc, data, stats):
    review = doc["workspace"] == "review"
    output, labels, excluded = build(doc, data, "D001")
    info = {
        "id": data["demo"],
        "reads": stats,
        "excluded": excluded,
        "eligible": len(labels),
        "counts": {k: len(v) for k, v in output.items()},
        "tables": {},
    }
    if review:
        info.update(tables=output, winners=labels, names=data.get("roster", {}))
    else:
        from .package import dictionary

        info["schema"] = dictionary(doc)
        info["tables"] = {k: v[:100] for k, v in output.items()}
        info["blocked"] = sum(
            r["available_s"] is not None and r["available_s"] > doc["cutoff"]
            for r in output.get("timing", ())
        )
    return info
