"""Console entry point for the portable Windows build."""

import sys

from cs2kit.__main__ import main

if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.append("builder")
    raise SystemExit(main())
