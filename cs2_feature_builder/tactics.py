"""Full-demo spatial data for local review, independent of the table preview."""

from . import events, firsts
from .features import sample_rows, synthetic, trade
from .frames import RATE, trade_timeline
from .maps import PLACES
from .recipe import check

SOURCES = ("movement", "grenades", "damage", "kills")
POSITION = ("round", "time_s", "player_id", "side", "place", "x", "y", "z")
EVENT = (*POSITION, "weapon", "event_id")
TARGET = tuple("victim_" + key for key in ("id", "side", "place", "x", "y", "z"))


def validate(doc):
    expected = events.template("movement", nicknames=True)
    expected["map"] = doc.get("map")
    check(doc == expected, "Expected full movement template / 地图需要完整的移动轨迹")


def example(map_name):
    name = "de_nuke" if map_name == "*" else map_name
    data = synthetic({"map": name, "fields": []})
    data["roster"] = {f"P{i:02}": f"Player {i:02}" for i in range(1, 11)}
    data["datasets"] = {
        kind: sample_rows(data, {"dataset": kind, "filters": {}}, name)
        for kind in SOURCES
    }
    return data


def project(data, stats):
    tables = data["datasets"]
    rounds = [r for r in data["rounds"] if r["end"]]
    live = {r["round"]: r for r in rounds}

    def valid(row):
        r = live.get(row["round"])
        return r is not None and r["start"] <= row["tick"] <= r["end"]

    def selected(row, keys):
        return {k: row.get(k) for k in keys}

    def first(kind, event):
        seen = set()
        for row in sorted(tables[kind], key=lambda r: (r["round"], r["tick"])):
            n = row["round"]
            if n not in seen and valid(row) and firsts.qualifies(row, event):
                seen.add(n)
                yield selected(row, (*EVENT, *TARGET, "dmg_health"))

    openings = list(first("kills", "kill"))
    timeline = {"deaths": trade_timeline(tables["kills"])}
    for row in openings:
        r = live[row["round"]]
        value, when, _ = trade(timeline, r, {"window": 5})
        row["traded"] = value
        row["delay"] = (when - r["start"]) / RATE - row["time_s"] if value else None

    return {
        "id": data["demo"],
        "reads": stats,
        "tactical": {
            "map": data["map"],
            "focus": PLACES.get(data["map"], [None])[0],
            "roster": data.get("roster", {}),
            "rounds": {r["round"]: (r["end"] - r["start"]) / RATE for r in rounds},
            "incomplete": len(data["rounds"]) - len(rounds),
            "positions": [
                [row.get(k) for k in POSITION]
                for row in tables["movement"]
                if valid(row) and row["tick"] < live[row["round"]]["end"]
            ],
            "grenades": [
                selected(row, (*EVENT, *events.EFFECT))
                for row in tables["grenades"]
                if valid(row)
            ],
            "contact": list(first("damage", "enemy_hurt")),
            "opening": openings,
        },
    }
