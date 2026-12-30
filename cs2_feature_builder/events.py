"""Coach-facing event rows. Cache only normalized, pseudonymous data."""

import hashlib
import math
import re
from collections import defaultdict

from . import firsts, tracking
from .frames import RATE, missing, silent
from .recipe import check, number

COMMON = [
    "demo",
    "map",
    "round",
    "event_id",
    "time_s",
    "tick",
    "player_id",
    "side",
    "weapon",
    "place",
    "x",
    "y",
    "z",
]
TARGET = [
    "victim_id",
    "victim_side",
    "victim_place",
    "victim_x",
    "victim_y",
    "victim_z",
    "distance_units",
    "relation",
    "hitgroup",
]
EFFECT = [
    "throw_source",
    "effect_s",
    "effect_x",
    "effect_y",
    "effect_z",
    "end_s",
    "duration_s",
    "effect_status",
]
FIELDS = {
    "grenades": COMMON + EFFECT,
    "kills": COMMON
    + TARGET
    + ["headshot", "through_smoke", "penetrations", "noscope", "assister_id"],
    "damage": COMMON + TARGET + ["dmg_health", "dmg_armor", "hp_after", "armor_after"],
}
DEFAULTS = {
    "grenades": [
        "round",
        "time_s",
        "player_id",
        "side",
        "weapon",
        "place",
        "event_id",
        "x",
        "y",
        "z",
    ],
    "kills": [
        "round",
        "time_s",
        "player_id",
        "side",
        "weapon",
        "place",
        "victim_id",
        "victim_place",
        "headshot",
        "distance_units",
    ],
    "damage": [
        "round",
        "time_s",
        "player_id",
        "side",
        "weapon",
        "place",
        "victim_id",
        "victim_side",
        "victim_place",
        "dmg_health",
        "hp_after",
        "hitgroup",
    ],
}
TYPES = {
    **dict.fromkeys(
        [
            "demo",
            "map",
            "event_id",
            "player_id",
            "side",
            "weapon",
            "place",
            "victim_id",
            "victim_side",
            "victim_place",
            "relation",
            "assister_id",
            "effect_status",
            "throw_source",
        ],
        "text",
    ),
    "hitgroup": "text",
    **dict.fromkeys(
        [
            "round",
            "tick",
            "penetrations",
            "dmg_health",
            "dmg_armor",
            "hp_after",
            "armor_after",
        ],
        "int",
    ),
    **dict.fromkeys(["headshot", "through_smoke", "noscope"], "bool"),
}
FIELDS.update(tracking.FIELDS)
DEFAULTS.update(tracking.DEFAULTS)
TYPES.update(tracking.TYPES)
FIELDS["firsts"] = firsts.fields("hurt")
DEFAULTS["firsts"] = firsts.defaults("hurt")
TYPES.update(dict.fromkeys(("event", "other_id", "other_side", "other_place"), "text"))
NAME_FIELDS = {
    "player_name": "player_id",
    "victim_name": "victim_id",
    "assister_name": "assister_id",
    "other_name": "other_id",
}
TYPES.update(dict.fromkeys(NAME_FIELDS, "text"))


def with_names(fields):
    # Several tables share their base columns. Enrich a copy for each table.
    expanded = fields.copy()
    for name, identifier in NAME_FIELDS.items():
        if identifier in expanded:
            expanded.insert(expanded.index(identifier), name)
    return expanded


for kind, fields in list(FIELDS.items()):
    FIELDS[kind] = with_names(fields)
PROPS = ["X", "Y", "Z", "team_num", "last_place_name"]
START = {
    "inferno_startburn": "fire",
    "smokegrenade_detonate": "smokegrenade",
    "flashbang_detonate": "flashbang",
    "hegrenade_detonate": "hegrenade",
    "decoy_started": "decoy",
}
END = {
    "inferno_expire": "fire",
    "smokegrenade_expired": "smokegrenade",
    "decoy_detonate": "decoy",
}
FIRE = ("incgrenade", "molotov")
PROJECTILES = {
    "CMolotovProjectile": "fire",
    "CIncendiaryGrenadeProjectile": "incgrenade",
    "CSmokeGrenadeProjectile": "smokegrenade",
    "CFlashbangProjectile": "flashbang",
    "CHEGrenadeProjectile": "hegrenade",
    "CDecoyProjectile": "decoy",
    "CDecoyGrenadeProjectile": "decoy",
}
INPUTS = {
    "grenades": ["grenade_thrown", "weapon_fire", *START, *END],
    "kills": ["player_death"],
    "damage": ["player_hurt"],
}


