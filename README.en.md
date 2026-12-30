# CS2 Feature Builder · Command reference

[English guide](README.md) · [Windows v1.3](https://github.com/not44u/cs2-feature-builder/releases/download/v1.3/CS2-Feature-Builder-v1.3-Windows-x64.zip) · [简体中文](README.zh-CN.md) · [Nuke template](examples/nuke.json) · [Inferno template](examples/inferno.json) · [General template](examples/general.json)

Run these commands from the project root. The portable build accepts the same arguments after `CS2-Feature-Builder.exe`. With no arguments, it opens the local editor. Press Ctrl+C to stop the server.

| Task | Command |
| --- | --- |
| Launch the editor | `python -m cs2_feature_builder` |
| Set the port and open the browser manually | `python -m cs2_feature_builder builder --port 18914 --no-browser` |
| Try the synthetic dataset | `python -m cs2_feature_builder features --example --out sample-output` |
| Install dependencies for real demos and binary formats | `python -m pip install -r requirements-demo.txt` |
| Export a folder recursively | `python -m cs2_feature_builder features ./matches --template examples/nuke.json --format parquet --out tables` |
| Export one demo to Excel | `python -m cs2_feature_builder features match.dem --map "*" --format xlsx --out sheets` |
| Reuse a cached demo | `python -m cs2_feature_builder features <sha256>.cs2cache.gz --template examples/nuke.json --out tables` |
| Show the installed version | `python -m cs2_feature_builder --version` |

Replace `<sha256>.cs2cache.gz` with the actual path of a trusted cache. The default Nuke example uses snapshots at freeze end and 20 seconds later, plus opening-kill trades. If a time or event is missing, supply the original demo. For detail rows use `--dataset` with `firsts`, `grenades`, `kills`, `damage`, `movement`, `visits`, `bomb`, `loadouts` or `purchases`. Each supports a subset of the available filters. Filter using `--map`, `--side`, `--player-id`, `--weapon`, `--place`, `--from-s` and `--to-s`. Use `--columns` to pick a comma-separated list. Each round-mode run writes the four [round tables](README.md#rules-and-timing) and replaces matching filenames. Full-period rules add `summary`, which is the only table when all fields target the full match. Try `python -m cs2_feature_builder features --example --template examples/periods.json --out periods`.

## Batch exports

Run with `--example` for six fictional rounds or supply one or more files and directories. Directories are searched recursively for `.dem` files. Use a separate output directory per query. Each successful batch replaces files of the same name. A failed input leaves a nonzero exit code even when the remaining files produced output. Identical demos are deduplicated by content. Use `--template` or `--dataset` separately.

```sh
python -m cs2_feature_builder features --example --dataset grenades --map de_inferno --weapon fire --from-s 5 --to-s 10 --columns "round,time_s,player_id,weapon,place,event_id,x,y,z,effect_status" --out fire
python -m cs2_feature_builder features ./matches --template examples/general.json --format parquet --out mixed
python -m cs2_feature_builder features ./matches --dataset kills --weapon ak47 --format parquet --out rifle
python -m cs2_feature_builder features ./matches --dataset damage --place Ramp --map de_nuke --format xlsx --out ramp
```

From the unzipped Windows directory you can run the same command using PowerShell.

```powershell
.\CS2-Feature-Builder.exe features .\matches --dataset firsts --event enemy_hurt --format csv --out .\first-hits
```

## First events

Use `--dataset firsts` to return the first recorded event for each player in each round. Add `--scope round` for the first across the whole round. The default event is `hurt` for positive HP damage from any source. Other choices are `enemy_hurt`, `dealt`, `death`, `kill`, `throw`, `fire_throw`, `plant` and `defuse`.

```sh
python -m cs2_feature_builder features --example --dataset firsts --event hurt --out first-hits
python -m cs2_feature_builder features --example --dataset firsts --event kill --scope round --out opening-kills
```

The CLI defaults to demo-specific IDs. The [UI example](examples/first-hurt.json) requests nicknames, which need the original demo or a roster already loaded in memory. The subject of `hurt`, `enemy_hurt` and `death` is the victim. The subject of other events is the acting player. Time, side and player filters apply after first-event selection. The table uses the underlying damage, kill, throw or bomb cache.

## Round features and maps

The editor groups exact labels by area. In JSON and the CLI, use only the selected game label. For example, `--place Garage` selects Garage alone. The [map index](MAPS.md) lists 18 round templates. For a basic preset use `--map de_dust2`. To switch to the Dust2 coach rules use `--template examples/coach-dust2.json`. Changing only `--map` on a supplied template leaves the original places intact.

Try [the Inferno coach template](examples/coach.json) on synthetic rounds. Replace `--example` with a local demo to analyze a match.

```sh
python -m cs2_feature_builder features --example --template examples/coach.json --out coach
```

The web builder reads the map from the demo header. The CLI uses the Nuke example by default. Pass `--map de_inferno` for the Inferno preset or `--map "*"` for general fields. An explicit `--template` always supplies the columns, even with a map override.

```sh
python -m cs2_feature_builder features --example --map de_inferno --out inferno
```

## Movement, visits, bomb, loadouts and purchases

All detail tables support `--round` with a positive round number. Use the following commands with `--example` or replace that switch with a demo path. The [walkthrough](PREVIEW.md#try-it-in-english) explains observation limits.

```sh
python -m cs2_feature_builder features --example --dataset movement --step-s 0.25 --round 1 --to-s 20
python -m cs2_feature_builder features --example --template examples/visits.json
python -m cs2_feature_builder features --example --dataset visits --box 450 700 -600 -300 -500 -300 --side CT --out box
python -m cs2_feature_builder features --example --dataset bomb --action pickup --from-s -20
python -m cs2_feature_builder features --example --dataset loadouts --at-s 0
python -m cs2_feature_builder features --example --dataset purchases --item Flashbang --payment-status matched
```

Bomb actions are `pickup`, `drop`, `plant_start`, `plant_abort`, `plant`, `defuse_start`, `defuse_abort`, `defuse` and `explode`. Payment status can be `matched`, `no_debit`, `shared_tick`, `other` or `unknown`.

The CLI still uses pseudonyms by default. Request `player_name`, `victim_name`, `other_name` or `assister_name` where available in `--columns`. Use the original demo for these columns. Missing names fall back to the demo-specific ID. CSV exports escape nicknames starting with spreadsheet formula markers.

## Build the Windows package

In a fresh Windows x64 Python 3.10 environment with `PYTHONPATH` unset, run the following from the repository root.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-windows.txt
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tools/build_windows.py
```

The script rebuilds `dist/v1.3/CS2-Feature-Builder`, writes the portable ZIP and creates `dist/v1.3/SHA256SUMS.txt`. Extract the ZIP before launching. For the optional browser test, install Playwright and Microsoft Edge in a separate test environment and run each of the seven browser checks from the repository root.

```powershell
foreach ($suite in 'smoke','progress','tactics','studio','radar','periods','spots') {
    python -m "tests.browser_$suite"
    if ($LASTEXITCODE -ne 0) { throw "Browser test failed in $suite" }
}
```
