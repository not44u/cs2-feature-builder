"""Run with python -m cs2_feature_builder."""

import argparse
import sys

from . import __version__, exports


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="CS2-Feature-Builder.exe"
        if getattr(sys, "frozen", False)
        else "python -m cs2_feature_builder",
        description="CS2 Feature Builder",
    )
    parser.add_argument(
        "--version", action="version", version=f"CS2 Feature Builder {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    builder = commands.add_parser("builder", help="特征构建器 / feature builder")
    builder.add_argument("--port", type=int, default=18913)
    builder.add_argument("--no-browser", action="store_true")
    exports.register(commands)
    if argv is None:
        argv = sys.argv[1:]
    args = parser.parse_args(argv or ["builder"])
    if args.command == "features":
        try:
            return exports.run(args)
        except (ValueError, ImportError, OSError, RecursionError) as exc:
            parser.error(str(exc))

    from .web import serve

    return serve(args.port, not args.no_browser)


if __name__ == "__main__":
    raise SystemExit(main())