def template(kind, *, nicknames=False, event="hurt"):
    display = (
        {identifier: name for name, identifier in NAME_FIELDS.items()}
        if nicknames
        else {}
    )
    return {
        "version": 1,
        "map": "*",
        "dataset": kind,
        "filters": {"event": event, "scope": "player"} if kind == "firsts" else {},
        "columns": [
            display.get(k, k)
            for k in (firsts.defaults(event) if kind == "firsts" else DEFAULTS[kind])
        ],
    }


def validate(doc):
    check(
        isinstance(doc, dict)
        and set(doc) == {"version", "map", "dataset", "filters", "columns"}
        and type(doc["version"]) is int
        and doc["version"] == 1,
        "Invalid event template / 事件模板无效",
    )
    kind, filters, columns = doc["dataset"], doc["filters"], doc["columns"]
    check(isinstance(kind, str) and kind in FIELDS, "Unknown dataset / 未知数据集")
    check(isinstance(filters, dict), "Invalid filters / 筛选条件无效")
    fields = FIELDS[kind]
    if kind == "firsts":
        event = filters.get("event")
        check(
            isinstance(event, str)
            and event in firsts.SOURCES
            and filters.get("scope", "player") in ("player", "round"),
            "Choose an event and scope / 请选择首次事件和统计范围",
        )
        fields = with_names(firsts.fields(event))
    check(
        isinstance(doc["map"], str) and re.fullmatch(r"\*|[a-z0-9_]{1,64}", doc["map"]),
        "Invalid map / 地图无效",
    )
    check(
        isinstance(columns, list)
        and 1 <= len(columns) <= len(fields)
        and all(isinstance(k, str) and k in fields for k in columns)
        and len(set(columns)) == len(columns),
        "Select unique columns / 至少选择一个列名且不能重复",
    )
    allowed = {"round", "side", "player_id", "place"} | tracking.EXTRA.get(kind, set())
    if kind == "firsts":
        allowed = {"event", "scope", "round", "side", "player_id"}
    else:
        if {"x", "y", "z"}.issubset(fields):
            allowed.update(("box", "box_name"))
        if "weapon" in fields:
            allowed.add("weapon")
    if kind != "loadouts":
        allowed.update(("from_s", "to_s"))
    check(
        filters.keys() <= allowed,
        "Invalid filters / 筛选条件无效",
    )
    check(filters.get("side", "any") in ("CT", "T", "any"), "Invalid side / 阵营无效")
    if kind == "grenades":
        check(
            filters.get("weapon", "") in ("", *FIRE, *START.values()),
            "Invalid grenade type / 道具类型无效",
        )
    tracking.validate(kind, filters)
    for key in ("player_id", "weapon", "place", "item"):
        val = filters.get(key, "")
        check(
            isinstance(val, str)
            and len(val) <= 64
            and val.strip() == val
            and (not val or val.isprintable()),
            "Invalid / 无效 " + key,
        )
    n = filters.get("round", 1)
    check(
        type(n) is int and n >= 1, "Round must be a positive integer / 回合必须是正整数"
    )
    minimum = -3600 if kind in ("purchases", "bomb") else 0
    low, high = filters.get("from_s", minimum), filters.get("to_s", 3600)
    check(
        number(low, minimum, 3600) and number(high, low, 3600),
        "Check time range / 检查起止秒数",
    )


