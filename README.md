# CS2 Toolkit

[简体中文](README.zh-CN.md) · [Quick start](#start-the-simulator) · [Control guide](README.en.md) · [Demo export](#export-and-summarize-local-demos) · [Download ZIP](https://github.com/not44u/cs2-toolkit/archive/refs/heads/main.zip)

**Compare CS2 buy decisions and review match demos offline.** Set a round outcome to see what each player can afford next round, or export purchases, kills and round events from local `.dem` files.

**You're down 7–9 on CT. What happens if you force buy and get wiped out?** In the included scenario, your team starts the next round with **$12,300**. If you buy nothing and lose the same way, you have **$23,150**. [Compare the two buys](#try-a-round) to see where the $10,850 went.

## Use cases

| Who | Question | How to use the toolkit |
| --- | --- | --- |
| Coaches and in-game leaders | Can we afford a full buy after a failed force? | [Compare four buy plans](#try-a-round), settle a loss, then check each player's cash and gear before the next buy. |
| AWP players | What do I keep if I save on T side and time expires? | [Run two branches](#save-the-awp-or-lose-it) with the same rifle purchase. Compare cash, loss bonus and retained equipment. |
| Teams reviewing a scrim | Who can drop a rifle without leaving the buyer short? | [Simulate a teammate drop](#buy-a-rifle-for-a-teammate) and inspect the buyer's and recipient's ledgers separately. |
| Demo analysts | Which demos have refunds or missing purchase details? | [Summarize a folder](#export-and-summarize-local-demos). Check `sold_count` and `unknown_count` before comparing spend. |
| Casters and educators | How can I explain a round without launching the game? | Choose the pistol or 7–9 preset, edit the starting cash and show the audience what changes after a defuse or timeout. |
| Developers | Can I build a report without parsing the same demo twice? | [Stream cached events](#read-a-batch-of-exports) into a Python script. Reuse an export when the original file content is unchanged. |

**Requirements** · Python 3.10+ and a browser for the simulator. Only raw demo parsing needs an [optional dependency](requirements-demo.txt).

**English / 简体中文** · Both the simulator and the demo export guide support English and Simplified Chinese. The first visit uses Chinese if your browser language is Chinese, and English otherwise. Select **English** or **中文** in the upper right to switch without resetting the score, edited cash or selected buys. The browser remembers your language for this local address when storage is available. Command-line help remains in Chinese. See the [English command reference](README.en.md#commands).

The simulator calculates the consequences of the outcome you choose. It does not predict wins or load a replay into the simulator automatically.

## Start the simulator

Download and extract the ZIP, or clone the repository. Run commands from the directory containing the `cs2kit` folder.

```sh
git clone https://github.com/not44u/cs2-toolkit.git
cd cs2-toolkit
python -m cs2kit economy
```

On Windows you can also double-click `Start.cmd`. Substitute `python3` or `py -3` if needed. The local server opens [127.0.0.1:18913](http://127.0.0.1:18913/). Use `--port 18914 --no-browser` to change the port and open the page manually. Press Ctrl+C in the terminal to stop.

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
