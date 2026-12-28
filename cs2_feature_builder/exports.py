"""Write one rectangular table per file. No player names or source paths."""

import csv
import io
import json
import sys
from pathlib import Path

from .features import TABLES, compute, example_template, synthetic
from .frames import CACHE, SUFFIX, source
from .recipe import check, validate

FORMATS = {
    "csv": "text/csv",
    "parquet": "application/vnd.apache.parquet",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def encode(rows, fmt):
    check(rows and fmt in FORMATS, "Empty table or invalid format / 空表或格式无效")
    headers = list(rows[0])
    if fmt == "csv":
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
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
            sheet.freeze_panes(1, 3)
            sheet.write_row(
                0, 0, headers, book.add_format({"bold": True, "bg_color": "#CBF379"})
            )
            for i, row in enumerate(rows, 1):
                sheet.write_row(i, 0, [row[h] for h in headers])
            for i, name in enumerate(headers):
                sheet.set_column(i, i, max(15, len(name) + 3))
            sheet.autofilter(0, 0, len(rows), len(headers) - 1)
    return output.getvalue()


def load_template(path):
    if path is None:
        return example_template()
    check(path.stat().st_size <= 32768, "Template > 32 KiB / 模板过大")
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


def run(args):
    doc = load_template(args.template)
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
    batch = {k: [] for k in TABLES}
    seen = set()
    failed = False
    for path in files:
        try:
            if path is None:
                data, reads = synthetic(doc), {}
            else:
                data, reads = source(doc, path, cache=args.cache)
            if data["demo"] in seen:
                continue
            result = compute(doc, data)
            seen.add(data["demo"])
            for table in TABLES:
                batch[table].extend(result[table])
            print(data["demo"], len(result["features"]), "rounds", reads)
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
            (args.out / f"{table}.{args.format}").write_bytes(encode(rows, args.format))
    return int(failed)