def project(doc, data):
    validate(doc)
    check(doc["map"] in ("*", data["map"]), "Map mismatch / 地图不匹配 " + data["map"])
    kind, f = doc["dataset"], doc["filters"]
    names = data.get("roster", {})
    requested = NAME_FIELDS.keys() & set(doc["columns"])
    rows = []
    source = firsts.rows(doc, data) if kind == "firsts" else tracking.rows(doc, data)
    for row in source:
        if "round" in f and f["round"] != row["round"]:
            continue
        if not f.get("from_s", -math.inf) <= row["time_s"] <= f.get("to_s", math.inf):
            continue
        if f.get("side", "any") not in ("any", row["side"]):
            continue
        # Visits need the entire track to determine entry and exit. Those
        # rows are already segmented by this box in tracking.visits.
        if "box" in f and kind != "visits" and not tracking.region_of(row, f["box"]):
            continue
        if any(
            f.get(key) and f[key] != row.get(key)
            for key in ("player_id", "place", "action", "item", "payment_status")
        ):
            continue
        w = f.get("weapon", "").lower()
        if (
            w
            and w != (row["weapon"] or "").lower()
            and not (w == "fire" and kind == "grenades" and row["weapon"] in FIRE)
        ):
            continue
        full = dict(row, demo=data["demo"], map=data["map"])
        for name in requested:
            pid = row.get(NAME_FIELDS[name])
            full[name] = names.get(pid, pid)
        rows.append({col: full.get(col) for col in doc["columns"]})
    return rows


def text(value):
    # Only game labels and weapon names, never arbitrary user strings.
    if isinstance(value, str) and re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9 &_.()/'-]{0,63}", value
    ):
        return value
    return None


def alias(digest, value):
    if missing(value) or str(value) in ("", "0", "0.0"):
        return None
    return "P" + hashlib.sha256(f"{digest}:{value}".encode()).hexdigest()[:10].upper()


def read_roster(parser, digest):
    """Map demo-scoped aliases to in-game nicknames without retaining Steam IDs."""
    try:
        people = parser.parse_player_info().to_dict("records")
    except (ValueError, RuntimeError, KeyError, TypeError, AttributeError):
        return {}
    roster = {}
    for person in people:
        pid = alias(digest, person.get("steamid"))
        raw = person.get("name")
        if pid and isinstance(raw, str):
            nickname = "".join(c for c in raw if c.isprintable()).strip()[:96]
            if nickname:
                roster[pid] = nickname
    return roster


def val(raw, key):
    v = raw.get(key)
    return None if missing(v) else v


def point(raw, prefix=""):
    return [val(raw, prefix + axis) for axis in ("XYZ" if prefix else "xyz")]


def player(raw, prefix, digest, target=False):
    root = "victim_" if target else ""
    return {
        "victim_id" if target else "player_id": alias(
            digest, raw.get(prefix + "steamid")
        ),
        root + "side": {2: "T", 3: "CT"}.get(raw.get(prefix + "team_num")),
        root + "place": text(raw.get(prefix + "last_place_name")),
        **dict(zip((root + a for a in "xyz"), point(raw, prefix))),
    }


def live_round(rounds, tick):
    return next(
        (r for r in rounds if r["end"] is not None and r["start"] <= tick <= r["end"]),
        None,
    )


def base(r, tick, event_id):
    return {
        "round": r["round"],
        "event_id": event_id,
        "tick": tick,
        "time_s": (tick - r["start"]) / RATE,
    }


def combat(row, raw, digest, kind):
    row.update(player(raw, "user_", digest, True))
    a, b = row["side"], row["victim_side"]
    if not a or not b or not row["player_id"] or not row["victim_id"]:
        relation = None
    elif row["player_id"] == row["victim_id"]:
        relation = "self"
    else:
        relation = "ally" if a == b else "enemy"
    row.update(
        relation=relation,
        hitgroup=text(str(raw["hitgroup"]))
        if val(raw, "hitgroup") is not None
        else None,
    )
    p, q = point(raw, "attacker_"), point(raw, "user_")
    row["distance_units"] = None if None in p + q else math.dist(p, q)
    if kind == "kills":
        row.update(
            headshot=val(raw, "headshot"),
            through_smoke=val(raw, "thrusmoke"),
            noscope=val(raw, "noscope"),
            penetrations=val(raw, "penetrated"),
            assister_id=alias(digest, raw.get("assister_steamid")),
        )
    else:
        row.update(
            dmg_health=val(raw, "dmg_health"),
            dmg_armor=val(raw, "dmg_armor"),
            hp_after=val(raw, "health"),
            armor_after=val(raw, "armor"),
        )


