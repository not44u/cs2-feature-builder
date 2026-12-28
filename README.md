# CS2 Toolkit

用同一套本地工具复盘经济和整理录像。十名选手各自保留现金、护甲与武器。你指定回合结果，页面计算下一局每个人能花多少钱。录像导出器单独运行，无需启动网页或游戏。

**Python 3.10+** · 在仓库根目录运行 · 网页仅使用 Python 标准库

## 试算一局

```sh
python -m cs2kit economy
```

Windows 也可以双击 `Start.cmd`。默认打开 [本机页面](http://127.0.0.1:18913/)。可用 `--port 18914 --no-browser` 换端口或关闭自动打开。用 Ctrl+C 退出。

从 7 比 9 的示例开始。让 CT 强起、T 全起，选择 CT 守时。下一回合仍然存活的 T 会保留武器，但没有超时败补。撤销回合，把 CT 改为放掉，再比较两次的下回合现金。

![虚构的 Azure 和 Ember 两队在第 17 回合守时结束后的现金与装备](preview.png)

网页按选定结果结算。默认胜方全员生还，超时双方全员生还，不推测击杀分布。刷新清空本页局面。购买方案是示范用购物清单。规则采用可调整的 MR12 和 MR3 加时配置，价格和奖励可能随补丁变化，具体取值见 [经济规则](cs2kit/economy.py)。

### 自定义击杀、发枪与存活者

```python
from cs2kit.economy import RoundEvent, example_match, simulate_round

s = example_match()
s.buy_for("t", "B1", "ak-47", give_to="B2")
receipt = simulate_round(s, RoundEvent(
    time_expired=True,
    kills=[("B2", "A1", "ak-47")],
    surviving=["A2", "B2"],
))
print(receipt.ledger[6])  # B2 的收支明细
s.undo()
```

`simulate_round` 以调用时的状态为撤销点。可在购买前调用 `s.save_checkpoint()`，用 `s.branch()` 取得独立副本。该工具只计算给定事件的后果。

## 从 Demo 导出事件

无需录像即可预览四条合成事件。

```sh
python -m cs2kit demo --example
```

解析真实录像时安装可选依赖 [demoparser2](https://pypi.org/project/demoparser2/)，将命令中的路径改为本地单个 `.dem` 或存放录像的目录。目录模式递归搜索，压缩包请先自行解压。

```sh
python -m pip install -r requirements-demo.txt
python -m cs2kit demo "./matches" --out exports
```

- 每份录像输出一个按文件内容 SHA-256 命名的 `.jsonl.gz`。首行是格式版本、摘要和事件总数，后续行按 tick 排序。重复输入复用已通过结构检查的输出。原始文件不变。
- 导出冻结结束、击杀、购买和回合结束。购买事件保留 `was_sold`（如有），统计支出时请区分退购。原始事件可能涵盖热身、暂停和重开。事件条数不能直接当作正式比赛回合数。
- 选手用每份录像内的 P01、P02 等代号表示。不会写出原始昵称或 Steam ID。文件摘要和事件序列仍可能用于关联，分享前请自行核对数据权限。仓库不附带真实录像。
- 部分文件解析失败时在终端显示错误，批次返回非零退出码。页面中的 Demo 标签展示示例和命令，不接收文件上传。

## 测试

```sh
python -m unittest discover -s tests -v
```

测试使用合成事件与临时文件，无需网络、录像或额外依赖。
