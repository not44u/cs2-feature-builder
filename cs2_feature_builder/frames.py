"""Selective reads of local 64 Hz, competitive 5v5 CS2 demos."""

import gzip
import hashlib
import json
import math
import os
import re
import tempfile
import threading
import zlib
from collections import Counter
from pathlib import Path

from .recipe import check

RATE = 64
COACH_TEAM = "CCSPlayerController.m_iCoachingTeam"
VERSION = "frames-1-demoparser2-0.42.2-64hz"
SUFFIX = ".cs2cache.gz"
# Reuse an existing v1 snapshot cache without moving or duplicating match data.
_previous = Path.home() / ".cs2kit" / "cache"
CACHE = Path(
    os.environ.get("CS2FB_CACHE")
    or os.environ.get("CS2KIT_CACHE")
    or (
        _previous
        if _previous.is_dir()
        else Path.home() / ".cs2-feature-builder" / "cache"
    )
)
LOCK = threading.Lock()
NEED_SOURCE = "Missing or outdated cache. Select the original .dem / 缓存缺失、过期或不完整，请重新选择原始 .dem"
BASE = [
    "team_num",
    "is_alive",
    "last_place_name",
    "X",
    "Y",
    "Z",
    "current_equip_value",
    "health",
    "armor_value",
    "balance",
    "has_helmet",
    "has_defuser",
    "total_rounds_played",
]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def missing(value):
    return value is None or (isinstance(value, float) and not math.isfinite(value))


class NeedsDemo(ValueError):
    pass


def rounds(events):
    """Only retain the last attempt at each live round, rolling back restarts."""
    attempts = {}
    for row in sorted(events.get("round_freeze_end", []), key=lambda r: r["tick"]):
        played = row.get("total_rounds_played")
        if row.get("is_warmup_period") is not False or missing(played) or played < 0:
            continue
        n = int(played) + 1
        attempts = {k: v for k, v in attempts.items() if k < n}
        attempts[n] = int(row["tick"])
    ends = sorted(events.get("round_end", []), key=lambda r: r["tick"])
    starts = sorted(int(r["tick"]) for r in events.get("round_start", []))
    result = []
    pairs = list(attempts.items())
    for i, (n, start) in enumerate(pairs):
        limit = pairs[i + 1][1] if i + 1 < len(pairs) else math.inf
        limit = min(limit, next((s for s in starts if s > start), math.inf))
        end = next(
            (
                r
                for r in ends
                if start < r["tick"] < limit
                and r.get("is_warmup_period") is False
                and r.get("total_rounds_played") == n
            ),
            None,
        )
        result.append(
            {
                "round": n,
                "start": start,
                "end": int(end["tick"]) if end else None,
                "winner": end["winner"]
                if end and end.get("winner") in ("CT", "T")
                else None,
            }
        )
    check(result, "No live rounds / 未找到正式回合")
    return result


def anonymize_deaths(rows):
    ids = {}

    def alias(value):
        if missing(value) or str(value) in ("0", "0.0", ""):
            return None
        return ids.setdefault(str(value), len(ids) + 1)

    events = []
    for row in sorted(rows, key=lambda r: r["tick"]):
        if row.get("is_warmup_period"):
            continue
        a, b = row.get("attacker_team_num"), row.get("user_team_num")
        if a == b and a in (2, 3):
            continue
        if row.get("weapon") in ("world", "worldspawn", "fall", "planted_c4"):
            continue
        attacker = alias(row.get("attacker_steamid"))
        victim = alias(row.get("user_steamid"))
        if a not in (2, 3) or b not in (2, 3) or not attacker or not victim:
            events.append([int(row["tick"]), None, None, None])
        else:
            events.append([int(row["tick"]), attacker, victim, int(a)])
    return events


def trade_timeline(kills):
    """Reuse a cached detail table without another demo pass or real identities."""
    teams = {"CT": 3, "T": 2}
    return anonymize_deaths(
        {
            "tick": row["tick"],
            "attacker_team_num": teams.get(row.get("side")),
            "user_team_num": teams.get(row.get("victim_side")),
            "attacker_steamid": row.get("player_id"),
            "user_steamid": row.get("victim_id"),
            "weapon": row.get("weapon"),
        }
        for row in kills
    )


def parser_for(path):
    try:
        from demoparser2 import DemoParser
    except ImportError as exc:
        raise RuntimeError("Install / 请安装 requirements-demo.txt") from exc
    return DemoParser(str(path.resolve()))


