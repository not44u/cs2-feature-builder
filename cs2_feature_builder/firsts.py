"""First observed events, projected from the existing event cache without new ticks."""

from . import tracking

SOURCES = {
    "hurt": "damage",
    "enemy_hurt": "damage",
    "dealt": "damage",
    "death": "kills",
    "kill": "kills",
    "throw": "grenades",
    "fire_throw": "grenades",
    "plant": "bomb",
    "defuse": "bomb",
}
VICTIM = {"hurt", "enemy_hurt", "death"}
SUBJECT = ["player_id", "side", "place", "x", "y", "z"]
OTHER = ["other_id", "other_side", "other_place", "other_x", "other_y", "other_z"]
CONTEXT = {
    "damage": ["weapon", "dmg_health", "hp_after", "hitgroup", "relation", *OTHER],
    "kills": ["weapon", "headshot", "distance_units", *OTHER],
    "grenades": ["weapon", "throw_source"],
    "bomb": ["action", "site"],
}
BASE = ["demo", "map", "round", "event_id", "time_s", "tick", "event", *SUBJECT]


def fields(event):
    return BASE + CONTEXT[SOURCES[event]]


def defaults(event):
    source = SOURCES[event]
    extra = {
        "damage": [
            "dmg_health",
            "hp_after",
            "other_id",
            "other_place",
            "weapon",
            "relation",
        ],
        "kills": ["other_id", "other_place", "weapon", "headshot"],
        "grenades": ["weapon"],
        "bomb": ["site"],
    }
    return [
        "round",
        "time_s",
        "player_id",
        "side",
        "place",
        *extra[source],
        "x",
        "y",
        "z",
        "event_id",
        "event",
        "demo",
        "map",
    ]


def source_request(doc):
    if doc["dataset"] != "firsts":
        return doc
    return {"dataset": SOURCES[doc["filters"]["event"]], "filters": {}}


def qualifies(row, event):
    if event in ("enemy_hurt", "dealt", "kill", "death") and row.get("weapon") in (
        "fall",
        "world",
        "worldspawn",
        "planted_c4",
    ):
        return False
    if event in ("hurt", "enemy_hurt", "dealt"):
        if (row.get("dmg_health") or 0) <= 0:
            return False
        return event == "hurt" or row.get("relation") == "enemy"
    if event in ("kill", "death"):
        return row.get("relation") == "enemy"
    if event == "fire_throw":
        return row.get("weapon") in ("incgrenade", "molotov", "fire")
    if event == "throw":
        return True
    return row.get("action") == event


def rows(doc, data):
    """Choose first by identity before any display filters, keeping source tick order for ties."""
    f = doc["filters"]
    event = f["event"]
    source = source_request(doc)
    victim = event in VICTIM
    per_player = f.get("scope", "player") == "player"
    seen = set()
    for row in sorted(
        tracking.rows(source, data), key=lambda r: (r["round"], r["tick"])
    ):
        if row["time_s"] < 0 or not qualifies(row, event):
            continue
        pid = row.get("victim_id" if victim else "player_id")
        if per_player and not pid:
            continue
        key = (row["round"], pid if per_player else None)
        if key in seen:
            continue
        seen.add(key)
        result = dict(row, event=event)
        if source["dataset"] in ("damage", "kills"):
            for attr, other in zip(SUBJECT, OTHER):
                target = "victim_id" if attr == "player_id" else "victim_" + attr
                result[other] = row.get(attr if victim else target)
                if victim:
                    result[attr] = row.get(target)
        yield result
