"""Run with python -m cs2kit."""

import argparse
import json
import sys
from pathlib import Path

from . import demos


def main():
    parser = argparse.ArgumentParser(description="CS2 Toolkit · 离线工具")
    commands = parser.add_subparsers(dest="action", required=True)
    ui = commands.add_parser("economy", help="启动本地经济模拟器")
    ui.add_argument("--port", type=int, default=18913)
    ui.add_argument("--no-browser", action="store_true")
    demo = commands.add_parser("demo", help="按文件或目录导出录像事件")
    demo.add_argument("path", nargs="?", type=Path)
    demo.add_argument("--example", action="store_true", help="仅显示合成示例")
    demo.add_argument("--out", default=Path("exports"), type=Path)
    args = parser.parse_args()
    if args.action == "economy":
        from .web import serve

        return serve(args.port, not args.no_browser)
    if args.example:
        if args.path:
            parser.error("--example 不能与录像路径混用")
        for row in demos.example():
            print(json.dumps(row, ensure_ascii=False))
        return 0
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