def timeline(parser):
    name = parser.parse_header().get("map_name", "").lower()
    check(re.fullmatch(r"[a-z0-9_]{1,64}", name), "Unsupported map / 不支持的地图名称")
    events = parser.parse_events(
        ["round_start", "round_freeze_end", "round_end"],
        other=["total_rounds_played", "is_warmup_period"],
    )
    return {
        "map": name,
        "rounds": rounds({k: df.to_dict("records") for k, df in events}),
        "frames": {},
    }


def target(r, f):
    return r["start"] + round(f["at"] * RATE)


def legacy_lineups(data):
    """Only re-read oversized sides cached before coaches were distinguished."""
    keys = [
        tick
        for tick, people in data.get("frames", {}).items()
        if any(n > 5 for n in Counter(p.get("team_num") for p in people).values())
    ]
    for key, rows in data.get("datasets", {}).items():
        if key.startswith("loadouts-"):
            counts = Counter((r["round"], r["side"]) for r in rows)
            if any(n > 5 for n in counts.values()):
                keys.append(key)
    return keys


def needed(data, doc):
    from .coach import dynamic_ticks

    ticks = set()
    for f in doc["fields"]:
        if f["kind"] == "snapshot":
            ticks.update(
                target(r, f)
                for r in data["rounds"]
                if r["end"] and target(r, f) < r["end"]
            )
    deaths = "deaths" not in data and any(f["kind"] == "trade" for f in doc["fields"])
    stale = set(data.get("lineup_refresh", ()))
    missing_ticks = {
        t for t in ticks if str(t) not in data["frames"] or str(t) in stale
    }
    for tick, needs_ids in dynamic_ticks(data, doc):
        players = data["frames"].get(str(tick))
        if (
            players is None
            or str(tick) in stale
            or (needs_ids and any("player_id" not in p for p in players))
        ):
            missing_ticks.add(tick)
    return sorted(missing_ticks), deaths


def silent(stage, count=None):
    """CLI callers don't need live progress."""


def demo_places(parser):
    """Keep distinct game labels only. A location can occur between requested snapshots."""
    column = parser.parse_ticks(["last_place_name"])["last_place_name"]
    return sorted(
        {
            s
            for s in column.dropna().unique()
            if isinstance(s, str)
            and 0 < len(s) <= 64
            and s == s.strip()
            and s.isprintable()
        }
    )


def extend(data, parser, ticks, deaths, progress=silent):
    from .events import alias

    if ticks:  # demoparser2 treats an empty list as ALL ticks.
        progress("snapshots", len(ticks))
        rows = parser.parse_ticks(
            BASE + ["inventory", COACH_TEAM], ticks=ticks
        ).to_dict("records")
        frames = {str(t): [] for t in ticks}
        for row in rows:
            # A coach may have the same team_num as the five competitors.
            # Dead competitors still belong to the lineup.
            if row.get(COACH_TEAM) in (2, 3):
                continue
            key = str(row["tick"])
            if key not in frames or row.get("team_num") not in (2, 3):
                continue
            p = {k: None if missing(row.get(k)) else row[k] for k in BASE}
            p["player_id"] = alias(data["demo"], row.get("steamid"))
            items = row.get("inventory")
            p["inventory"] = None if missing(items) else list(items)
            frames[key].append(p)
        data["frames"].update(frames)
        data["lineup_refresh"] = sorted(
            set(data.get("lineup_refresh", ())) - frames.keys()
        )
    if deaths:
        progress("trades")
        df = parser.parse_event(
            "player_death", player=["team_num"], other=["is_warmup_period"]
        )
        data["deaths"] = anonymize_deaths(df.to_dict("records"))


def save(path, data):
    # Never serialize a display roster, even when saving a previous preview result.
    data = {key: value for key, value in data.items() if key != "roster"}
    raw = json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        with gzip.open(stage, "wb") as stream:
            stream.write(hashlib.sha256(raw).hexdigest().encode() + b"\n" + raw)
        os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)


def read(path, digest):
    try:
        with gzip.open(path, "rb") as stream:
            checksum, raw = stream.readline(66), stream.read()
        if checksum == hashlib.sha256(raw).hexdigest().encode() + b"\n":
            data = json.loads(raw)
            if data["version"] == VERSION and data["demo"] == digest:
                return data
    except (OSError, ValueError, EOFError, KeyError, TypeError, zlib.error):
        pass
    return None


