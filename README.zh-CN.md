# CS2 Toolkit

[English](README.md) · [Windows x64 免安装包](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/CS2-Toolkit-v1.0-Windows-x64.zip) · [v1.0 版本说明](https://github.com/not44u/cs2-toolkit/releases/tag/v1.0) · [示例模板](examples/nuke.json) · [回合经济](#亲手试一局)

**把本地 CS2 录像变成逐回合数据，每回合一行。** 选择时间、区域、阵营和装备，组合条件、计算装备差或关联首杀与补枪。可预览并导出 CSV、Parquet 和 Excel。全程在本机运行，支持中英文切换。

![用合成的 Nuke 回合演示特征构建器](builder.zh-CN.png)

## 先试 Nuke 铁板

1. 完整解压 [Windows 免安装包](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/CS2-Toolkit-v1.0-Windows-x64.zip)，双击 `CS2-Toolkit.exe` 或 `Start.cmd`，保留控制台窗口。无需另装 Python。程序未做数字签名，可用 PowerShell 运行 `Get-FileHash .\CS2-Toolkit-v1.0-Windows-x64.zip`，与 [SHA256SUMS.txt](https://github.com/not44u/cs2-toolkit/releases/download/v1.0/SHA256SUMS.txt) 核对。
2. [特征构建器](http://127.0.0.1:18913/builder) 默认显示 6 个合成回合。第 1 局冻结结束 20 秒时，CT 铁板有 2 人，外场恰好 1 人。点 `setup` 查看条件 `ct_ramp >= 2 and ct_outside == 1`。第 2 局铁板有 0 名 CT，第 3 局已提前结束，人数留空。
3. 选中 `ct_ramp` 后点「复制」，给新列改名。在右侧位置预览上拖出 XY 框，调整 Z 高度后点「运行预览」。比较三维框与标签统计的差异。新增公式时，可点击前面的列名插入引用。
4. 在「地图」中填写实际地图名，混合地图用 `*`。点击「选择录像」，一次可选多个已解压的 `.dem`。查看错误提示和有效局数，选表及格式后点「导出当前表」。预览最多 200 行，导出包含所有成功解析的录像，内容相同的文件只计一次。
5. 「保存」把模板保存在浏览器的当前本地地址下。「导出 JSON」只分享字段规则。「导入」会先校验再载入。编辑后重新预览。使用完毕，在控制台按 Ctrl+C 退出。

## 从源码提取

在仓库根目录运行。推荐 Python 3.10 及以上版本并使用独立虚拟环境。合成示例、CSV 和经济模拟仅需标准库。解析录像及导出二进制表格前安装依赖。

```sh
python -m pip install -r requirements-demo.txt
python -m cs2kit builder
python -m cs2kit features --example --out sample-output
python -m cs2kit features ./matches --template examples/nuke.json --format parquet --out round-output
```

免安装版可把 `python -m cs2kit` 换成 `.\CS2-Toolkit.exe`。命令 `features` 可接多个文件或目录，递归查找录像，支持 `csv`、`parquet`、`xlsx`。每次会在 `--out` 下写入四张表，覆盖同名文件，建议分目录保存。单个文件出错时继续处理其他文件，最终返回非零退出码。

## 字段与时间口径

[示例 JSON](examples/nuke.json) 面向每秒 64 tick 的 CS2 竞技 5v5 录像。模板上限 32 KiB，可定义 1 到 64 个字段。列名须唯一，以英文字母开头，只含英文字母、数字和下划线，最多 40 个字符。

| 字段 | 如何计算 |
| --- | --- |
| 选手快照 `snapshot` | 从 `round_freeze_end` 起算 0 到 300 秒，取最近 tick。按该时点实际 CT/T 判断，换边后自动更新。可筛选存活（默认）、阵亡或全部，按背包物品全名、护甲、头盔、拆弹器和最低装备价值过滤。支持人数、合计、平均、最小值、最大值。 |
| 区域 | `place` 精确匹配游戏上报的 `last_place_name`。Nuke 铁板对应 `Ramp`，外场对应 `Outside`，离开后标签可能暂时保留。严格三维框 `box` 使用世界坐标 `[X下限,X上限,Y下限,Y上限,Z下限,Z上限]`，含边界。散点展示首份成功录像在选定时刻各回合的存活选手，拖框后可用 Z 区分上下层。不选区域即全图。 |
| 公式 `formula` | 支持前面定义的字段、数字、括号、`+ - * /`、`== != < <= > >=`、`and or not`。条件成立记 1，否则记 0。`gear_diff` 是冻结结束时 CT 装备总值减去 T 装备总值。缺输入或除以 0 时留空。不支持调用函数、访问属性或执行代码。 |
| 补枪 `trade` | 从当局第一次敌我击杀起，在指定窗口（0.1 到 60 秒，含边界）内，受害者的队友击杀首杀者记 1，以补枪时间为可用时点。否则记 0，到窗口关闭或本局结束才可确定。没有首杀则留空。 |

四张表用 `demo`（录像内容 SHA-256）、`map`、`round` 关联。训练时请排除标识列，按录像分组划分训练集与测试集。

| 导出表 | 含义 |
| --- | --- |
| `features` 特征 | 只含冻结结束后截止时刻 `cutoff` 已知的数值。阵营快照完整且无人符合条件时，人数和合计为 0，平均、最大和最小留空。 |
| `later` 截止后 | 晚于截止时间才知道的值，包括引用晚到字段的公式。不要用于截止前的预测。 |
| `timing` 可用时点 | 每个字段每局一行，记录相对冻结结束的可用时间或窗口关闭时间 `available_s` 和状态。`ended` 表示回合已结束，`missing_tick` 表示阵营人数不全、时点缺失或回合计数不符。另有 `incomplete`（回合不完整）、`unknown`（缺属性）、`empty`（空集合）、`no_opening`（无首杀）、`missing_input`（缺输入）、`math_error`（运算无效）、`later`（晚到）、`ok`（有效）。 |
| `outcomes` 回合结果 | 胜方和从冻结结束到回合结束的秒数，不能被公式引用。 |

跳过热身冻结事件。回合计数回退时，从该局起采用重开后的记录。无法确认回合结束时保留空值。做固定时刻预测时，应事先决定如何处理该时刻之前已结束的回合。

## 本地缓存与隐私

页面只将所选文件传给本机环回服务。浏览器单文件上限 8 GiB，按文件顺序处理，需留出一份录像的临时磁盘空间。解析后会移除临时副本。请只打开可信来源的录像。默认缓存目录为 `~/.cs2kit/cache`，保留回合边界、所选时点的选手属性及按需提取的匿名击杀关联。缓存属于本地比赛数据，应妥善保管。逐回合表中不写入姓名、路径或 Steam ID，但内容摘要仍可能关联到具体比赛。

修改筛选、聚合和公式可以复用同一时点的快照。增加时间点时只补读缺少的 tick。若输入齐全，命令行 `features` 可直接读取可信的 `<sha256>.cs2cache.gz`。缓存不全、损坏或过期时，请重新选择原始录像。旧版事件导出不含位置快照。可用命令行 `--cache` 或环境变量 `CS2KIT_CACHE` 指定缓存目录。删除缓存只会丢弃中间结果。

## 署名与许可

原始录像由 [LaihoE 的 demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 解析。本项目提供双语编辑器、回合筛选、增量缓存、特征计算、可用时点分离、表格导出和经济模拟器。详见 [MIT 许可证](LICENSE)、[第三方声明](THIRD_PARTY.md) 和 [Windows 构建步骤](README.en.md#build-the-windows-package)。

## 其他工具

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

Windows 用户双击 `Start.cmd` 后，点击右上角「回合经济」。如果本机使用 `py -3` 或 `python3`，请用它替换示例里的 `python`。模拟器无需安装 CS2、登录账号或安装第三方库。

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
