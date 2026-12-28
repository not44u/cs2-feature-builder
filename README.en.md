# CS2 Toolkit · English quick reference

[Full English README](README.md) · [简体中文](README.zh-CN.md) · [Use cases](README.md#use-cases)

The local simulator uses Chinese labels. Keep this page open beside the browser to follow the [7–9 exercise](README.md#try-a-round).

## Controls

| In the browser | English | What it does |
| --- | --- | --- |
| 回合经济 / Demo 导出 | Round economy / Demo export | Switch between the simulator and the CLI examples. |
| 手枪局 / 劣装防守 | Pistol round / Under-equipped CTs | Load a 0–0 or 7–9 starting position. Changing the preset resets the scenario. |
| 购买方案对比 | Compare buys | Preview four plans for the selected side. Click a card to select it. |
| 下回合现金 | Next-round cash | Team cash after the outcome, including any halftime reset. |
| 本回合花费 | Round spend | Cost of new purchases this round. |
| 保留装备价值 | Retained gear value | Equipment carried into the next round at configured shop prices. |
| 结算回合 | Settle round | Apply the selected buys and result. |
| 上一回合收支 | Last round ledger | Review the ten player balances and purchases. |
| 撤销回合 / 重置 | Undo / Reset | Step back once or restart the preset. Refreshing also clears the session. |

**Buy plans** · 放掉 = eco, 半起 = half buy, 强起 = force buy, 全起 = full buy.

**Outcomes** · CT 歼灭 = CT eliminate T, T 歼灭 = T eliminate CT, CT 守时 = CT win on time, CT 拆包 = defuse, T 引爆 = detonation.

## Commands

Run these from the repository root with Python 3.10 or later.

| Task | Command |
| --- | --- |
| Open the local simulator | `python -m cs2kit economy` |
| Choose a port and skip automatic browser launch | `python -m cs2kit economy --port 18914 --no-browser` |
| Preview synthetic events | `python -m cs2kit demo --example` |
| Check the summary format | `python -m cs2kit summary --example` |
| Install the optional demo parser | `python -m pip install -r requirements-demo.txt` |
| Export all unpacked demos under a folder | `python -m cs2kit demo ./matches --out exports` |
| Summarize each exported file | `python -m cs2kit summary exports` |
| Run the offline tests | `python -m unittest discover -s tests -v` |

For file formats, privacy considerations and sample Python code, see the [demo guide](README.md#export-and-summarize-local-demos) and [Python examples](README.md#python-examples).
