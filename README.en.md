# CS2 Toolkit

[简体中文](README.md) · [Download ZIP](https://github.com/not44u/cs2-toolkit/archive/refs/heads/main.zip) · [Economy rules](cs2kit/economy.py) · [Demo exporter](cs2kit/demos.py)

**How much money will your team have next round if you force buy at 7–9?** Set the outcome, compare four buy plans for either side, and inspect each player's cash and inventory. A separate command exports local Counter-Strike 2 demos and summarizes purchase, death and round events.

The browser interface and CLI help are in Simplified Chinese. The guide below translates the controls. Both the simulator and the synthetic demo examples run offline with Python 3.10+ and its standard library.

![Four CT buy plans for the same round at 7–9](preview.png)

## Start the simulator

Download and extract the ZIP, or clone the repository. Run commands from the directory containing the `cs2kit` folder.

```sh
git clone https://github.com/not44u/cs2-toolkit.git
cd cs2-toolkit
python -m cs2kit economy
```

On Windows you can also double-click `Start.cmd`. Substitute `python3` or `py -3` if needed. The local server opens [127.0.0.1:18913](http://127.0.0.1:18913/). Use `--port 18914 --no-browser` to change the port and open the page manually. Press Ctrl+C in the terminal to stop.

## Try a round

1. Keep the 7–9 preset. Azure starts this scenario on CT with $11,150 across five players. You can edit each player's starting cash.
2. Select **CT 守时** (CT win on time), leave T on **全起** (full buy) and compare CT. Changing a card selects a plan without advancing the score.
3. Click **结算回合** (settle) to advance and see the ten player ledgers. **撤销回合** undoes a round. **重置** resets the preset.
4. Switch the outcome to **T 歼灭** (T eliminate CT) and compare the same purchases. The other outcomes are **CT 歼灭** (CT eliminate T), **CT 拆包** (defuse) and **T 引爆** (detonation).

| CT plan | Spend | Gear kept on timeout | Next cash on timeout | Next cash if eliminated |
| --- | ---: | ---: | ---: | ---: |
| 放掉 · Eco | $0 | $0 | $27,400 | $23,150 |
| 半起 · Half buy | $5,150 | $5,150 | $22,250 | $18,000 |
| 强起 · Force buy | $10,850 | $10,850 | $16,550 | $12,300 |
| 全起 · Full buy | $10,950 | $10,950 | $16,450 | $12,200 |

The four previews share one starting state and one outcome. Gear is valued at the configured purchase price. Each plan follows a shopping list and skips items the player cannot afford. A half buy spends at most half of a player's cash, capped at $1,500. The tool does not estimate the probability of winning a round.

The UI assumes the winning side survives, or both sides survive on timeout. A surviving T on timeout keeps equipment and receives no team loss bonus. The UI adds no kill rewards automatically. Refreshing clears the scenario. Regular halftime resets inventory and cash to $800 per player. At 12–12 the simulator uses repeating MR3 overtime with $10,000 per player per half. These are configurable assumptions that may differ by event or patch.

## Export and summarize local demos

Try these commands first. They read no game files and write nothing to disk.

```sh
python -m cs2kit demo --example
python -m cs2kit summary --example
```

The example has one purchase, one freeze end, one headshot death and one round end. The P250 costs $300 and was not refunded.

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

Player labels such as P01 only apply to one file. Exports omit original names and Steam IDs. A digest or event sequence may still link a file to a particular match. Check sharing rights before redistributing any replay data. The simulator does not import recordings automatically.

## Python examples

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
b2 = next(row for row in receipt.ledger if row["player"] == "B2")
assert b2["next"] == 6350 and b2["team"] == 0
assert "ak-47" in b2["kept"]
original = match.branch("before_buy")
assert original.by_name("B1")[1].cash == 5500
```

Read an export as a stream without the optional parser installed.

```python
from pathlib import Path
from cs2kit.demos import rows, summarize

for path in Path("exports").rglob("*.cs2kit-v1.jsonl.gz"):
    stats = summarize(rows(path))
    print(path.name, stats["events"]["round_end"], stats["purchases"]["kept_cost"])
```

## Verification and troubleshooting

```sh
python -m unittest discover -s tests -v
```

Tests run offline using synthetic inputs. If Python cannot import `cs2kit`, check that your current directory contains `cs2kit/__main__.py`. For a parser import error, install the optional dependency with the same interpreter you use for the CLI. For a busy port, choose another port and follow the URL printed in your terminal.

When [reporting an issue](https://github.com/not44u/cs2-toolkit/issues), include the Python version, a minimal synthetic example, and the expected and actual output. Remove personal paths and player identifiers.
