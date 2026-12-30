# CS2 Feature Builder

**What's new in v1.3** · [Reading the results](#rules-and-timing) · [Picking a floor and a spot](TACTICAL.md#tactical-map) · [Full round and full match](WORKSPACES.md#full-periods) · [Tactical analysis and Dataset builder](WORKSPACES.md#english).

[简体中文说明](README.zh-CN.md) · [Download v1.3 for Windows x64](https://github.com/not44u/cs2-feature-builder/releases/download/v1.3/CS2-Feature-Builder-v1.3-Windows-x64.zip) · [SHA-256](https://github.com/not44u/cs2-feature-builder/releases/download/v1.3/SHA256SUMS.txt) · [Release notes](https://github.com/not44u/cs2-feature-builder/releases/tag/v1.3)

**CS2 Feature Builder is a free, offline CS2 demo analyzer for coaches, players and researchers.** Find the first player to lose HP, check where every Molotov came from or count living CTs on Ramp at 20 seconds. Run the same rules across multiple demos and export CSV, Excel or Parquet without writing code.

![Tactical analysis showing a synthetic player timeline, including movement, throws and bomb actions](media/workspaces.png)

**Try it without a demo.** Open **Tactical analysis → Grenades** on Inferno. Keep the default fire filter and 5–20 s range. Click **Run analysis**. The six synthetic rounds give you six throws. In round 3, Player 06 released a Molotov from BombsiteB at 7.1875 s. [See the full exercise](#where-did-everyone-throw-fire-grenades-between-5-and-20-seconds)

[Practice walkthrough](PREVIEW.md#try-it-in-english) · [All map presets](MAPS.md) · [Command reference](README.en.md) · [Field definitions](#rules-and-timing)

**What else would you like to learn from a demo?** [Leave an analysis idea in GitHub Issues](https://github.com/not44u/cs2-feature-builder/issues/new?title=Analysis%20idea%20-%20). A map, time window and a description of one useful output row are enough. Please keep private demos, player IDs and identifiable exports out of public issues.

[Choose a table](#choose-a-table-by-the-question) · [Inferno exercises](#three-questions-to-try-on-inferno) · [Build fields](#build-a-column-for-each-round) · [Share JSON](#save-and-share-a-rule) · [Batch exports](#export-a-batch) · [Troubleshooting](#troubleshooting)

## Start with six practice rounds

1. Download the **Windows x64 ZIP** above. Extract the entire folder, including `_internal` and `examples`. The portable build includes Python. GitHub's automatically generated source archives contain the source files only.
2. Run `CS2-Feature-Builder.exe` or `Start.cmd`. Keep the console open. Your browser opens a local address, usually `http://127.0.0.1:18913/`. If the port is busy, use the address printed in the console. Select **EN** for English.
3. Leave the file picker empty to use six synthetic rounds. Open **Classic Tag → Round features → Nuke → Basic**. In round 1, two living CTs are on Ramp and one is Outside at 20 seconds. Click `setup` to see why the result is 1.
4. Click **Choose .dem files** for one or more uncompressed demos. Check the detected map, select a tab and set filters. Click **Run preview**, choose the table and format, then **Export table**. Save your rules before closing. Press Ctrl+C in the console to stop the local server.

<details>
<summary>Verify the unsigned Windows download</summary>

In the download folder, run this in PowerShell. Compare the entire hash to [SHA256SUMS.txt](https://github.com/not44u/cs2-feature-builder/releases/download/v1.3/SHA256SUMS.txt), ignoring letter case. If the values differ, download the file again before running it.

```powershell
Get-FileHash .\CS2-Feature-Builder-v1.3-Windows-x64.zip -Algorithm SHA256
```

</details>

## Choose a table by the question

| What do you want to do? | Where to start |
| --- | --- |
| Review one player’s rotations, utility or trades | [Tactical analysis](WORKSPACES.md#english) → select a question, round and player |
| Follow a round or compare positions across floors | [2D map](TACTICAL.md#tactical-map) → choose a layer, then a floor where supported |
| Build a training set with timestamps, a field dictionary and separate labels | [Dataset builder](WORKSPACES.md#english) → choose tables and set a prediction cutoff |
| Define custom columns, event filters and formulas | **Classic Tag** → select a table below |

In **Classic Tag**, open a detail tab for a list of events. Use **Round features** when you need one value per round. A field is an output column. A place label like `Banana` is one possible filter for that column.

| Question | Tab | What one row represents |
| --- | --- | --- |
| Did CT stack Ramp at 20 s? | Round features | One live round with all selected fields |
| Who lost HP first, and where? | First events · `firsts` | One first occurrence per player per round, or one per round |
| Where did each fire grenade come from? | Grenades · `grenades` | One release, with optional effect location |
| Who killed whom and from how far? | Kills · `kills` | One death, including deaths with no known attacker |
| Who hit which player and for how much? | Damage · `damage` | One hurt event |
| Which route did the bomb carrier take? | Movement · `movement` | One sampled position for a living player |
| Who entered Banana and how long did they stay? | Region visits · `visits` | One continuously observed stay |
| When did the bomb change hands? | Bomb · `bomb` | One recorded bomb action |
| Who had a smoke or a defuse kit at freeze end? | Loadouts · `loadouts` | One observed player and inventory at the chosen time |
| Which purchases have a matching cash decrease? | Item records · `purchases` | One item record, possibly a pickup |

![Inferno round features and preview on synthetic data](builder.png)

## Three questions to try on Inferno

Use **Classic Tag** for the following exercises. The walkthrough animation shows the detailed grenade filters.

![Filter fire grenades thrown 5–20 seconds after freeze end and export the six results to Excel](media/inferno-fire.gif)

Select **Inferno** without choosing a file. The examples below use fictional data. Each tab remembers its own filters. Time starts at freeze end. Both endpoints of a time range are included.

### Where did each player first lose HP?

Open **First events** and keep the default event and per-player scope. You get the time, victim's location and XYZ, attacker, weapon and remaining HP without creating a field or guessing the location.

- In round 1, Player 05 is at Banana at 8 s when Player 10 hits them from BombsiteB for 68 HP, leaving 32. At 10 s, Player 10 loses HP for the first time.
- Select **Once per round**. Only the 8 s event remains for round 1. The six rounds go from 10 rows to 5 because a round without a matching event has no row.
- The default includes any positive HP loss, including friendly fire, self and world damage. Choose **First HP lost to an enemy** to restrict the source. The menu also covers first damage dealt to an enemy, kill, death, throw, fire grenade, successful plant and defuse.

**First occurrence is determined before time, side and player filters.** If a player takes damage at 8 and 18 seconds, a 15 s lower bound removes their 8 s row. Look up the 18 s hit in **Damage** using the victim columns. [First damage template](examples/first-hurt.json)

![Time, victim and attacker positions in First events](firsts.png)

### Where did everyone throw fire grenades between 5 and 20 seconds?

1. Open **Classic Tag → Grenades → Fire only**. Leave round, player, side and location unrestricted. Enter `5` in **From (s)** and `20` in **To (s)**. Click **Full match** to include the entire match.
2. Keep `round`, `time_s`, `event_id`, `player_name`, `side`, `weapon`, `place` and `x/y/z`. Add `effect_status` and effect coordinates and run the preview.
3. There are **six throws**. In round 3, event `G00012` is a Molotov thrown by Player 06 from BombsiteB at 7.1875 s. The status is `unmatched` because an effect could not be linked unambiguously. The release is still recorded.

`event_id` identifies the event. `player_id` identifies the player within the demo. **Release XYZ is the player's position.** Use effect coordinates for the ignition point. The [fire template](examples/fire.json) is a starting point if you want to add your own time range or name columns.

<details>
<summary>See the grenade filters and how releases are matched to effects</summary>

![Fire grenade details in the synthetic example](grenades.png)

- **Grenades** use `grenade_thrown` when available. If a demo has no live throw events, the builder reads the first tick of each projectile and looks up the thrower at that tick. `throw_source` distinguishes `grenade_thrown` from `projectile`. For shared fire projectiles, a unique same-player Molotov or incendiary action in the preceding 0.5 s identifies the subtype. Otherwise the subtype stays generic (`fire`). An action alone cannot confirm a throw. Position and place describe the thrower. Optional effect coordinates describe ignition or detonation. Association requires one unambiguous same-round, same-player and same-family match within 3 seconds (10 for smoke and decoy). Missing or ambiguous effects stay blank. Durations require a matching expiry with the same entity ID. Effect fields are future observations relative to the throw.
- The **Kills** and **Damage** filters refer to the attacker. **Kills** uses `player_death`, including deaths without a known attacker. **Damage** uses `player_hurt`. Damage values are raw and may exceed remaining health. Distance is measured between actor and target in game units at event time. Unknown values stay blank.

</details>

### Did the first CTs to Banana stay there?

In **Region visits** choose CT, `Banana` and round 5. Three players enter at 7.5, 8 and 8.5 seconds. Check their exit times, then look up `ct_banana_20s` under **Round features → Basic**. Three living CTs are present at 20 s. To trace one player's route, open **Movement** and select that round and player.

Time filters apply to the first observation of a stay. Exit can be later than the upper bound. Sampling every 0.25 s can miss short crossings. A death or gap interrupts observation and leaves exit and duration blank. For overlapping floors, reuse an XYZ box drawn in Round features.

[View Nuke Ramp stays](visits.png) · [Ramp visits template](examples/visits.json) · [Try bomb handoffs and purchase checks](PREVIEW.md#try-it-in-english)

## Build a column for each round

Choose **Round features → Inferno → Basic** and open **How to add a field**. Use the example buttons or follow the table manually. Start with **Add field** each time to keep your existing rules. Set **Prediction cutoff** to 30 s and click **Run preview**.

| Question | Field and inputs | Practice round 1 |
| --- | --- | --- |
| How many Ts are alive at Middle after 30 s? | Player snapshot → `t_mid_30s`, 30 s, T, Alive, `Middle`, Count | 2 players |
| Are at least two CTs and no Ts at Banana after 20 s? | Formula / rule → `ct_banana_20s >= 2 and t_banana_20s == 0` | 1, true |
| Was the opening kill traded within 3 s? | Opening trade → window `3`. A teammate of the first victim must kill the opener in that round | 1, traded |

A preset under **Column name** loads the whole rule. To keep your filters, use **Rename only** or **Custom name**. Later formulas follow renames. Insert earlier columns from the expression dropdown. [See the field guide](guide.png)

### Read a formula in context

Click a formula in the field list or click its column header to inspect the inputs, units and a worked round.

| Expression | Meaning | Check your interpretation |
| --- | --- | --- |
| `ct_banana_20s - t_banana_20s` | Living CTs minus living Ts at Banana at 20 s. Round 1 is 2 − 0 = 2 players | Round 2 is 0 vs 0 and round 4 is 1 vs 1. Both differences are zero. Check both counts to test for an empty area |
| `ct_gear - t_gear` | Nuke team equipment values at freeze end. Round 1 is 17,400 − 19,000 = −1,600 | A negative value means T has more expensive gear. Cash is excluded. The separate Loadouts field `equip_diff` uses own team minus opponent |
| `ct_ramp >= 2 and ct_outside == 1` | Nuke's `setup` requires at least two CTs on Ramp and exactly one Outside at 20 s | `==` tests equality. `>=` includes equality. Round 3 ended at 14 s and has no 20 s observation |

**Try adding your own rule.** In Nuke Basic, append a formula called `low_gear_setup` with the expression `setup == 1 and gear_diff < 0`. The six results should be **1, 0, blank, 0, 0, 0**. Only round 1 has this setup while CT starts with less equipment value.

![Worked example of a signed difference in player counts](formula.png)

### Choose a location precisely

- **Find a game label.** On Nuke, **Area → Outside** offers `Outside`, `Garage` and `Silo`. The group organizes the menu. Choosing Garage counts only `Garage`. To combine all three, create one column per label and sum them. Choose **All labels** for the full list or a custom value. [See the menu](locations.png)
- **Separate floors or cover positions.** Duplicate a field and use **Choose on map**. On Nuke, try **Lower · B → Zoom to B**, click or drag and choose **Use this area → Run preview**. The floor sets the height automatically. Save the template to reuse the area. **Define a spot** still works on the scatter plot. Box membership is independent of the game label. Check a real demo of the same map version. Practice coordinates are fictional and individual cover boundaries are not built in.
- **Change maps.** Nuke, Inferno, Mirage, Dust2, Ancient, Anubis, Train, Overpass and Vertigo each have [Basic and Coach presets](MAPS.md). Basic has 8 fields with a 20 s cutoff. Coach has 10 with a 30 s cutoff. All nine have synthetic tests. Vertigo still needs a real-demo check. Use the [general template](examples/general.json) for other maps or mixed batches.

### Look back from an engagement

Choose **Inferno → Coach** or import the [Inferno coach template](examples/coach-inferno.json). Select a coach field to review each round of the first successful demo, including when the result became available and why a cell is blank. To keep existing fields, append the five coach examples from the field guide. That raises the cutoff to at least 30 s.

- **Round 1.** The first enemy hit on a victim at Banana occurs at 8 s. `ct_before_banana_hit` looks back two seconds and finds zero CTs there at 6 s. The trigger is only known at 8 s. Lower the cutoff to 7 s, run again and find this zero in **Known after 7 s**.
- **Round 1.** CT occupancy at Banana in the first 30 seconds is **44.5 player-seconds** in `ct_banana_person_s`. Two players present for one second contribute two player-seconds.
- **Round 2.** A player takes damage at 17 s, dies at 18 s and is traded at 25 s. `hit_to_kill_5s` is 1 because the same victim died within five seconds of the hit. `trade_5s` is 0 because it took seven seconds to kill the opener.

[See coach fields and timing](coach.png)

## Save and share a rule

**Save** stores the template in the current browser at the current local address. Use **Export JSON** and **Import** to move between ports, browsers or computers. Each map keeps separate Basic, Coach and Imported drafts. Importing or loading another template replaces that map's Imported draft. Save before reloading or closing.

Save the following as UTF-8 `banana.json`, click **Import** and **Run preview**. This is a complete three-column template. The integer `version` is the JSON schema version, currently `1`. Review custom column names, spot names and filters for private information before sharing.

```json
{
  "version": 1,
  "map": "de_inferno",
  "cutoff": 20,
  "fields": [
    {"id": "ct_banana_20s", "kind": "snapshot", "at": 20, "side": "CT", "life": "alive", "place": "Banana", "agg": "count"},
    {"id": "t_banana_20s", "kind": "snapshot", "at": 20, "side": "T", "life": "alive", "place": "Banana", "agg": "count"},
    {"id": "banana_diff_20s", "kind": "formula", "expr": "ct_banana_20s - t_banana_20s"}
  ]
}
```

## Export a batch

- The preview shows up to 200 rows. **Export table** includes all matching rows from successful demos. Identical files count once. A failed demo does not stop the batch. Check the success count and errors above the table.
- Use CSV for a quick check, Parquet for larger movement tables or Excel for a workbook with up to 1,048,575 data rows and a header. Keep `demo` and `round` for joins. Add `player_id`, `tick` and `event_id` where applicable. Event IDs are assigned before filtering and scoped to a demo and source event type.
- Detail tabs show nicknames by default and fall back to demo-specific IDs. IDs distinguish duplicate nicknames within a demo. Remove all name columns and review the remaining data before sharing an export.

**From source**, use an isolated Python 3.10 environment at the repository root. The synthetic demo and CSV use the standard library. Install the dependencies for raw demos, Parquet and Excel. Press Ctrl+C to stop the editor before running the independent export commands.

```sh
python -m pip install -r requirements-demo.txt
python -m cs2_feature_builder builder
python -m cs2_feature_builder features --example --template examples/coach-inferno.json --out practice
python -m cs2_feature_builder features ./matches --dataset grenades --weapon fire --from-s 5 --to-s 10 --out fire
python -m cs2_feature_builder features ./matches --dataset firsts --event hurt --format xlsx --out hits
python -m cs2_feature_builder features ./matches --template examples/general.json --format parquet --out rounds
```

**From the Windows package**, open PowerShell in the extracted folder and run the following. Replace `.\matches` with your local directory of Inferno demos.

```powershell
.\CS2-Feature-Builder.exe features .\matches --template .\examples\coach-inferno.json --format parquet --out .\inferno
```

The CLI accepts multiple paths and searches folders recursively. Round mode defaults to Nuke Basic and writes the four tables below. Full-period rules also produce `summary`. A match-only template produces only `summary`. Detail mode writes one table. Use separate output folders for separate runs because matching filenames are overwritten. Any failed input causes a nonzero exit code. See the [command reference](README.en.md).

## Rules and timing

Suppose you predict the winner 20 seconds after freeze end. **Known by 20 s** includes the Ramp count at that instant. **Known after 20 s** holds later results, such as the complete number of throws in a round that ends at 56 s. **When & why** records when each value became known or why it is missing. Click a value or dash in either results table to inspect it. Export keys stay the same. For full-period review use **Period totals** and the [six-round example](examples/periods.json).

![Round 3 ends at 14 s, so the 20 s count is blank](media/timing.png)

Snapshot and loadout reads exclude players explicitly flagged as team coaches. Dead competitors remain in the lineup. Older caches with more than five people on a side require the source demo to refresh affected observations. Unresolved lineup problems still leave the affected aggregates blank.

The [v1 JSON template](examples/nuke.json) targets 64-tick competitive 5v5 CS2 demos. Use 1–64 unique column names starting with an ASCII letter followed by letters, digits or underscores, up to 40 characters. Avoid Python keywords and reserved output columns such as `demo`, `map` and `round`. Templates can be up to 128 KiB. Use the same game version and coordinate system when comparing maps.

| Field kind | Definition |
| --- | --- |
| `snapshot` | `at` is 0–300 seconds after `round_freeze_end`, rounded to the nearest tick. CT and T use the current side at that tick, including after swaps. Filter by alive (default), dead or either, exact inventory name, armor, helmet, kit or minimum equipment value. Count, sum, mean, min or max across matching players. |
| `place` or `box` on a snapshot | `place: "Ramp"` matches the exact, possibly lingering `last_place_name`. A box uses inclusive world-coordinate limits `[xmin,xmax,ymin,ymax,zmin,zmax]`. The plot shows live positions across rounds from the first successful demo at the selected time. Dragging sets XY. Check Z to separate floors. Omitting both filters covers the map. |
| `interval` | Set `from_s` and `to_s` in 0–300 s. Count events or distinct actors, find the first time or sum raw HP damage. Counts and sums require the entire interval. |
| `trigger` | Select the first matching `on` event and a signed `offset` (−300 to 300 s). Apply snapshot filters independently. Availability is the later of the trigger and observation. |
| `link` | Match `then` after the first `on`, starting at the next tick and ending at the inclusive window limit or round end. Report occurrence or delay. Match actors, sides, victims or pairs. |
| `distance` | At the first matching enemy hit or kill, measure XYZ distance from attacker to victim or victim to nearest living teammate. Distance cannot establish visibility or a possible trade. |
| `region` | Within a selected range, sample living players every 0.25 s. Track first presence, observed entry or exit, returns, distinct players and total player-seconds. A death never counts as an exit. |
| `formula` | Reference at least one earlier column. Use 1–256 ASCII characters with numbers, parentheses, `+ - * /`, `== != < <= > >=`, `and or not`. Comparisons produce 1 or 0. `gear_diff` subtracts T equipment from CT equipment at freeze end. Missing inputs and division by zero stay blank. No function calls, attribute access or arbitrary code. |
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

## Troubleshooting

**Is parsing stuck?**

Check the current file, stage and elapsed time on the [progress bar](progress.png). The byte percentage covers the local file read. The remaining stages check the cache, identify live rounds, extract data, verify and save the cache, then prepare the preview. The parser has no per-tick percentage or ETA. First-time movement and projectile recovery can take longer. Expand the error summary if parsing did not finish.

**Why do I see a map mismatch or fields for the previous map?**

The editor attempts to read map names from demo headers. Check the map and reselect its Basic or Coach preset. Use `*` for mixed maps. Imported templates keep their explicit fields. Changing only `--map` on a supplied CLI template leaves labels such as `Ramp` intact.

**Why are there zero rows or blank values?**

Check that at least one demo succeeded. Clear the player, location and round filters and click **Full match**, then reapply filters individually. For round columns click a dash or check **When & why**. Labels are case-sensitive. Suggestions may come from warmup or another file. Keep missing observations separate from observed zeros.

**Can I use detail rows to predict an earlier outcome?**

Apply your own time controls. The round cutoff does not protect detail tables. Grenade effects, sale flags and exit times can come from the future. Negative times in bomb and item records refer to freeze time. Team totals repeat on each player's loadout row. Avoid summing them again. Item prices alone cannot establish net spending.

**Can I add a column to an earlier CSV?**

Keep the JSON and cache, append the field and rerun to export a new table. A CSV cannot recreate ticks or events that were never saved. Without the original demo, only rules supported by the available cache can be calculated.

## Credits and license

[LaihoE’s demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 reads raw demos. CS2 Feature Builder adds the local bilingual editor, map presets, round selection, event linking, region analysis, incremental cache, feature calculations, timing separation and table exports. The project code uses the MIT license. Retain the copyright and license notice when redistributing copies. See the [MIT license](LICENSE), [third-party notices](THIRD_PARTY.md) and [Windows build instructions](README.en.md#build-the-windows-package).
