"""Run with python -m cs2kit."""

import argparse
import json
import sys
import zlib
from pathlib import Path

from . import demos, exports


def main():
    parser = argparse.ArgumentParser(description="CS2 Toolkit · 离线工具")
    commands = parser.add_subparsers(dest="action", required=True)
    exports.register(commands)
    builder = commands.add_parser("builder", help="Demo 特征构建器 / feature builder")
    builder.add_argument("--port", type=int, default=18913)
    builder.add_argument("--no-browser", action="store_true")
    ui = commands.add_parser("economy", help="启动本地经济模拟器")
    ui.add_argument("--port", type=int, default=18913)
    ui.add_argument("--no-browser", action="store_true")
    demo = commands.add_parser("demo", help="按文件或目录导出录像事件")
    demo.add_argument("path", nargs="?", type=Path)
    demo.add_argument("--example", action="store_true", help="仅显示合成示例")
    demo.add_argument("--out", default=Path("exports"), type=Path)
    summary = commands.add_parser("summary", help="汇总已导出的事件、爆头和购买记录")
    summary.add_argument("path", nargs="?", type=Path)
    summary.add_argument("--example", action="store_true", help="汇总合成示例")
    args = parser.parse_args()
    if args.action == "features":
        try:
            return exports.run(args)
        except (ValueError, ImportError, OSError, RecursionError) as exc:
            parser.error(str(exc))
    if args.action in ("economy", "builder"):
        from .web import serve

        return serve(args.port, not args.no_browser, args.action == "builder")
    if args.example:
        if args.path:
            parser.error("--example 不能与录像路径混用")
        if args.action == "summary":
            print(json.dumps(demos.summarize(demos.example()), indent=2))
        else:
            for row in demos.example():
                print(json.dumps(row, ensure_ascii=False))
        return 0
    if args.action == "summary":
        if not args.path:
            parser.error("请提供导出文件、导出目录或 --example")
        paths = (
            sorted(args.path.rglob(f"*.{demos.FORMAT}.jsonl.gz"))
            if args.path.is_dir()
            else [args.path]
        )
        if not paths:
            parser.error("未找到导出文件")
        failed = False
        for path in paths:
            try:
                stats = demos.summarize(demos.rows(path))
                print(json.dumps({"file": path.name, **stats}, ensure_ascii=False))
            except (OSError, ValueError, EOFError, TypeError, zlib.error) as error:
                print(path.name, str(error), file=sys.stderr)
                failed = True
        return int(failed)
    if not args.path:
        parser.error("请提供 .dem 文件、目录或 --example")
    paths = [args.path]
    if args.path.is_dir():
        paths = sorted(
            f
            for f in args.path.rglob("*")
            if f.is_file() and f.suffix.lower() == ".dem"
        )
    if not paths:
        parser.error("未找到 .dem 文件")
    failed = 0
    for path in paths:
        try:
            target, count, existed = demos.export(path, args.out)
            print("复用" if existed else "已导出", target, count, "条事件")
        except Exception as exc:  # noqa: BLE001 - continue after a parser-specific error on one file
            print(path.name, str(exc), file=sys.stderr)
            failed += 1
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
