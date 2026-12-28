# CS2 Toolkit

**同一个 7 比 9 的局面，CT 强起和放掉，下回合能差多少钱？**

用十人经济模拟器比较不同购买方案，或从本地 CS2 录像提取购买、击杀和回合事件。两个工具都能离线使用，互相独立。

[English](README.md) · [适用场景](#适用场景) · [下载 ZIP](https://github.com/not44u/cs2-toolkit/archive/refs/heads/main.zip) · [经济规则](cs2kit/economy.py) · [录像格式](#录像导出与汇总) · [常见问题](#常见问题)

| 想做什么 | 从这里开始 | 运行条件 |
| --- | --- | --- |
| 对比放掉、半起、强起和全起 | `python -m cs2kit economy` | Python 3.10+ 和浏览器 |
| 没有录像，先看事件长什么样 | `python -m cs2kit demo --example` | Python 标准库 |
| 批量解析本地录像 | `python -m cs2kit demo matches --out exports` | 另装 [demoparser2](https://pypi.org/project/demoparser2/) |
| 统计爆头、购买与退购 | `python -m cs2kit summary exports` | Python 标准库和已有导出文件 |

**界面语言**　回合经济和 Demo 导出说明都支持简体中文和英文。首次打开时，中文浏览器默认显示简体中文，其他浏览器默认显示英文。点击右上角的 **中文** 或 **English** 即可切换，比分、已编辑的现金和购买方案都会保留。浏览器允许本地存储时，下次使用同一地址和端口打开会沿用你的选择。命令行帮助仍为中文。

![Azure 以 7 比 9 落后，CT 守时后四种方案的现金和保留装备对比](preview.zh-CN.png)

## 适用场景

| 使用者 | 想解决的问题 | 操作方法 |
| --- | --- | --- |
| 教练、指挥 | 强起输了，下一局还能不能全起？ | 在同一局面下[对比四种购买方案](#亲手试一局)，模拟被全歼后查看五人的现金和装备。 |
| 狙击手 | T 方超时保狙，为什么下回合现金更少？ | [比较保狙和阵亡](#超时前保狙还是阵亡)，把败补和保留的 AWP 分开计算。 |
| 战队复盘 | 谁适合给队友发枪？ | [模拟发枪](#发枪后模拟超时保枪)，分别检查购买者和收枪者的收支。 |
| 录像分析师 | 哪些比赛有退购或缺失信息，影响支出统计？ | [批量汇总录像](#录像导出与汇总)，先看每份录像的 `sold_count` 和 `unknown_count`。 |
| 解说、教学作者 | 如何演示拆包和守时的经济差别？ | 从手枪局或 7 比 9 开始，指定双方购买，切换结局查看四张对比卡。 |
| 工具开发者 | 如何复用已解析的事件？ | [逐条读取导出数据](#流式读取导出数据)，用 Python 生成自己的统计报表。 |

经济模拟和录像导出可分别使用。模拟器不会自动把 Demo 还原成一场对局。

## 快速开始

先安装 **Python 3.10 或更高版本**。下载 ZIP 并解压，或者在终端运行下面三行。后续命令都在含有 `cs2kit` 子目录的项目根目录执行。

```sh
git clone https://github.com/not44u/cs2-toolkit.git
cd cs2-toolkit
python -m cs2kit economy
```

Windows 用户可以直接双击 `Start.cmd`。如果本机使用 `py -3` 或 `python3`，请用它替换示例里的 `python`。模拟器无需安装 CS2、登录账号或安装第三方库。

浏览器会打开 [本机页面](http://127.0.0.1:18913/)。终端保持运行，按 Ctrl+C 退出。换端口或关闭自动打开浏览器时，可运行以下命令。

```sh
python -m cs2kit economy --port 18914 --no-browser
```

## 亲手试一局

1. 保留默认的 **7 比 9** 开局。Azure 是 CT，五人的现金合计 $11,150。首回合可以单独修改十人的初始现金。
2. 让 T 全起，选择 **CT 守时**。在「购买方案对比」中选 CT，四张卡片会按相同的回合结果试算。
3. 点击「强起」只会选中方案。点击「结算回合」才会推进比分，并生成每个人的收支明细。
4. 点击「撤销回合」，将结果改为 **T 歼灭**，比较同一笔支出在保枪和全员阵亡时的差别。也可以切换为比较 T 方。

### 默认局面的参考结果

以下金额均为 CT 五人合计，沿用初始现金与默认奖励，不计击杀。表中最后两列是两种不同的回合结果。

| CT 购买 | 本回合花费 | 守时成功后保留的装备价值 | 守时后下回合现金 | 被全歼后下回合现金 |
| --- | ---: | ---: | ---: | ---: |
| 放掉 | $0 | $0 | $27,400 | $23,150 |
| 半起 | $5,150 | $5,150 | $22,250 | $18,000 |
| 强起 | $10,850 | $10,850 | $16,550 | $12,300 |
| 全起 | $10,950 | $10,950 | $16,450 | $12,200 |

**怎么读这张表？** 强起守时后，CT 剩下 $16,550 现金，另外还带着价值 $10,850 的装备。若同样强起却被全歼，装备消失，现金变为 $12,300。装备按配置中的购入价估值，不能直接当作现金使用。模拟器不估算强起会把胜率提高多少。

### 结算规则与简化

- **购买**　放掉不购买。半起每人最多花初始现金的一半，且不超过 $1,500。强起和全起各有购物顺序，会跳过买不起的装备，因此结果有时相同。
- **奖励**　默认歼灭或守时胜方每人 $3,250，拆包或引爆胜方每人 $3,500。超时仍存活的 T 保枪但没有败补。默认下包后被拆，T 每人额外获得 $600。单人现金上限 $16,000。
- **换边与加时**　常规赛打完 12 回合换边，清空装备并将每人现金重置为 $800。12 比 12 后进入 MR3 加时，每个加时半场从 $10,000 开始。终局没有下一回合，对比栏用横线表示。
- **网页假设**　默认胜方全员生还，超时双方全员生还。网页不生成击杀明细。刷新会清空局面。要指定具体存活者、发枪、捡枪或击杀，请用下方 Python 接口。
- **版本差异**　价格和奖励采用项目预设。赛事规则及游戏补丁可能不同，可查阅 [ITEMS、RULES 与 KILL_REWARDS](cs2kit/economy.py) 并在自己的局面覆盖取值。

## 录像导出与汇总

### 没有录像也能试

```sh
python -m cs2kit demo --example
python -m cs2kit summary --example
```

这两条命令直接打印合成示例，不写文件。示例中 P01 购买 P250，随后爆头击杀 P02。汇总会显示一次购买、一次爆头、已知未退购金额 $300。

```json
{"tick": 157, "event": "player_death", "attacker": "P01", "user": "P02", "weapon": "p250", "headshot": true}
```

### 处理自己的录像

建议用虚拟环境安装可选依赖。命令中的 `matches` 是放置本地 `.dem` 文件的目录，也可直接指定单个文件。请自行解压 ZIP 或 RAR。

```sh
python -m pip install -r requirements-demo.txt
python -m cs2kit demo "./matches" --out exports
python -m cs2kit summary exports
```

单文件示例可替换上面的第二条命令。

```sh
python -m cs2kit demo "./matches/map 1.dem" --out exports
```

目录模式递归搜索。每份录像按内容摘要生成 `<sha256>.cs2kit-v1.jsonl.gz`。相同内容改名后也能复用已有结果。复用前检查文件头、事件数、类型及 tick 顺序，损坏的缓存会在成功解析后替换。原始录像保留在本地。

`summary` 每份导出文件打印一行 JSON，可传入整个导出目录或一个压缩结果文件。它只读取已经导出的记录，使用时不需要安装解析器。

| 汇总字段 | 口径 |
| --- | --- |
| `events` | 四种事件分别出现的次数 |
| `headshots` | 明确标为爆头的死亡事件数 |
| `purchases.kept_count` / `kept_cost` | 有非负价格且明确未退购的记录数和金额 |
| `purchases.sold_count` | 明确标为退购的记录数，不计入金额 |
| `purchases.unknown_count` | 无法判定未退购金额的记录数，例如缺失退购标记 |

> 原始录像可能包含热身、重开或不完整回合。汇总描述文件内事件，不自动还原正式比分，也不会把录像导入经济模拟器。

### 数据格式

每个压缩文件按 UTF-8 逐行存储 JSON。首行包含 `format`、`sha256`、`events`。其余行都有 `tick` 和 `event`，按 tick 升序排列。下表列出源录像允许时保留的其他字段。

| 事件 | 字段 | 含义 |
| --- | --- | --- |
| `round_freeze_end` | 无 | 冻结时间结束 |
| `item_purchase` | `user`, `weapon`, `cost`, `was_sold` | 购买及退购标记 |
| `player_death` | `attacker`, `user`, `weapon`, `headshot` | 攻击者、死亡者、武器和爆头标记 |
| `round_end` | `winner`, `reason` | 胜方与结束原因，具体值取决于录像 |

选手编号只在单个文件内有效。不同录像里的 P01 可能是不同的人。导出器不写出原始昵称或 Steam ID，但文件摘要和事件序列仍可能关联到原比赛。分享前请核对录像及导出内容的使用权限。

## Python 示例

### 超时前保狙还是阵亡

B1 有 $5,500，买 AWP 花掉 $4,750。两次都让 CT 守时成功，保留同样的购买记录和 B2 的存活状态，只改变 B1 是否活到回合结束。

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

| B1 的结局 | 下回合现金 | 其中的败补 | 保留装备 |
| --- | ---: | ---: | --- |
| T 方超时存活 | $750 | $0 | AWP |
| 超时前阵亡 | $2,150 | $1,400 | 无 |

阵亡后虽然多了 $1,400 现金，但按预设价格重新买一把 AWP 还差 $2,600。复盘保枪决策时，需要把库存和现金一起看。

### 发枪后模拟超时保枪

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
assert b2["next"] == 6350
assert b2["team"] == 0
assert "ak-47" in b2["kept"]
print(b2["actions"])
```

B1 为枪付款。B2 保留自己的 $6,050 并拿到 $300 击杀奖励。调用 `match.undo()` 会回到结算前、发枪后的状态。使用 `match.branch("before_buy")` 可以拿到购买前的独立副本。

### 流式读取导出数据

```python
from pathlib import Path
from cs2kit.demos import rows, summarize

for path in Path("exports").rglob("*.cs2kit-v1.jsonl.gz"):
    stats = summarize(rows(path))
    buys = stats["purchases"]
    print(path.name, stats["events"]["round_end"], buys["kept_cost"],
          buys["sold_count"], buys["unknown_count"])
```

## 常见问题

| 遇到的问题 | 处理方式 |
| --- | --- |
| `No module named cs2kit` | 切到项目根目录，确认当前目录下有 `cs2kit/__main__.py` |
| 浏览器空白或端口已占用 | 检查终端，改用 `--port 18914` 并打开终端打印的地址 |
| 无法导入 `demoparser2` | 用运行工具的同一个 Python 执行 `python -m pip install -r requirements-demo.txt` |
| 部分文件报错 | 查看终端中的文件名，确认录像完整且已解压。修复后重跑，正常缓存会复用 |
| 为什么两队换边后保留装备为零 | 换边清空了库存。对比栏以同一支队伍在下一回合的实际状态计数 |

## 测试与反馈

```sh
python -m unittest discover -s tests -v
```

测试使用合成事件和临时文件，无需网络、真实录像或可选依赖。规则变更或解析异常可在 [Issues](https://github.com/not44u/cs2-toolkit/issues) 提供 Python 版本、复现步骤、预期与实际输出。请优先附上最小合成示例，移除个人路径和参赛者身份信息。
