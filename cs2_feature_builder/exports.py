"""Write one rectangular table per file, with optional in-game nicknames."""

import csv
import io
import json
import sys
from pathlib import Path

from . import events, firsts, tracking
from .features import TABLES, compute, example_template, sample_rows, synthetic
from .frames import CACHE, SUFFIX, source
from .recipe import check
from .recipe import validate as validate_rounds

FORMATS = {
    "csv": "text/csv",
    "parquet": "application/vnd.apache.parquet",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def validate(doc):
    if isinstance(doc, dict) and "dataset" in doc:
        return events.validate(doc)
    return validate_rounds(doc)


def tables(doc):
    if "dataset" in doc:
        return (doc["dataset"],)
    if all(f.get("period") == "match" for f in doc["fields"]):
        return ("summary",)
    return TABLES + (("summary",) if any("period" in f for f in doc["fields"]) else ())


def sample(doc):
    if "dataset" not in doc:
        return synthetic(doc)
    data = synthetic({"fields": []})
    request = firsts.source_request(doc)
    data["roster"] = {f"P{i:02}": f"Player {i:02}" for i in range(1, 11)}
    data["datasets"] = {
        tracking.key(request): sample_rows(
            data, request, doc["map"] if doc["map"] != "*" else "de_nuke"
        )
    }
    if doc["map"] != "*":
        data["map"] = doc["map"]
    return data


def results(doc, data):
    if "dataset" in doc:
        return {doc["dataset"]: events.project(doc, data)}
    return compute(doc, data)


def encode(rows, fmt, columns=None, *, column_types=None):
    check(
        (rows or columns) and fmt in FORMATS,
        "Empty table or invalid format / 空表或格式无效",
    )
    headers = columns or list(rows[0])
    if fmt == "csv":
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf, fieldnames=headers)
        writer.writeheader()
        name_columns = (
            {k for k, t in column_types.items() if t == "text"}
            if column_types
            else events.NAME_FIELDS.keys() & set(headers)
        )
        for row in rows:
            safe = row.copy() if name_columns else row
            for key in name_columns:
                value = row.get(key)
                if value and value.lstrip().startswith(
                    ("=", "+", "-", "@", "＝", "＋", "－", "＠")
                ):
                    safe[key] = "'" + value
            writer.writerow(safe)
        return buf.getvalue().encode("utf-8-sig")
    output = io.BytesIO()
    if fmt == "parquet":
        import pyarrow as pa
        import pyarrow.parquet as pq

        types = {
            "demo": pa.string(),
            "map": pa.string(),
            "round": pa.int64(),
            "field": pa.string(),
            "status": pa.string(),
            "winner": pa.string(),
        }
        if not columns and "period" in headers and "field" in headers:
            types.update(period=pa.string(), available_tick=pa.int64())
        if columns:
            mapping = {"text": pa.string(), "int": pa.int64(), "bool": pa.bool_()}
            mapping["float"] = pa.float64()
            types = {k: mapping[v] for k, v in (column_types or events.TYPES).items()}
        schema = pa.schema([(key, types.get(key, pa.float64())) for key in headers])
        pq.write_table(pa.Table.from_pylist(rows, schema=schema), output)
    else:
        import xlsxwriter

        check(len(rows) < 1048576, "Excel row limit / Excel 超出行数限制")
        with xlsxwriter.Workbook(
            output,
            {"in_memory": True, "strings_to_formulas": False, "strings_to_urls": False},
        ) as book:
            sheet = book.add_worksheet("CS2")
            sheet.freeze_panes(1, min(3, len(headers) - 1))
            sheet.write_row(
                0, 0, headers, book.add_format({"bold": True, "bg_color": "#CBF379"})
            )
            for i, row in enumerate(rows, 1):
                sheet.write_row(i, 0, [row[h] for h in headers])
            for i, name in enumerate(headers):
                sheet.set_column(i, i, max(15, len(name) + 3))
            if rows:
                sheet.autofilter(0, 0, len(rows), len(headers) - 1)
    return output.getvalue()


