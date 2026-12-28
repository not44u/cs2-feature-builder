# CS2 Feature Builder · Command reference

[English guide](README.md) · [简体中文](README.zh-CN.md) · [Nuke template](examples/nuke.json)

Run these commands from the project root. The portable build accepts the same arguments after `CS2-Feature-Builder.exe`. With no arguments, it opens the local editor. Press Ctrl+C to stop the server.

| Task | Command |
| --- | --- |
| Launch the editor | `python -m cs2_feature_builder` |
| Set the port and open the browser manually | `python -m cs2_feature_builder builder --port 18914 --no-browser` |
| Try the synthetic dataset | `python -m cs2_feature_builder features --example --out sample-output` |
| Install dependencies for real demos and binary formats | `python -m pip install -r requirements-demo.txt` |
| Export a folder recursively | `python -m cs2_feature_builder features ./matches --template examples/nuke.json --format parquet --out tables` |
| Export one demo to Excel | `python -m cs2_feature_builder features match.dem --format xlsx --out sheets` |
| Reuse a cached demo | `python -m cs2_feature_builder features <sha256>.cs2cache.gz --template examples/nuke.json --out tables` |
| Show the installed version | `python -m cs2_feature_builder --version` |

Replace `<sha256>.cs2cache.gz` with the actual path of a trusted cache. The default Nuke example uses snapshots at freeze end and 20 seconds later, plus opening-kill trades. If a time or event is missing, supply the original demo. Event datasets use `--dataset grenades`, `kills` or `damage`. Filter using `--map`, `--side`, `--player-id`, `--weapon`, `--place`, `--from-s` and `--to-s`. Use `--columns` to pick a comma-separated list. Each round-mode run writes the four [round tables](README.md#rules-and-timing) and replaces matching filenames.

## Build the Windows package

In a fresh Windows x64 Python 3.10 environment with `PYTHONPATH` unset, run the following from the repository root.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-windows.txt
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tools/build_windows.py
```

The script rebuilds `dist/CS2-Feature-Builder`, writes the portable ZIP and creates `dist/SHA256SUMS.txt`. Extract the ZIP before launching. For the optional browser test, install Playwright and Microsoft Edge in a separate test environment and run `python -m tests.browser_smoke` from the repository root.
