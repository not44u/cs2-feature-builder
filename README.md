# CS2 Toolkit

[简体中文](README.zh-CN.md) · [Windows x64 ZIP](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/CS2-Toolkit-v1.0-Windows-x64.zip) · [v1.0 and checksums](https://github.com/not44u/cs2-toolkit/releases/tag/v1.0) · [Example template](examples/nuke.json) · [Round economy](#start-the-simulator)

**Turn local CS2 demos into one row per round.** Choose a time, filter players by side, life, location or equipment, then build new columns with formulas and opening-kill trades. Preview and export CSV, Parquet or Excel. The interface runs locally in English or Simplified Chinese.

![Synthetic Nuke rounds in the English feature builder](builder.png)

## Try the Nuke example

1. Extract the **entire** [Windows ZIP](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/CS2-Toolkit-v1.0-Windows-x64.zip) and run `CS2-Toolkit.exe` or `Start.cmd`. Keep the console open. No Python installation is needed. The portable executable is unsigned. Compare `Get-FileHash .\CS2-Toolkit-v1.0-Windows-x64.zip` with [SHA256SUMS.txt](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/SHA256SUMS.txt).
2. The [builder](http://127.0.0.1:18913/builder) opens with six **invented** rounds. In round 1, two live CTs have the Ramp label and one has Outside. Select `setup` to see `ct_ramp >= 2 and ct_outside == 1`. Round 2 has zero CTs at Ramp. Round 3 ended before the snapshot, so the counts are blank.
3. Select `ct_ramp`, choose **Duplicate** and give the copy a new column name. Drag across the position preview, set the Z range, then **Run preview**. Compare the original label with your box. For a formula, add a field, choose **Formula / rule** and click earlier column names.
4. Choose one or more unpacked `.dem` files. Change **Map** first for another map, or use `*` for all maps. Review the status and any skipped files. Select a table and format, then **Export table**. Preview shows up to 200 rows. Export includes all successful, distinct demos.
5. **Save** stores a named template in the browser for this address. **Export JSON** shares only the rules. **Import** validates and loads a template. Run the preview again after editing. Press Ctrl+C in the console to stop.

## Run from source

Use Python 3.10+ from the repository root. The sample, CSV and simulator work with the standard library. Install the parser and binary export dependencies in a virtual environment for real files.

```sh
python -m pip install -r requirements-demo.txt
python -m cs2kit builder
python -m cs2kit features --example --out sample-output
python -m cs2kit features ./matches --template examples/nuke.json --format parquet --out round-output
```

The portable executable also accepts the same subcommands in place of `python -m cs2kit`. Pass one or more files or directories to `features`. It scans directories recursively and writes four files in `--out`, replacing matching names. Use a separate output directory per run. Choose `csv`, `parquet` or `xlsx`. Individual failures are reported and cause a nonzero exit even if other files succeed.

## Rules and timing

The [v1 JSON template](examples/nuke.json) targets 64-tick competitive 5v5 CS2 demos. Use 1–64 unique column names starting with an ASCII letter followed by letters, digits or underscores, up to 40 characters. Templates are limited to 32 KiB. Use the same game version and coordinate system when comparing maps.

| Field kind | Definition |
| --- | --- |
| `snapshot` | `at` is 0–300 seconds after `round_freeze_end`, rounded to the nearest tick. CT and T use the current side at that tick, including after swaps. Filter by alive (default), dead or either, exact inventory name, armor, helmet, kit or minimum equipment value. Count, sum, mean, min or max across matching players. |
| `place` or `box` on a snapshot | `place: "Ramp"` matches the exact, possibly lingering `last_place_name`. A box uses inclusive world-coordinate limits `[xmin,xmax,ymin,ymax,zmin,zmax]`. The plot shows live positions across rounds from the first successful demo at the selected time. Dragging sets XY. Check Z to separate floors. Omitting both filters covers the map. |
| `formula` | Use earlier columns, numbers, parentheses, `+ - * /`, `== != < <= > >=`, `and or not`. Comparisons produce 1 or 0. `gear_diff` subtracts T equipment from CT equipment at freeze end. Missing inputs and division by zero stay blank. No function calls, attribute access or arbitrary code. |
| `trade` | After the first opposing-player kill, did a teammate of the victim kill the opener within `window` seconds (0.1–60) in that round? A hit is known at the trade tick. A miss is known when the window or round ends. No opening kill means missing. |

The four tables share `demo` (content SHA-256), `map` and `round`. Keep identifiers out of training inputs. Group train/test splits by demo.

| Table | What it contains |
| --- | --- |
| `features` | Values available by `cutoff` seconds after freeze end. A zero count means the requested side was fully observed with no matches. Empty sums are zero. Empty means and extrema are blank. |
| `later` | Values first known after the cutoff, including formulas with a late input. Keep these separate from prediction inputs. |
| `timing` | One row per field per round, with `available_s` or the time a window closed, and a status. `ended` means the requested tick was at or after round end. `missing_tick` includes incomplete five-player sides and wrong round counters. Other statuses include `incomplete`, `unknown`, `empty`, `no_opening`, `missing_input`, `math_error`, `later` and `ok`. |
| `outcomes` | Winner and elapsed seconds to round end. Never available to formulas. |

Warmup freezes are skipped. A reset of the round counter replaces earlier attempts from that round onward. Rounds without a verified end keep empty feature values. For an analysis at a fixed horizon, decide how to handle rounds already over at that time before fitting a model.

## Local files and cache

The builder sends selected files only to the loopback server. Allow temporary disk space for one demo at a time (8 GiB browser limit per file). It removes its temporary copy after parsing. Only use trusted demos. A versioned cache in `~/.cs2kit/cache` retains selected player properties, round boundaries and, on demand, pseudonymous death events. Treat it as private match data. No names, source paths or Steam IDs are needed in the feature tables. A content digest can still identify a match.

Reusing a time point allows new filters, aggregates or formulas without re-parsing. New times trigger selective tick reads. You can pass a trusted `<sha256>.cs2cache.gz` directly to `features` without a demo if it covers every required input. Missing, corrupt or outdated data needs the original demo. Legacy event exports lack position snapshots. Set `--cache` for the CLI or `CS2KIT_CACHE` for the cache directory. Removing that cache only discards intermediate results.

## Credits and license

[LaihoE’s demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 reads raw demos. CS2 Toolkit adds the local bilingual editor, round selection, caching, feature calculations, timing separation, exports and economy simulator. See the [MIT license](LICENSE), [third-party notices](THIRD_PARTY.md) and [Windows build instructions](README.en.md#build-the-windows-package).

## Use cases

| Who | Question | How to use the toolkit |
| --- | --- | --- |
| Coaches and in-game leaders | Can we afford a full buy after a failed force? | [Compare four buy plans](#try-a-round), settle a loss, then check each player's cash and gear before the next buy. |
| AWP players | What do I keep if I save on T side and time expires? | [Run two branches](#save-the-awp-or-lose-it) with the same rifle purchase. Compare cash, loss bonus and retained equipment. |
| Teams reviewing a scrim | Who can drop a rifle without leaving the buyer short? | [Simulate a teammate drop](#buy-a-rifle-for-a-teammate) and inspect the buyer's and recipient's ledgers separately. |
| Demo analysts | Which demos have refunds or missing purchase details? | [Summarize a folder](#export-and-summarize-local-demos). Check `sold_count` and `unknown_count` before comparing spend. |
| Casters and educators | How can I explain a round without launching the game? | Choose the pistol or 7–9 preset, edit the starting cash and show the audience what changes after a defuse or timeout. |
| Developers | Can I build a report without parsing the same demo twice? | [Stream cached events](#read-a-batch-of-exports) into a Python script. Reuse an export when the original file content is unchanged. |

**English / 简体中文** · The builder, simulator and demo export guide support English and Simplified Chinese. The first visit uses Chinese if your browser language is Chinese, and English otherwise. Select **English** or **中文** in the upper right to switch without resetting the score, edited cash or selected buys. The browser remembers your language for this local address when storage is available. Command-line help remains in Chinese. See the [English command reference](README.en.md#commands).

The simulator calculates the consequences of the outcome you choose. It does not predict wins or load a replay into the simulator automatically.

## Start the simulator

Download and extract the ZIP, or clone the repository. Run commands from the directory containing the `cs2kit` folder.

```sh
git clone https://github.com/not44u/cs2-toolkit.git
cd cs2-toolkit
python -m cs2kit economy
```

On Windows, `Start.cmd` opens the builder. Click **Round economy** to switch tools. Substitute `python3` or `py -3` if needed. The local server opens [127.0.0.1:18913](http://127.0.0.1:18913/). Use `--port 18914 --no-browser` to change the port and open the page manually. Press Ctrl+C in the terminal to stop.

## Try a round

![Four CT buy plans for the same round at 7–9](preview.png)

1. Keep the 7–9 preset. Azure starts this scenario on CT with $11,150 across five players. You can edit each player's starting cash.
2. Select **CT win on time**, leave T on **Full buy** and compare CT. Click **Force buy** to select the plan without advancing the score.
3. Click **Settle round** to advance and see each player's spending, income and cash for the next round.
4. Click **Undo round**. Switch the outcome to **T win by elimination** and compare the same purchases. Use **Reset** to return to the preset.

| CT plan | Spend | Gear kept on timeout | Next cash on timeout | Next cash if eliminated |
| --- | ---: | ---: | ---: | ---: |
| Eco | $0 | $0 | $27,400 | $23,150 |
| Half buy | $5,150 | $5,150 | $22,250 | $18,000 |
| Force buy | $10,850 | $10,850 | $16,550 | $12,300 |
| Full buy | $10,950 | $10,950 | $16,450 | $12,200 |

The four previews share one starting state and one outcome. Gear is valued at the configured purchase price. Each plan follows a shopping list and skips items the player cannot afford. A half buy spends at most half of a player's cash, capped at $1,500. The tool does not estimate the probability of winning a round.

The UI assumes the winning side survives, or both sides survive on timeout. A surviving T on timeout keeps equipment and receives no team loss bonus. The UI adds no kill rewards automatically. Refreshing clears the scenario. Regular halftime resets inventory and cash to $800 per player. At 12–12 the simulator uses repeating MR3 overtime with $10,000 per player per half. These are configurable assumptions that may differ by event or patch.

## Export and summarize local demos

Try these commands first. They read no game files and write nothing to disk.

```sh
python -m cs2kit demo --example
python -m cs2kit summary --example
```

The synthetic example records a $300 P250 purchase, the end of freeze time, a headshot kill and a round end. The purchase has no refund. Here is the recorded death event.

~~~json
{"tick": 157, "event": "player_death", "attacker": "P01", "user": "P02", "weapon": "p250", "headshot": true}
~~~

For real demos, install the optional [demoparser2](https://pypi.org/project/demoparser2/) dependency, preferably in a virtual environment. Replace `./matches` with a local directory or a single `.dem` path. Unpack archives first.

```sh
python -m pip install -r requirements-demo.txt
python -m cs2kit demo "./matches" --out exports
python -m cs2kit summary exports
```

The exporter searches subdirectories, leaves the input untouched and reuses valid results for identical file content. Each output is named `<sha256>.cs2kit-v1.jsonl.gz`. The first line holds the format, source digest and event count. Subsequent JSON lines are sorted by tick. The exporter checks the header, event count, event types and tick order before reusing a file. Batch errors go to standard error and result in a nonzero exit code.

| Event | Optional fields beyond tick and event |
| --- | --- |
| `item_purchase` | `user`, `weapon`, `cost`, `was_sold` |
| `round_freeze_end` | None |
| `player_death` | `attacker`, `user` (victim), `weapon`, `headshot` |
| `round_end` | `winner`, `reason` |

`summary` accepts a single export or a directory and emits one JSON object per file. `purchases.kept_cost` sums nonnegative known prices with an explicit false refund flag. Returned items and incomplete rows are counted separately as `sold_count` and `unknown_count`. This measures recorded purchases, not cash retained at round end. Warmup, restarts or incomplete rounds may appear in the raw events.

Player labels such as P01 only apply to one file. Exports omit original names and Steam IDs. A digest or event sequence may still link a file to a particular match. Check sharing rights before redistributing any replay data.

## Python examples

### Save the AWP or lose it

B1 starts with $5,500 and spends $4,750 on an AWP. CT win on time in both branches. B2 stays alive in both, so the round can still end on time if B1 dies. The only change is whether B1 survives.

```python
from cs2kit.economy import RoundEvent, example_match, simulate_round

match = example_match()
match.buy_for("t", "B1", "awp")
match.save_checkpoint("after_buy")

for label, alive in [("Save", ["A1", "B1", "B2"]), ("Die", ["A1", "B2"])]:
    branch = match.branch("after_buy")
    result = simulate_round(branch, RoundEvent(time_expired=True, surviving=alive))
    b1 = next(row for row in result.ledger if row["player"] == "B1")
    print(label, b1["next"], b1["team"], b1["kept"])
```

| B1 at the end of the round | Cash next round | Loss bonus included | Gear kept |
| --- | ---: | ---: | --- |
| Survives on T side | $750 | $0 | AWP |
| Dies before timeout | $2,150 | $1,400 | None |

The player who dies has $1,400 more cash, but would need another $2,600 to buy the same rifle at its preset price. Check inventory alongside cash when reviewing a save.

### Buy a rifle for a teammate

The Python interface supports explicit kills, weapon drops and named survivors. In this example B1 buys the rifle, while B2 keeps it and earns the kill reward.

```python
from cs2kit.economy import RoundEvent, example_match, simulate_round

match = example_match()
match.save_checkpoint("before_buy")
match.buy_for("t", "B1", "ak-47", give_to="B2")
receipt = simulate_round(match, RoundEvent(
    time_expired=True,
    kills=[("B2", "A1", "ak-47")],
    surviving=["A2", "B2"],
))
ledger = {row["player"]: row for row in receipt.ledger}
b1, b2 = ledger["B1"], ledger["B2"]
assert b1["spent"] == 2700 and b2["spent"] == 0
assert b2["next"] == 6350 and b2["team"] == 0
assert "ak-47" in b2["kept"]
original = match.branch("before_buy")
assert original.by_name("B1")[1].cash == 5500
```

### Read a batch of exports

Compare recorded round ends and known purchase spend across exports. This reads each file as a stream, so you can run it on a machine without the optional parser installed.

```python
from pathlib import Path
from cs2kit.demos import rows, summarize

for path in Path("exports").rglob("*.cs2kit-v1.jsonl.gz"):
    stats = summarize(rows(path))
    buys = stats["purchases"]
    print(path.name, stats["events"]["round_end"], buys["kept_cost"],
          buys["sold_count"], buys["unknown_count"])
```

## Verification and troubleshooting

```sh
python -m unittest discover -s tests -v
```

Tests run offline using synthetic inputs. If Python cannot import `cs2kit`, check that your current directory contains `cs2kit/__main__.py`. For a parser import error, install the optional dependency with the same interpreter you use for the CLI. For a busy port, choose another port and follow the URL printed in your terminal.

When [reporting an issue](https://github.com/not44u/cs2-toolkit/issues), include the Python version, a minimal synthetic example, and the expected and actual output. Remove personal paths and player identifiers.
