"""Convert local CS2 demos to compact, pseudonymized JSON Lines."""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import tempfile
import zlib
from pathlib import Path

EVENTS = {
    "round_freeze_end": (),
    "item_purchase": ("user", "weapon", "cost", "was_sold"),
    "player_death": ("attacker", "user", "weapon", "headshot"),
    "round_end": ("winner", "reason"),
}
FORMAT = "cs2kit-v1"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_demo(path):
    try:
        from demoparser2 import DemoParser
    except ImportError as exc:
        raise RuntimeError("请先安装 requirements-demo.txt 中的可选依赖") from exc
    parser = DemoParser(str(path.resolve()))
    return {name: parser.parse_event(name).to_dict(orient="records") for name in EVENTS}


def missing(value):
    return value is None or (isinstance(value, float) and not math.isfinite(value))


def normalize(frames):
    """Use only allowlisted event fields, with identifiers scoped to this file."""
    aliases = {}
    events = []
    for name, fields in EVENTS.items():
        for source in frames.get(name, []):
            tick = int(source["tick"])
            if tick < 0:
                raise ValueError("invalid tick")
            row = {"tick": tick, "event": name}
            if name == "item_purchase":
                source = dict(source)
                for key, alt in (
                    ("user_steamid", "steamid"),
                    ("user_name", "name"),
                    ("weapon", "item_name"),
                ):
                    if key not in source:
                        source[key] = source.get(alt)
            for field in fields:
                if field in ("user", "attacker"):
                    uid = source.get(field + "_steamid")
                    if missing(uid) or str(uid) in ("0", "0.0", ""):
                        uid = source.get(field + "_name")
                    if not missing(uid) and uid:
                        key = str(uid).removesuffix(".0")
                        row[field] = aliases.setdefault(key, f"P{len(aliases) + 1:02}")
                    continue
                value = source.get(field)
                if missing(value):
                    continue
                if field in ("headshot", "was_sold"):
                    row[field] = bool(value)
                elif isinstance(value, (int, float)):
                    row[field] = value
                elif re.fullmatch(r"[a-zA-Z0-9 &_./-]{1,60}", str(value)):
                    row[field] = str(value)
            events.append(row)
    if not events:
        raise ValueError("no supported events found")
    events.sort(key=lambda row: row["tick"])
    return events


def rows(path, digest=None):
    """Stream a single export, checking its header and event count."""
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        meta = json.loads(stream.readline())
        if (
            not isinstance(meta, dict)
            or meta.get("format") != FORMAT
            or not re.fullmatch(r"[a-f0-9]{64}", str(meta.get("sha256", "")))
            or (digest is not None and meta["sha256"] != digest)
            or type(meta.get("events")) is not int
            or meta["events"] <= 0
        ):
            raise ValueError("导出文件头无效")
        count = 0
        previous = -1
        for line in stream:
            row = json.loads(line)
            if (
                not isinstance(row, dict)
                or row.get("event") not in EVENTS
                or type(row.get("tick")) is not int
                or row["tick"] < 0
                or row["tick"] < previous
            ):
                raise ValueError("事件或 tick 顺序无效")
            previous = row["tick"]
            count += 1
            yield row
        if count != meta["events"]:
            raise ValueError("事件数与文件头不一致")


def summarize(events):
    counts = dict.fromkeys(EVENTS, 0)
    buys = {"kept_count": 0, "kept_cost": 0, "sold_count": 0, "unknown_count": 0}
    headshots = 0
    for row in events:
        kind = row.get("event")
        if kind not in counts:
            raise ValueError("未知事件类型")
        counts[kind] += 1
        if kind == "player_death" and row.get("headshot") is True:
            headshots += 1
        if kind != "item_purchase":
            continue
        cost = row.get("cost")
        if row.get("was_sold") is True:
            buys["sold_count"] += 1
        elif (
            row.get("was_sold") is False
            and type(cost) in (float, int)
            and 0 <= cost < math.inf
        ):
            buys["kept_count"] += 1
            buys["kept_cost"] += cost
        else:
            buys["unknown_count"] += 1
    return {"events": counts, "headshots": headshots, "purchases": buys}


def export(path, output, loader=read_demo):
    path, output = Path(path), Path(output)
    if path.suffix.lower() != ".dem" or not path.is_file():
        raise ValueError("expected a local .dem file")
    digest = sha256(path)
    output.mkdir(exist_ok=True, parents=True)
    target = output / f"{digest}.{FORMAT}.jsonl.gz"
    if target.is_file():
        try:
            return target, sum(1 for _ in rows(target, digest)), True
        except (OSError, EOFError, ValueError, TypeError, zlib.error):
            pass
    events = normalize(loader(path))
    if sha256(path) != digest:
        raise ValueError("demo changed while parsing")
    meta = {"format": FORMAT, "sha256": digest, "events": len(events)}
    with tempfile.NamedTemporaryFile(dir=output, delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        with gzip.open(stage, "wt", encoding="utf-8") as stream:
            for row in (meta, *events):
                stream.write(
                    json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n"
                )
        os.replace(stage, target)
    finally:
        stage.unlink(missing_ok=True)
    return target, len(events), False


def example():
    return normalize(
        {
            "round_freeze_end": [{"tick": 100}],
            "item_purchase": [
                {
                    "tick": 60,
                    "user_name": "Alpha",
                    "weapon": "p250",
                    "cost": 300,
                    "was_sold": False,
                }
            ],
            "player_death": [
                {
                    "tick": 157,
                    "user_name": "Beta",
                    "attacker_name": "Alpha",
                    "weapon": "p250",
                    "headshot": True,
                }
            ],
            "round_end": [{"tick": 220, "winner": "CT", "reason": 8}],
        }
    )