def effects(rows, frames, data):
    """Associate within round, player and family. Never guess among overlapping launches."""
    starts, ends = defaultdict(list), defaultdict(list)
    rounds = {r["round"]: r for r in data["rounds"]}
    for name, family in {**START, **END}.items():
        for raw in frames.get(name, []):
            r = live_round(data["rounds"], raw["tick"])
            pid = alias(data["demo"], raw.get("user_steamid"))
            if r and pid and not raw.get("is_warmup_period"):
                key = (r["round"], pid, family)
                (starts if name in START else ends)[key].append(raw)
    groups = defaultdict(list)
    for row in rows:
        family = "fire" if row["weapon"] in FIRE else row["weapon"]
        groups[row["round"], row["player_id"], family].append(row)
        row["effect_status"] = "unmatched"
    for key, throws in groups.items():
        r = rounds[key[0]]
        limit = (10 if key[2] in ("smokegrenade", "decoy") else 3) * RATE
        candidates = [
            [e for e in starts[key] if 0 <= e["tick"] - row["tick"] <= limit]
            for row in throws
        ]
        for row, options in zip(throws, candidates):
            if not options:
                continue
            if (
                len(options) != 1
                or sum(options[0] in group for group in candidates) != 1
            ):
                row["effect_status"] = "ambiguous"
                continue
            e = options[0]
            row.update(
                effect_s=(e["tick"] - r["start"]) / RATE, effect_status="matched"
            )
            row.update(dict(zip(("effect_x", "effect_y", "effect_z"), point(e))))
            expiries = [
                x
                for x in ends[key]
                if x["tick"] >= e["tick"]
                and val(e, "entityid") is not None
                and val(x, "entityid") == e["entityid"]
            ]
            if len(expiries) == 1:
                tick = expiries[0]["tick"]
                row.update(
                    end_s=(tick - r["start"]) / RATE,
                    duration_s=(tick - e["tick"]) / RATE,
                )


def normalize(kind, frames, data):
    grenade = kind == "grenades"
    rows = []
    source = frames.get(INPUTS[kind][0], [])
    for raw in sorted(source, key=lambda x: x["tick"]):
        tick = int(raw["tick"])
        r = live_round(data["rounds"], tick)
        if not r or raw.get("is_warmup_period"):
            continue
        row = base(r, tick, f"{kind[0].upper()}{len(rows) + 1:05}")
        row.update(player(raw, "user_" if grenade else "attacker_", data["demo"]))
        row["weapon"] = text(raw.get("weapon"))
        if grenade:
            row["throw_source"] = raw.get("throw_source", "grenade_thrown")
        else:
            combat(row, raw, data["demo"], kind)
        rows.append(row)
    if grenade:
        effects(rows, frames, data)
    return rows


def projectile_starts(parser):
    """Ignore inventory entities. Keep the first tick of each continuous projectile."""
    df = parser.parse_grenades()
    if df.empty:
        return []
    fields = ["grenade_entity_id", "grenade_type", "steamid", "tick"]
    projectiles = df.loc[df["grenade_type"].isin(PROJECTILES), fields].copy()
    del df
    projectiles.sort_values(["grenade_entity_id", "tick"], inplace=True)
    gap = projectiles.groupby(fields[:-1], dropna=False)["tick"].diff()
    return projectiles[gap.isna() | (gap > 1)].to_dict("records")


def recover_throws(parser, data, frames, progress):
    """An attempted weapon_fire can be cancelled by death. Require a real spawn."""
    progress("projectiles")
    spawns = [
        s for s in projectile_starts(parser) if live_round(data["rounds"], s["tick"])
    ]
    if not spawns:
        return []
    fire = defaultdict(list)
    for raw in frames.get("weapon_fire", []):
        weapon = (text(raw.get("weapon")) or "").removeprefix("weapon_")
        owner = alias(data["demo"], raw.get("user_steamid"))
        r = live_round(data["rounds"], raw["tick"])
        if owner and r and weapon in FIRE and not raw.get("is_warmup_period"):
            fire[owner, r["round"]].append((raw["tick"], weapon))
    ticks = sorted({int(s["tick"]) for s in spawns})
    progress("releasePositions", len(ticks))
    players = parser.parse_ticks(PROPS, ticks=ticks)
    actors = {
        (alias(data["demo"], a.get("steamid")), a["tick"]): a
        for a in players.to_dict("records")
    }
    throws = []
    for s in spawns:
        owner = alias(data["demo"], s.get("steamid"))
        tick = int(s["tick"])
        weapon = PROJECTILES[s["grenade_type"]]
        if weapon == "fire":
            r = live_round(data["rounds"], tick)
            choices = [
                w for t, w in fire[owner, r["round"]] if 0 <= tick - t <= RATE // 2
            ]
            if len(choices) == 1:
                weapon = choices[0]
        actor = actors.get((owner, tick), {}) if owner else {}
        row = {
            "tick": tick,
            "weapon": weapon,
            "throw_source": "projectile",
            "user_steamid": s.get("steamid"),
        }
        row.update({"user_" + k: actor.get(k) for k in PROPS})
        throws.append(row)
    return throws


