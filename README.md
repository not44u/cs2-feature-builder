# CS2 Feature Builder

[简体中文](README.zh-CN.md) · [Windows x64 ZIP](https://github.com/not44u/cs2-feature-builder/releases/download/v1.0.1/CS2-Feature-Builder-v1.0.1-Windows-x64.zip) · [v1.0.1 and checksums](https://github.com/not44u/cs2-feature-builder/releases/tag/v1.0.1) · [Example template](examples/nuke.json)

**Define your own features. Extract them from CS2 demos. Build your own dataset.**

Each row represents one round. Choose a time, filter players by side, life, location or equipment, then build new columns with formulas and opening-kill trades. Preview and export CSV, Parquet or Excel. The interface runs locally in English or Simplified Chinese.

![Synthetic Nuke rounds in the English feature builder](builder.png)

## Try the Nuke example

1. Extract the **entire** [Windows ZIP](https://github.com/not44u/cs2-feature-builder/releases/download/v1.0.1/CS2-Feature-Builder-v1.0.1-Windows-x64.zip) and run `CS2-Feature-Builder.exe` or `Start.cmd`. Keep the console open. No Python installation is needed. The portable executable is unsigned. Compare `Get-FileHash .\CS2-Feature-Builder-v1.0.1-Windows-x64.zip` with [SHA256SUMS.txt](https://github.com/not44u/cs2-feature-builder/releases/download/v1.0.1/SHA256SUMS.txt).
2. The [builder](http://127.0.0.1:18913/) opens with six **invented** rounds. In round 1, two live CTs have the Ramp label and one has Outside. Select `setup` to see `ct_ramp >= 2 and ct_outside == 1`. Round 2 has zero CTs at Ramp. Round 3 ended before the snapshot, so the counts are blank.
3. Select `ct_ramp`, choose **Duplicate** and give the copy a new column name. Drag across the position preview, set the Z range, then **Run preview**. Compare the original label with your box. For a formula, add a field, choose **Formula / rule** and click earlier column names.
4. Choose one or more unpacked `.dem` files. Change **Map** first for another map, or use `*` for all maps. Review the status and any skipped files. Select a table and format, then **Export table**. Preview shows up to 200 rows. Export includes all successful, distinct demos.
5. **Save** stores a named template in the browser for this address. **Export JSON** shares only the rules. **Import** validates and loads a template. Run the preview again after editing. Press Ctrl+C in the console to stop.

## Run from source

Use Python 3.10+ from the repository root. The sample and CSV exports work with the standard library. Install the parser and binary export dependencies in a virtual environment for real files.

```sh
python -m pip install -r requirements-demo.txt
python -m cs2_feature_builder builder
python -m cs2_feature_builder features --example --out sample-output
python -m cs2_feature_builder features ./matches --template examples/nuke.json --format parquet --out round-output
```

The portable executable also accepts the same subcommands in place of `python -m cs2_feature_builder`. Pass one or more files or directories to `features`. It scans directories recursively and writes four files in `--out`, replacing matching names. Use a separate output directory per run. Choose `csv`, `parquet` or `xlsx`. Individual failures are reported and cause a nonzero exit even if other files succeed.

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

The builder sends selected files only to the loopback server. Allow temporary disk space for one demo at a time (8 GiB browser limit per file). It removes its temporary copy after parsing. Only use trusted demos. A versioned cache in `~/.cs2-feature-builder/cache` retains selected player properties, round boundaries and, on demand, pseudonymous death events. Treat it as private match data. No names, source paths or Steam IDs are needed in the feature tables. A content digest can still identify a match.

Reusing a time point allows new filters, aggregates or formulas without re-parsing. New times trigger selective tick reads. You can pass a trusted `<sha256>.cs2cache.gz` directly to `features` without a demo if it covers every required input. Missing, corrupt or outdated data needs the original demo. Existing v1 snapshot caches are reused in their original location. Set `--cache` for the CLI or `CS2FB_CACHE` for the cache directory. Removing that cache only discards intermediate results.

## Credits and license

[LaihoE’s demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 reads raw demos. CS2 Feature Builder adds the local bilingual editor, round selection, caching, feature calculations, timing separation and exports. See the [MIT license](LICENSE), [third-party notices](THIRD_PARTY.md) and [Windows build instructions](README.en.md#build-the-windows-package).