def source(
    doc,
    path=None,
    digest=None,
    cache=CACHE,
    factory=parser_for,
    progress=silent,
    rosters=None,
    index_places=False,
    tactical=False,
    extra_sources=(),
    display_names=False,
):
    if path is not None:
        path = Path(path)
        if path.name.endswith(SUFFIX):
            digest, cache, path = path.name.removesuffix(SUFFIX), path.parent, None
        else:
            check(path.suffix.lower() == ".dem" and path.is_file(), NEED_SOURCE)
            progress("fingerprint")
            digest = sha256(path)
    check(isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest), NEED_SOURCE)
    file = cache / (digest + SUFFIX)
    if LOCK.locked():
        progress("waiting")
    with LOCK:
        progress("cache")
        data = read(file, digest)
        parser = None
        if data is None:
            if path is None:
                raise NeedsDemo(NEED_SOURCE)
            progress("timeline")
            parser = factory(path)
            data = dict(timeline(parser), demo=digest, version=VERSION)
        check(
            doc["map"] in ("*", data["map"]), "Map mismatch / 地图不匹配 " + data["map"]
        )
        from . import coach, firsts, tracking
        from .events import NAME_FIELDS, extract, read_roster

        if "lineup_refresh" not in data:
            data["lineup_refresh"] = legacy_lineups(data)
        kind = doc.get("dataset")
        if tactical:
            from .tactics import SOURCES

            check(kind == "movement", "Invalid map request / 地图参数无效")
            requests = [{"dataset": name} for name in SOURCES]
        elif kind:
            requests = [firsts.source_request(doc)]
        else:
            requests = [
                {"dataset": source}
                for source in sorted(set(coach.dependencies(doc)) | set(extra_sources))
            ]
        changed = False
        for request in requests:
            source_kind = request["dataset"]
            tables = data.setdefault("datasets", {})
            key = tracking.key(request)
            # Older versions cached an empty table when grenade_thrown was absent.
            stale = (
                source_kind == "grenades"
                and tables.get(key) == []
                and not data.get("projectiles_checked")
            )
            fresh = key not in tables or stale or key in data["lineup_refresh"]
            if fresh:
                if path is None:
                    raise NeedsDemo(NEED_SOURCE)
                progress(
                    "extracting" if kind and not tactical else "coach_" + source_kind
                )
                parser = parser or factory(path)
                tables[key] = (
                    tracking.extract(parser, data, request, progress=progress)
                    if source_kind in tracking.FIELDS
                    else extract(parser, data, source_kind, progress=progress)
                )
                if source_kind == "grenades":
                    data["projectiles_checked"] = True
                if key in data["lineup_refresh"]:
                    data["lineup_refresh"].remove(key)
            elif source_kind == "grenades":
                for row in tables[key]:
                    row.setdefault("throw_source", "grenade_thrown")
            changed |= fresh
        if kind:
            stats = {"ticks": 0, "fresh": changed}
            names = None
            needs_names = not NAME_FIELDS.keys().isdisjoint(doc["columns"])
            if rosters is not None or needs_names:
                names = rosters.get(digest) if rosters is not None else None
                if names is None:
                    if path is None:
                        if needs_names:
                            raise NeedsDemo(
                                "Choose the demo to read player names / 请重新选择原始录像读取队员昵称"
                            )
                    else:
                        progress("roster")
                        names = read_roster(parser or factory(path), digest)
        else:
            ticks, deaths = needed(data, doc)
            if deaths and "kills" in data.get("datasets", {}):
                data["deaths"] = trade_timeline(data["datasets"]["kills"])
                deaths = False
            need_places = index_places and "place_names" not in data
            if ticks or deaths or need_places:
                if path is None:
                    raise NeedsDemo(NEED_SOURCE)
                parser = parser or factory(path)
                extend(data, parser, ticks, deaths, progress)
                if need_places:
                    progress("indexPlaces")
                    data["place_names"] = demo_places(parser)
            changed |= bool(parser or ticks or deaths)
            stats = {"ticks": len(ticks), "deaths": deaths}
            if display_names:
                names = rosters.get(digest) if rosters is not None else None
                if names is None:
                    if path is None:
                        raise NeedsDemo(NEED_SOURCE)
                    progress("roster")
                    names = read_roster(parser or factory(path), digest)
        if changed:
            progress("verify")
            check(sha256(path) == digest, "Demo changed / 文件在解析期间已更改")
            progress("saving")
            save(file, data)
        # Nicknames only live in the current server process and selected exports.
        if (kind or display_names) and names is not None:
            if rosters is not None:
                rosters[digest] = names
            data["roster"] = names
        return data, stats
