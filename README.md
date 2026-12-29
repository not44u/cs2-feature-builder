# CS2 Feature Builder

[简体中文](README.zh-CN.md) · [Stable v1.1 Windows x64 ZIP](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/CS2-Feature-Builder-v1.1-Windows-x64.zip) · [v1.1 and checksums](https://github.com/not44u/cs2-feature-builder/releases/tag/v1.1) · [Example template](examples/nuke.json)

**Define your own features. Extract them from CS2 demos. Build your own dataset.**

**Have an analysis idea?** [Leave a suggestion on GitHub Issues](https://github.com/not44u/cs2-feature-builder/issues/new?title=Analysis%20idea%20-%20). Tell us what you want to learn from a demo and which columns would help. A short question is enough. No private demos or player IDs needed.

Choose one row per round, throw, kill or damage event. Choose a time, filter players by side, life, location or equipment, then build new columns with formulas and opening-kill trades. Preview and export CSV, Parquet or Excel. The interface runs locally in English or Simplified Chinese.

![Synthetic Inferno rounds in the English feature builder](builder.png)

## Local v1.2 preview 11

**Where did each player first lose HP?** Open **First events** and select your demo. Each row gives the player, time since freeze end, place, XYZ, attacker, weapon and HP left. Select **Once per round** for the first player hurt in each round. Switch events to isolate enemy damage, opening kills, first fire grenades and more. Try the [first damage template](examples/first-hurt.json).

![First damage taken by each player in fictional rounds](firsts.png)

For a count or another aggregate around the first matching event, use **Round features → Positions around an event**. New event filters start map-wide. Expand **Limit event location** to narrow the search. Existing templates keep their filters.

On Nuke, choose **Add field → Column name → ct_outside_20s** in the basic sample. This loads a snapshot of living CTs at 20 s. With **Area** set to **Outside**, the label menu shows only Outside, Garage and Silo. Choose Garage to count only players with the exact `Garage` label. To see the entire map or add a custom label, select **All labels**.

![Nuke outside labels in the synthetic sample](locations.png)

A suggested or custom name keeps your settings. Loading a field preset replaces the current rule. Renaming a field updates its references in later formulas. Use the dropdown below the expression to insert an earlier column. Detail tabs have a column dropdown alongside the checkboxes.

Select a map, then choose **Basic** or **Coach** in the **Preset** dropdown. [All nine maps have both templates](MAPS.md). Click a formula or its table header to see the inputs and a worked example. On Inferno, `ct_banana_20s - t_banana_20s` is the difference in living player counts at Banana 20 seconds after freeze end. A result of +2 means two more CTs than Ts.

![Worked player-count example](formula.png)

Open **Round features → How to add a field · Coach examples**. Select Inferno and add five examples, or import [the ten-column coach template](examples/coach.json). Run the preview. Click a new column to see its value, availability and missing reasons for each round of the first successful demo. The five-example button appends columns and raises the cutoff to at least 30 seconds. Basic and Coach retain separate drafts. Imports go into a third slot.

![Fire grenades released from Banana by 30 seconds in synthetic rounds](coach.png)

The seven field types cover snapshots, time ranges, triggered snapshots, event sequences, spatial relationships, region behavior and formulas. Opening trade remains a shortcut for an event sequence. Use the [local walkthrough](PREVIEW.md) for step-by-step examples. The public v1.1 download does not include the new rules.

**Exact place label** offers a native dropdown and an expandable list. The round builder collects distinct labels across every tick of each selected demo on first use, then caches the names. The first read can take longer. The list includes warmup locations, while counts use live rounds at the chosen time. The Nuke example also explains the signed equipment difference using a preview row.

Use the dropdowns for maps, places, weapons, items and round numbers. The [field guide](guide.png) offers separate, working examples for player snapshots, formulas and opening trades.

Choose `ct_banana_20s` and **Define a spot** to zoom in. Hover for the round and XYZ, then drag to add a column. Give the box a name and reuse its bounds within the template or in **Region visits**. Calibrate spots against the actual demo. No specific cover boundaries are built in.

Choose a demo and the builder reads its map locally. [Inferno](examples/inferno.json) uses Banana, Middle, Apartments and BombsiteB. [Nuke](examples/nuke.json) keeps Ramp and Outside. Unsupported maps start with whole-map counts and health. Mixed maps use the [general preset](examples/general.json). Each map keeps a separate draft until you reload. **Save** or **Export JSON** to keep it.

Set **Map** to `de_inferno`, open **How to add a field** and choose **Add this snapshot**. Set **Feature cutoff** to 30 seconds and run the preview. The new column counts living Ts at Middle. Keep the cutoff at 20 seconds to see the same observation in **Later**. For one row per throw over a time range, open **Grenades**. Round formulas only use earlier columns within the same round.

This build also includes **Movement**, **Region visits**, **Bomb**, **Loadouts** and **Item records**. Select a round on any detail tab to review a specific play. [Try the walkthrough](PREVIEW.md) with the [Ramp visits](examples/visits.json) and [equipment](examples/loadouts.json) templates. The public v1.1 download above covers rounds, grenades, kills and damage.

![CT arrivals at Ramp in the first 20 seconds of synthetic rounds](visits.png)

Choose a player by in-game name. Set both time limits or use the 0–15, 0–30 or 30–60 second buttons. Times are inclusive, relative to freeze end. New detail tabs display nicknames by default. Switch from name columns to ID columns before sharing anonymous tables. Names are read from the original demo into server memory. The on-disk cache and saved player filters use demo-specific aliases. Existing templates keep their own columns.

## Find every fire grenade

Open **Grenades**, click **Fire only** and select the columns you want. Run the preview and export the table. The [fire template](examples/fire.json) includes both Molotovs and incendiaries. Use **Kills** and **Damage** for attacking-player filters, victim positions, weapon and hit group. Each tab keeps its own draft.

![Fire grenade selection on synthetic rounds](grenades.png)

```sh
python -m cs2_feature_builder features --example --template examples/fire.json --out fire
python -m cs2_feature_builder features ./matches --dataset grenades --weapon fire --side CT --to-s 30 --columns demo,round,time_s,event_id,player_id,place,x,y,z
python -m cs2_feature_builder features ./matches --dataset kills --weapon ak47 --format parquet
python -m cs2_feature_builder features ./matches --dataset damage --place Ramp --format xlsx
```

Event templates write one table named after the dataset. Select `demo` and `event_id` to join batch results. Event IDs are assigned before filtering and unique within one demo and dataset. Pseudonymous player IDs are shared between datasets in a single demo. Time filters include both endpoints in seconds after freeze. Grenades, kills and damage cover freeze end through a verified round end. The cache stores the selected event family on first use. You can change columns and filters without parsing again.

- **Grenades** use `grenade_thrown` when available. If a demo has no live throw events, the preview reads the first tick of each projectile and looks up the thrower at that tick. `throw_source` distinguishes `grenade_thrown` from `projectile`. For shared fire projectiles, a unique same-player Molotov or incendiary action in the preceding 0.5 s identifies the subtype. Otherwise the subtype stays generic (`fire`). An action alone cannot confirm a throw. Position and place describe the thrower. Optional effect coordinates describe ignition or detonation. Association requires one unambiguous same-round, same-player and same-family match within 3 seconds (10 for smoke and decoy). Missing or ambiguous effects stay blank. Durations require a matching expiry with the same entity ID. Effect fields are future observations relative to the throw.
- **Kills** use `player_death`, including deaths without a known attacker. **Damage** uses `player_hurt`. Damage values are raw and may exceed remaining health. Distance is measured between actor and target in game units at event time. Unknown values stay blank.

## Try the Nuke example

1. Extract the **entire** [Windows ZIP](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/CS2-Feature-Builder-v1.1-Windows-x64.zip) and run `CS2-Feature-Builder.exe` or `Start.cmd`. Keep the console open. No Python installation is needed. The portable executable is unsigned. Compare `Get-FileHash .\CS2-Feature-Builder-v1.1-Windows-x64.zip` with [SHA256SUMS.txt](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/SHA256SUMS.txt).
2. The [builder](http://127.0.0.1:18913/) opens with six **invented** rounds. In round 1, two live CTs have the Ramp label and one has Outside. Select `setup` to see `ct_ramp >= 2 and ct_outside == 1`. Round 2 has zero CTs at Ramp. Round 3 ended before the snapshot, so the counts are blank.
3. Select `ct_ramp`, choose **Duplicate** and give the copy a new column name. Drag across the position preview, set the Z range, then **Run preview**. Compare the original label with your box. For a formula, add a field, choose **Formula / rule** and click earlier column names.
4. Choose one or more unpacked `.dem` files. In stable v1.1, set **Map** before choosing files. The local preview detects it from the header. Use `*` for a mixed batch. Review the status and any skipped files. Select a table and format, then **Export table**. Preview shows up to 200 rows. Export includes all successful, distinct demos.
5. **Save** stores a named template in the browser for this address. **Export JSON** shares only the rules. **Import** validates and loads a template. Run the preview again after editing. Press Ctrl+C in the console to stop.

## Run from source

Use Python 3.10+ from the repository root. The sample and CSV exports work with the standard library. Install the parser and binary export dependencies in a virtual environment for real files.

```sh
python -m pip install -r requirements-demo.txt
python -m cs2_feature_builder builder
python -m cs2_feature_builder features --example --out sample-output
python -m cs2_feature_builder features ./matches --template examples/nuke.json --format parquet --out round-output
```

The portable executable also accepts the same subcommands in place of `python -m cs2_feature_builder`. Pass one or more files or directories to `features`. In round mode it scans directories recursively and writes four files in `--out`, replacing matching names. Use a separate output directory per run. Choose `csv`, `parquet` or `xlsx`. Individual failures are reported and cause a nonzero exit even if other files succeed.

## Rules and timing

The [v1 JSON template](examples/nuke.json) targets 64-tick competitive 5v5 CS2 demos. Use 1–64 unique column names starting with an ASCII letter followed by letters, digits or underscores, up to 40 characters. Preview 9 accepts templates up to 128 KiB. Use the same game version and coordinate system when comparing maps.

| Field kind | Definition |
| --- | --- |
| `snapshot` | `at` is 0–300 seconds after `round_freeze_end`, rounded to the nearest tick. CT and T use the current side at that tick, including after swaps. Filter by alive (default), dead or either, exact inventory name, armor, helmet, kit or minimum equipment value. Count, sum, mean, min or max across matching players. |
| `place` or `box` on a snapshot | `place: "Ramp"` matches the exact, possibly lingering `last_place_name`. A box uses inclusive world-coordinate limits `[xmin,xmax,ymin,ymax,zmin,zmax]`. The plot shows live positions across rounds from the first successful demo at the selected time. Dragging sets XY. Check Z to separate floors. Omitting both filters covers the map. |
| `interval` | Set `from_s` and `to_s` in 0–300 s. Count events or distinct actors, find the first time or sum raw HP damage. Counts and sums require the entire interval. |
| `trigger` | Select the first matching `on` event and a signed `offset` (−300 to 300 s). Apply snapshot filters independently. Availability is the later of the trigger and observation. |
| `link` | Match `then` after the first `on`, starting at the next tick and ending at the inclusive window limit or round end. Report occurrence or delay. Match actors, sides, victims or pairs. |
| `distance` | At the first matching enemy hit or kill, measure XYZ distance from attacker to victim or victim to nearest living teammate. Distance cannot establish visibility or a possible trade. |
| `region` | Within a selected range, sample living players every 0.25 s. Track first presence, observed entry or exit, returns, distinct players and total player-seconds. A death never counts as an exit. |
| `formula` | Use earlier columns, numbers, parentheses, `+ - * /`, `== != < <= > >=`, `and or not`. Comparisons produce 1 or 0. `gear_diff` subtracts T equipment from CT equipment at freeze end. Missing inputs and division by zero stay blank. No function calls, attribute access or arbitrary code. |
| `trade` | After the first opposing-player kill, did a teammate of the victim kill the opener within `window` seconds (0.1–60) in that round? A hit is known at the trade tick. A miss is known when the window or round ends. No opening kill means missing. |

Event selectors support `grenades`, `damage`, `kills`, `plant` and `defuse`. Filter by the acting side. Combat events require enemies. Choose attacker or victim location. Throws use release positions. The same exact-label or inclusive XYZ filters apply. First-occurrence values are available when observed, even if the round ends before the requested window closes. Missing triggers, follow-ups, allies and pre-freeze attempts are recorded as `no_event`, `no_followup`, `no_ally` and `before_freeze`. A missed binary sequence returns 0 only after a trigger.

The four tables share `demo` (content SHA-256), `map` and `round`. Keep identifiers out of training inputs. Group train/test splits by demo.

| Table | What it contains |
| --- | --- |
| `features` | Values available by `cutoff` seconds after freeze end. A zero count means the requested side was fully observed with no matches. Empty sums are zero. Empty means and extrema are blank. |
| `later` | Values first known after the cutoff, including formulas with a late input. Keep these separate from prediction inputs. |
| `timing` | One row per field per round, with `available_s` or the time a window closed, and a status. `ended` means the requested tick was at or after round end. `missing_tick` includes incomplete five-player sides and wrong round counters. Other statuses include `incomplete`, `unknown`, `empty`, `no_opening`, `missing_input`, `math_error`, `later` and `ok`. |
| `outcomes` | Winner and elapsed seconds to round end. Never available to formulas. |

Warmup freezes are skipped. A reset of the round counter replaces earlier attempts from that round onward. Rounds without a verified end keep empty feature values. For an analysis at a fixed horizon, decide how to handle rounds already over at that time before fitting a model.

## Local files and cache

The builder sends selected files only to the loopback server. Allow temporary disk space for one demo at a time (8 GiB browser limit per file). It removes its temporary copy after parsing. Only use trusted demos. A versioned cache in `~/.cs2-feature-builder/cache` retains selected player properties, round boundaries and, on demand, pseudonymous player traces, loadouts and event records. Treat it as private match data. No names, source paths or Steam IDs are needed in the feature tables. A content digest can still identify a match.

Reusing a time point allows new filters, aggregates or formulas without re-parsing. New times trigger selective tick reads. You can pass a trusted `<sha256>.cs2cache.gz` directly to `features` without a demo if it covers every required input. Missing, corrupt or outdated data needs the original demo. Existing v1 snapshot caches are reused in their original location. Set `--cache` for the CLI or `CS2FB_CACHE` for the cache directory. Removing that cache only discards intermediate results.

## Credits and license

[LaihoE’s demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 reads raw demos. CS2 Feature Builder adds the local bilingual editor, round selection, caching, feature calculations, timing separation and exports. See the [MIT license](LICENSE), [third-party notices](THIRD_PARTY.md) and [Windows build instructions](README.en.md#build-the-windows-package).
