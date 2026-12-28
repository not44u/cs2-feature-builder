# CS2 Toolkit · English quick reference

[Full English README](README.md) · [简体中文](README.zh-CN.md) · [Use cases](README.md#use-cases)

Choose **English** or **中文** in the upper right of either tab. You can switch languages mid-round without losing your edits. The browser remembers the choice when local storage is available. Try the [7–9 exercise](README.md#try-a-round).

## Controls

| Simplified Chinese | English | What it does |
| --- | --- | --- |
| 回合经济 / Demo 导出 | Round economy / Demo export | Switch between the simulator and the CLI examples. |
| 手枪局 / 劣装防守 | Pistol round / Low CT funds | Load a 0–0 or 7–9 starting position. Changing the preset resets the scenario. |
| 购买方案对比 | Compare buy plans | Preview four plans for the selected side. Click a card to select it. |
| 下回合现金 | Next-round cash | Team cash after the outcome, including any halftime reset. |
| 本回合花费 | Spent | Cost of new purchases this round. |
| 保留装备价值 | Gear kept | Equipment carried into the next round at configured shop prices. |
| 结算回合 | Settle round | Apply the selected buys and result. |
| 上一回合收支 | Last round ledger | Review the ten player balances and purchases. |
| 撤销回合 / 重置 | Undo round / Reset | Step back once or restart the preset. Refreshing also clears the session. |

**Buy plans** · 放掉 = eco, 半起 = half buy, 强起 = force buy, 全起 = full buy.

**Outcomes** · CT 歼灭 = CT win by elimination, T 歼灭 = T win by elimination, CT 守时 = CT win on time, CT 拆包 = CT defuse, T 引爆 = T detonate the bomb.

## Commands

Run these from the repository root with Python 3.10 or later. Command-line help is in Simplified Chinese.

| Task | Command |
| --- | --- |
| Open the visual feature editor | `python -m cs2kit builder` |
| Export four synthetic tables | `python -m cs2kit features --example --out sample-output` |
| Extract with the Nuke template | `python -m cs2kit features ./matches --template examples/nuke.json --format xlsx` |
| Open the local simulator | `python -m cs2kit economy` |
| Choose a port and skip automatic browser launch | `python -m cs2kit economy --port 18914 --no-browser` |
| Preview synthetic events | `python -m cs2kit demo --example` |
| Check the summary format | `python -m cs2kit summary --example` |
| Install the optional demo parser | `python -m pip install -r requirements-demo.txt` |
| Export all unpacked demos under a folder | `python -m cs2kit demo ./matches --out exports` |
| Summarize each exported file | `python -m cs2kit summary exports` |
| Run the offline tests | `python -m unittest discover -s tests -v` |

For file formats, privacy considerations and sample Python code, see the [demo guide](README.md#export-and-summarize-local-demos) and [Python examples](README.md#python-examples).

## Build the Windows package

In a fresh Windows x64 Python 3.10 environment with `PYTHONPATH` unset, run the following from the repository root.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-windows.txt
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tools/build_windows.py
```

The script rebuilds `dist/CS2-Toolkit`, writes the portable ZIP and creates `dist/SHA256SUMS.txt`. Extract the ZIP before launching. For the optional browser test, install Playwright and Microsoft Edge in a separate test environment and run `python -m tests.browser_smoke` from the repository root.
