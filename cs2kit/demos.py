"""Convert local CS2 demos to compact, pseudonymized JSON Lines."""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import tempfile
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


def export(path, output, loader=read_demo):
    path, output = Path(path), Path(output)
    if path.suffix.lower() != ".dem" or not path.is_file():
        raise ValueError("expected a local .dem file")
    digest = sha256(path)
    output.mkdir(exist_ok=True, parents=True)
    target = output / f"{digest}.{FORMAT}.jsonl.gz"
    if target.is_file():
        try:
            with gzip.open(target, "rt", encoding="utf-8") as stream:
                meta = json.loads(next(stream))
                count = sum(1 for line in stream if json.loads(line)["event"] in EVENTS)
            if meta == {"format": FORMAT, "sha256": digest, "events": count} and count:
                return target, count, True
        except (OSError, EOFError, ValueError, StopIteration, KeyError, TypeError):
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
            "item_purchase": [{"tick": 60, "user_name": "Alpha", "weapon": "p250"}],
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