def extract(parser, data, kind, progress=silent):
    parsed = parser.parse_events(INPUTS[kind], player=PROPS, other=["is_warmup_period"])
    frames = {name: df.to_dict("records") for name, df in parsed}
    rows = normalize(kind, frames, data)
    if kind == "grenades" and not rows:
        frames["grenade_thrown"] = recover_throws(parser, data, frames, progress)
        rows = normalize(kind, frames, data)
    return rows


def synthetic(data, kind):
    """Small, invented timeline, including an unconfirmed ignition."""
    rows = []
    for r in data["rounds"]:
        n = r["round"]
        if kind == "grenades":
            items = [
                ("incgrenade", "CT", "Ramp", 4),
                ("molotov", "T", "Lobby", 7),
                ("flashbang", "T", "Outside", 9),
                ("smokegrenade", "T", "Silo", 12),
                ("hegrenade", "CT", "Garage", 16),
            ]
        else:
            kills = [e for e in data["deaths"] if r["start"] <= e[0] < r["end"]]
            items = [
                (
                    "ak47" if team == 2 else "m4a1",
                    "T" if team == 2 else "CT",
                    "Lobby" if team == 2 else "Ramp",
                    (tick - r["start"]) / RATE,
                )
                for tick, _, _, team in kills
            ]
        for i, (weapon, side, place, at) in enumerate(items):
            tick = (
                r["start"]
                + int(at * RATE)
                + (n * 4 if kind == "grenades" else -RATE if kind == "damage" else 0)
            )
            if tick >= r["end"]:
                continue
            row = base(r, tick, f"{kind[0].upper()}{len(rows) + 1:05}")
            row.update(
                weapon=weapon,
                side=side,
                player_id="P02" if side == "CT" else "P06",
                place=place,
                x=420 + n * 14,
                y=-620 + i * 140,
                z=-400,
            )
            if kind == "grenades":
                row["throw_source"] = "synthetic"
                if n == 3 and i == 1:
                    row["effect_status"] = "unmatched"
                else:
                    s = row["time_s"] + 1.25
                    row.update(
                        effect_s=s,
                        effect_x=600 + i * 45,
                        effect_y=-720 + n * 11,
                        effect_z=-400,
                        effect_status="matched",
                    )
                    duration = (
                        6
                        if weapon in FIRE
                        else 18
                        if weapon == "smokegrenade"
                        else None
                    )
                    if duration and s + duration <= (r["end"] - r["start"]) / RATE:
                        row.update(end_s=s + duration, duration_s=duration)
            else:
                # The two fictional locations need distinct positions in the event preview.
                ramp = (540 + n * 14, -550 + n * 8)
                lobby = (-380 + n * 12, -800 + n * 10)
                actor, target = (lobby, ramp) if side == "T" else (ramp, lobby)
                row.update(
                    x=actor[0],
                    y=actor[1],
                    player_id=f"P{kills[i][1]:02}",
                    victim_id=f"P{kills[i][2]:02}",
                    victim_side="CT" if side == "T" else "T",
                    victim_place="Ramp" if side == "T" else "Lobby",
                    victim_x=target[0],
                    victim_y=target[1],
                    victim_z=-400,
                    distance_units=math.dist(actor, target),
                    relation="enemy",
                    hitgroup="head" if i == 0 else "chest",
                )
                if kind == "kills":
                    row.update(
                        headshot=i == 0,
                        through_smoke=False,
                        penetrations=0,
                        noscope=False,
                    )
                else:
                    row.update(
                        dmg_health=68 if i == 0 else 32,
                        dmg_armor=5,
                        hp_after=32 if i == 0 else 68,
                        armor_after=80,
                    )
            rows.append(row)
    return rows