def load_template(path):
    if path is None:
        return example_template()
    check(path.stat().st_size <= 131072, "Template > 128 KiB / 模板过大")
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    validate(doc)
    return doc


def register(commands):
    p = commands.add_parser("features", help="逐回合特征 / round features")
    p.add_argument("paths", nargs="*", type=Path)
    p.add_argument("--example", action="store_true")
    p.add_argument("--template", type=Path)
    p.add_argument("--out", type=Path, default=Path("exports"))
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--format", choices=FORMATS, default="csv")
    p.add_argument("--dataset", choices=events.FIELDS)
    p.add_argument("--event", choices=firsts.SOURCES)
    p.add_argument("--scope", choices=("player", "round"))
    p.add_argument(
        "--columns", help="Comma-separated output columns / 英文逗号分隔列名"
    )
    for field in (
        "side",
        "player_id",
        "weapon",
        "place",
        "item",
        "action",
        "payment_status",
    ):
        p.add_argument("--" + field.replace("_", "-"))
    p.add_argument("--round", type=int)
    p.add_argument("--step-s", type=float)
    p.add_argument("--at-s", type=float)
    p.add_argument("--box", type=float, nargs=6)
    p.add_argument("--from-s", type=float)
    p.add_argument("--to-s", type=float)
    p.add_argument("--map")


def run(args):
    check(
        not (args.template and args.dataset),
        "Choose --template or --dataset / 模板和数据集二选一",
    )
    if args.dataset:
        doc = events.template(args.dataset, event=args.event or "hurt")
    elif args.template:
        doc = load_template(args.template)
    else:
        doc = example_template(args.map or "de_nuke")
    if args.map:
        doc["map"] = args.map
    check(
        not args.event or args.dataset == "firsts",
        "Use --event with --dataset firsts / 事件选项仅适用于首次事件数据集",
    )
    filters = {
        k: getattr(args, k)
        for k in (
            "round",
            "side",
            "player_id",
            "scope",
            "weapon",
            "place",
            "from_s",
            "to_s",
            "step_s",
            "at_s",
            "box",
            "item",
            "action",
            "payment_status",
        )
        if getattr(args, k) is not None
    }
    if filters or args.columns is not None:
        check("dataset" in doc, "Choose an event dataset / 请先选择事件数据集")
        doc["filters"].update(filters)
        if args.columns is not None:
            doc["columns"] = [s.strip() for s in args.columns.split(",")]
    validate(doc)
    check(
        bool(args.paths) != args.example, "Choose .dem / directory / cache OR --example"
    )
    files = [None] if args.example else []
    for path in args.paths:
        if path.is_dir():
            files.extend(
                sorted(
                    p
                    for p in path.rglob("*")
                    if p.is_file() and p.suffix.lower() == ".dem"
                )
            )
        else:
            files.append(path)
    check(files, f"Expected .dem or *{SUFFIX} / 未找到录像")
    batch = {k: [] for k in tables(doc)}
    seen = set()
    failed = False
    for path in files:
        try:
            if path is None:
                data, reads = sample(doc), {}
            else:
                data, reads = source(doc, path, cache=args.cache)
            if data["demo"] in seen:
                continue
            result = results(doc, data)
            seen.add(data["demo"])
            for table, rows in batch.items():
                rows.extend(result[table])
            first = next(iter(batch))
            print(data["demo"], len(result[first]), doc.get("dataset", "rounds"), reads)
        except BaseException as exc:
            if (
                not isinstance(exc, Exception)
                and type(exc).__name__ != "PanicException"
            ):
                raise
            print(path.name if path else "sample", str(exc), file=sys.stderr)
            failed = True
    if seen:
        args.out.mkdir(parents=True, exist_ok=True)
        for table, rows in batch.items():
            (args.out / f"{table}.{args.format}").write_bytes(
                encode(rows, args.format, doc.get("columns"))
            )
    return int(failed)
