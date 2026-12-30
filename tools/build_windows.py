"""Build an allowlisted, portable Windows directory and hash its ZIP."""

import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cs2_feature_builder import __version__
from cs2_feature_builder.maps import BASIC, COACH

ROUND_FILES = [
    "examples/" + filename for filename in (*BASIC.values(), *COACH.values())
]
DIST = ROOT / "dist" / f"v{__version__}"
NAME = f"CS2-Feature-Builder-v{__version__}-Windows-x64"
APP = DIST / "CS2-Feature-Builder"


def freeze():
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onedir",
            f"--distpath={DIST}",
            "--name=CS2-Feature-Builder",
            "--noupx",
            "--paths=.",
            "--hidden-import=pandas",
            "--hidden-import=polars",
            "--hidden-import=_polars_runtime_32",
            "--hidden-import=tqdm",
            "--hidden-import=pyarrow.parquet",
            "--add-data=cs2_feature_builder/*.html:cs2_feature_builder",
            "--add-data=cs2_feature_builder/*.css:cs2_feature_builder",
            "--add-data=cs2_feature_builder/*.js:cs2_feature_builder",
            *(f"--add-data={name}:examples" for name in ROUND_FILES),
            "tools/portable.py",
        ],
        cwd=ROOT,
        check=True,
    )


def notices():
    dest = APP / "licenses"
    dest.mkdir(exist_ok=True)
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", dest / "Python.txt")
    lines = []
    for pkg in (
        "demoparser2",
        "pyinstaller",
        "pandas",
        "numpy",
        "pyarrow",
        "polars",
        "polars-runtime-32",
        "tzdata",
        "tqdm",
        "colorama",
        "pytz",
        "python-dateutil",
        "six",
        "xlsxwriter",
        "packaging",
        "setuptools",
    ):
        dist = distribution(pkg)
        lines.append(f"{pkg} {dist.version}")
        if pkg == "demoparser2":
            continue
        docs = [
            f
            for f in dist.files
            if f.name.upper().startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE"))
            and ".dist-info/" in str(f)
        ]
        if not docs:
            raise RuntimeError(f"Missing notices for {pkg}")
        for i, f in enumerate(docs):
            shutil.copyfile(
                dist.locate_file(f),
                dest / f"{pkg}-{i}-{f.name.removesuffix('.txt')}.txt",
            )
    (dest / "versions.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def package():
    for filename in (
        "LICENSE",
        "THIRD_PARTY.md",
        "licenses/demoparser2.txt",
        "licenses/demoparser2-components.txt",
        *ROUND_FILES,
        "MAPS.md",
        "TACTICAL.md",
        "media/regions.png",
        "media/regions.zh-CN.png",
        "media/periods.png",
        "media/periods.zh-CN.png",
        "media/spots.png",
        "media/spots.zh-CN.png",
        "media/timing.png",
        "media/timing.zh-CN.png",
        "WORKSPACES.md",
        "media/workspaces.png",
        "media/workspaces.zh-CN.png",
        "media/dataset.png",
        "media/dataset.zh-CN.png",
        "media/tactical-report.png",
        "media/tactical-report.zh-CN.png",
        "locations.png",
        "locations.zh-CN.png",
        "firsts.png",
        "firsts.zh-CN.png",
        "examples/first-hurt.json",
        "formula.png",
        "formula.zh-CN.png",
        "FIELDS.zh-CN.md",
        "examples/fire.json",
        "examples/periods.json",
        "examples/loadouts.json",
        "examples/coach.json",
        "coach.png",
        "coach.zh-CN.png",
        "examples/visits.json",
        "PREVIEW.md",
        "progress.png",
        "progress.zh-CN.png",
        "visits.png",
        "visits.zh-CN.png",
        "README.md",
        "README.zh-CN.md",
        "README.en.md",
        "media/inferno-fire.gif",
        "media/inferno-fire.zh-CN.gif",
        "builder.png",
        "builder.zh-CN.png",
        "guide.png",
        "guide.zh-CN.png",
        "grenades.png",
        "grenades.zh-CN.png",
    ):
        target = APP / filename
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / filename, target)
    notices()
    (APP / "Start.cmd").write_text(
        '@echo off\ncd /d "%~dp0"\nCS2-Feature-Builder.exe\nif errorlevel 1 pause\n',
        encoding="ascii",
    )
    archive = DIST / (NAME + ".zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for file in sorted(APP.rglob("*")):
            if not file.is_file():
                continue
            relative = file.relative_to(APP)
            if relative.parts[:2] == ("_internal", "pyarrow") and file.suffix not in (
                ".pyd",
                ".dll",
            ):
                continue  # Omit SDK headers, build sources and upstream test datasets.
            if file.suffix.lower() in {
                ".dem",
                ".parquet",
                ".gz",
                ".csv",
                ".pkl",
                ".xlsx",
                ".log",
                ".db",
            }:
                raise RuntimeError(f"Unexpected data file {relative}")
            bundle.write(file, file.relative_to(DIST))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (DIST / "SHA256SUMS.txt").write_text(
        f"{digest}  {archive.name}\n", encoding="ascii"
    )
    print(archive.name, digest)


if __name__ == "__main__":
    if os.name != "nt" or sys.prefix == sys.base_prefix or os.getenv("PYTHONPATH"):
        raise SystemExit(
            "Use a clean Windows virtual environment with PYTHONPATH unset."
        )
    if "--zip-only" not in sys.argv:
        freeze()
    if "--freeze-only" not in sys.argv:
        package()
