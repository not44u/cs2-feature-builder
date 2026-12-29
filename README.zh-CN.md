# CS2 Feature Builder

[English](README.md) · [v1.1 正式版 Windows x64 免安装包](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/CS2-Feature-Builder-v1.1-Windows-x64.zip) · [v1.1 版本说明](https://github.com/not44u/cs2-feature-builder/releases/tag/v1.1) · [示例模板](examples/nuke.json)

**自由定义特征，从 CS2 录像中提取数据，构建自己的数据集。**

**还想分析哪些数据？** 欢迎[在 GitHub Issues 留言](https://github.com/not44u/cs2-feature-builder/issues/new?title=%E5%88%86%E6%9E%90%E5%BB%BA%E8%AE%AE%20-%20)。一句话说说你想通过录像弄清的问题就行，也可以列出想导出的字段。请勿上传私人录像或真实选手 ID。

可按回合、投掷、击杀或伤害事件逐条导出。选择时间、区域、阵营和装备，组合条件、计算装备差或关联首杀与补枪。可预览并导出 CSV、Parquet 和 Excel。全程在本机运行，支持中英文切换。

![用合成的 Inferno 回合演示特征构建器](builder.zh-CN.png)

## v1.2 本地预览 10

在 Nuke 基础示例点「＋ 新增字段」，从「列名」选 `ct_outside_20s`，即可载入第 20 秒 CT 存活人数快照。「所属大区」为外场时，只能选外场、车库、油罐三个地点。精确标签选车库，就只统计 `Garage`。想看整张图的候选或输入自定义标签，选「全部标签」。

![合成示例中 Nuke 外场的三个精确标签](locations.zh-CN.png)

推荐名和自定义列名保留当前设置，预设会替换当前列的规则。改名后，后面公式里的引用会自动更新。编辑公式时可下拉插入已有列，明细页也可从下拉框勾选或取消输出列。

九张地图都能在「本图模板」里直接切换基础和教练两套示例。[查看九图模板索引](MAPS.md)。点击左侧公式字段或表格中的列名，查看每个输入的时间、地点、单位和一局算式。例如 `ct_banana_20s - t_banana_20s` 是第 20 秒香蕉道的存活人数差，结果为 2 表示 CT 比 T 多 2 人。

![合成回合中香蕉道的存活人数差](formula.zh-CN.png)

在「逐回合特征」选 Inferno，展开「新增字段指南 · 教练示例」，点「添加五个示例」，再运行预览。按钮会追加五列，并把特征截止提高到至少 30 秒。也可直接导入[十列教练模板](examples/coach.json)，导入的模板保留在独立的「已载入」草稿里。

![合成回合中前 30 秒从香蕉道出手的火](coach.zh-CN.png)

现有七类字段，首杀后补枪保留为事件关联快捷项。点选新增类型的列，右侧可看首份成功录像每局的结果、可用时刻和留空原因。详见[教练试用指南](PREVIEW.md)。上面的公开下载是 v1.1，尚不含新版规则。

「精确标签」支持直接下拉，也可以展开本区标签点选。逐回合页面首次读取录像会额外汇总整份录像的区域标签，后续复用本机缓存。批量预览合并所有成功录像的标签，可能包含热身地点。特征仍只计算正式回合的指定时刻。Nuke 示例的 `gear_diff` 会显示装备差的含义与一局实际算式。

地图、区域、物品、武器和回合号都可直接下拉选择。「新增字段指南」按选手快照、公式 / 条件组合、首杀后补枪分别演示输入和结果。[查看新增字段示例](guide.zh-CN.png)。

选中 `ct_banana_20s` 后点击「细分点位」。悬停看回合号和 XYZ，框选新增一列，可给点位取中文名，保存后在同一模板或「区域进出」复用。请对照录像确认掩体范围，目前没有树位、石板后或木板后的内置坐标。

选择录像时在本机识别地图。[Inferno](examples/inferno.json) 默认统计香蕉道、中路、公寓、B 包点等，[Nuke](examples/nuke.json) 保留铁板和外场，未内置的自定义地图默认统计全图存活人数、血量等。混选不同地图时使用[通用模板](examples/general.json)。切回原图可恢复该图的草稿，刷新或退出前请保存或导出 JSON。

把「地图」设为 `de_inferno`，展开「新增字段指南」，点「添加示例快照」。将「特征截止」调到 30 秒，预览中会出现 T 方第 30 秒中路存活人数。保持截止 20 秒时请去「截止后」查看。参阅[新增字段指南](FIELDS.zh-CN.md)了解每一列的含义、条件公式和补枪窗口。

新增移动轨迹、区域进出、雷包事件、装备快照和购买明细。所有明细表都可以指定回合。按[试用指南](PREVIEW.md)导入[铁板进出](examples/visits.json)或[装备快照](examples/loadouts.json)模板即可预览。上方 v1.1 公开下载仅含逐回合特征、道具投掷、击杀、伤害。

![合成回合中前 20 秒到达铁板的 CT](visits.zh-CN.png)

明细页默认显示游戏昵称。用「队员昵称」选人，输入起止秒数或点击 0–15、0–30、30–60 秒，再运行预览。计时从冻结结束起算，包含起止时间。昵称仅从原片读取到本机服务内存，磁盘缓存和模板筛选仍用录像内匿名编号。带昵称的导出表可识别队员，匿名分享前请取消昵称列、勾选 ID 列。已保存的模板仍按原有列名导出。

## 只看燃烧类道具

点「道具投掷」→「只看燃烧类」，勾选投掷秒数、事件 ID、选手 ID、阵营、投掷区域及 XYZ，运行预览后导出。[燃烧类模板](examples/fire.json) 同时包含燃烧瓶和燃烧弹。「击杀」和「伤害」支持按攻击者筛选，可查看双方位置、武器和命中部位。切换数据集时分别保留编辑状态。

![合成回合中的燃烧类道具筛选](grenades.zh-CN.png)

```sh
python -m cs2_feature_builder features --example --template examples/fire.json --out fire
python -m cs2_feature_builder features ./matches --dataset grenades --weapon fire --side CT --to-s 30 --columns demo,round,time_s,event_id,player_id,place,x,y,z
python -m cs2_feature_builder features ./matches --dataset kills --weapon ak47 --format parquet
python -m cs2_feature_builder features ./matches --dataset damage --place Ramp --format xlsx
```

每种事件单独导出一张同名表。批量分析建议勾选 `demo` 和 `event_id`。事件 ID 在筛选前生成，同一录像内每种事件的编号唯一。同一份录像的匿名选手 ID 可跨表关联。时间范围为冻结结束后的秒数，包含起止时点。道具投掷、击杀和伤害统计从冻结结束到已确认回合结束之间的事件。首次解析所选类别后，可直接利用缓存改筛选和勾选字段。

- 优先使用 `grenade_thrown`。如果整份录像没有正式回合内的投掷事件，预览版改用每个道具实体首次飞出的 tick，再读取该时刻的选手位置。`throw_source` 标明数据依据是投掷事件还是道具轨迹（`projectile`）。共用同一实体类型的两种火，通过同一回合、同一选手此前半秒内唯一的使用动作区分，无法区分时保留为 `fire`。只有动作但没有道具飞出时不计入投掷。投掷位置和标签属于投掷者，生效坐标来自起火或引爆事件。只在同回合、同选手、同类道具且 3 秒内（烟和诱饵弹为 10 秒）唯一对应时关联。无法确定则留空。持续时间还须有相同实体 ID 的结束事件。若以投掷时刻为预测截止点，请排除后续生效字段。
- 击杀表对应 `player_death`，包含攻击者不明的死亡。伤害表对应 `player_hurt`，保留游戏记录的原始伤害，可能超过剩余血量。距离为事件发生时双方的三维距离，单位为游戏世界坐标。缺失值留空。

## 先试 Nuke 铁板

1. 完整解压 [Windows 免安装包](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/CS2-Feature-Builder-v1.1-Windows-x64.zip)，双击 `CS2-Feature-Builder.exe` 或 `Start.cmd`，保留控制台窗口。无需另装 Python。程序未做数字签名，可用 PowerShell 运行 `Get-FileHash .\CS2-Feature-Builder-v1.1-Windows-x64.zip`，与 [SHA256SUMS.txt](https://github.com/not44u/cs2-feature-builder/releases/download/v1.1/SHA256SUMS.txt) 核对。
2. [特征构建器](http://127.0.0.1:18913/) 默认显示 6 个合成回合。第 1 局冻结结束 20 秒时，CT 铁板有 2 人，外场恰好 1 人。点 `setup` 查看条件 `ct_ramp >= 2 and ct_outside == 1`。第 2 局铁板有 0 名 CT，第 3 局已提前结束，人数留空。
3. 选中 `ct_ramp` 后点「复制」，给新列改名。在右侧位置预览上拖出 XY 框，调整 Z 高度后点「运行预览」。比较三维框与标签统计的差异。新增公式时，可点击前面的列名插入引用。
4. v1.1 需先填写地图名，本地预览会自动识别。混合地图用 `*`。点击「选择录像」，一次可选多个已解压的 `.dem`。查看错误提示和有效局数，选表及格式后点「导出当前表」。预览最多 200 行，导出包含所有成功解析的录像，内容相同的文件只计一次。
5. 「保存」把模板保存在浏览器的当前本地地址下。「导出 JSON」只分享字段规则。「导入」会先校验再载入。编辑后重新预览。使用完毕，在控制台按 Ctrl+C 退出。

## 从源码提取

在仓库根目录运行。推荐 Python 3.10 及以上版本并使用独立虚拟环境。合成示例和 CSV 导出仅需标准库。解析录像及导出二进制表格前安装依赖。

```sh
python -m pip install -r requirements-demo.txt
python -m cs2_feature_builder builder
python -m cs2_feature_builder features --example --out sample-output
python -m cs2_feature_builder features ./matches --template examples/nuke.json --format parquet --out round-output
```

免安装版可把 `python -m cs2_feature_builder` 换成 `.\CS2-Feature-Builder.exe`。命令 `features` 可接多个文件或目录，递归查找录像，支持 `csv`、`parquet`、`xlsx`。逐回合模式会在 `--out` 下写入四张表，覆盖同名文件，建议分目录保存。单个文件出错时继续处理其他文件，最终返回非零退出码。

## 字段与时间口径

[示例 JSON](examples/nuke.json) 面向每秒 64 tick 的 CS2 竞技 5v5 录像。本地预览 10 的模板上限为 128 KiB，可定义 1 到 64 个字段。列名须唯一，以英文字母开头，只含英文字母、数字和下划线，最多 40 个字符。

| 字段 | 如何计算 |
| --- | --- |
| 选手快照 `snapshot` | 从 `round_freeze_end` 起算 0 到 300 秒，取最近 tick。按该时点实际 CT/T 判断，换边后自动更新。可筛选存活（默认）、阵亡或全部，按背包物品全名、护甲、头盔、拆弹器和最低装备价值过滤。支持人数、合计、平均、最小值、最大值。 |
| 区域 | `place` 精确匹配游戏上报的 `last_place_name`。Nuke 铁板对应 `Ramp`，外场对应 `Outside`，离开后标签可能暂时保留。严格三维框 `box` 使用世界坐标 `[X下限,X上限,Y下限,Y上限,Z下限,Z上限]`，含边界。散点展示首份成功录像在选定时刻各回合的存活选手，拖框后可用 Z 区分上下层。不选区域即全图。 |
| 时间区间统计 `interval` | 选 0–300 秒内的起止时间，含边界。统计次数、行动者去重人数、首次发生秒数或原始生命伤害总和。计数和合计要求完整区间。 |
| 事件触发快照 `trigger` | 选首次匹配事件，填 −300 至 300 秒偏移，独立设置快照筛选。可用时点取事件和观察时刻中较晚者。 |
| 事件关联 `link` | 首次匹配后从下一 tick 到窗口末端或局末，按行动者、阵营、受害者或双方组合查后续事件，输出是否发生或间隔秒数。 |
| 空间关系 `distance` | 首次匹配的敌我伤害或击杀中，取攻击者到受害者或受害者到最近存活队友的 XYZ 距离。无法据此判断视野和能否补枪。 |
| 区域行为 `region` | 每 0.25 秒取存活位置，统计首次在场、进入、离开、返回次数、去重人数或累计人秒。死亡不算离开。 |
| 公式 `formula` | 支持前面定义的字段、数字、括号、`+ - * /`、`== != < <= > >=`、`and or not`。条件成立记 1，否则记 0。`gear_diff` 是冻结结束时 CT 装备总值减去 T 装备总值。缺输入或除以 0 时留空。不支持调用函数、访问属性或执行代码。 |
| 补枪 `trade` | 从当局第一次敌我击杀起，在指定窗口（0.1 到 60 秒，含边界）内，受害者的队友击杀首杀者记 1，以补枪时间为可用时点。否则记 0，到窗口关闭或本局结束才可确定。没有首杀则留空。 |

事件可选投掷、敌我伤害、敌我击杀、下包成功和拆包成功。阵营始终指行动方，伤害和击杀的地点可按攻击者或受害者选择，投掷取出手地点。位置可选精确标签或三维框。首次观测一旦确认，后续提前结束也不会抹掉结果。缺触发、无后续匹配、无存活队友和回看越过开局分别记录为 `no_event`、`no_followup`、`no_ally`、`before_freeze`。

四张表用 `demo`（录像内容 SHA-256）、`map`、`round` 关联。训练时请排除标识列，按录像分组划分训练集与测试集。

| 导出表 | 含义 |
| --- | --- |
| `features` 特征 | 只含冻结结束后截止时刻 `cutoff` 已知的数值。阵营快照完整且无人符合条件时，人数和合计为 0，平均、最大和最小留空。 |
| `later` 截止后 | 晚于截止时间才知道的值，包括引用晚到字段的公式。不要用于截止前的预测。 |
| `timing` 可用时点 | 每个字段每局一行，记录相对冻结结束的可用时间或窗口关闭时间 `available_s` 和状态。`ended` 表示回合已结束，`missing_tick` 表示阵营人数不全、时点缺失或回合计数不符。另有 `incomplete`（回合不完整）、`unknown`（缺属性）、`empty`（空集合）、`no_opening`（无首杀）、`missing_input`（缺输入）、`math_error`（运算无效）、`later`（晚到）、`ok`（有效）。 |
| `outcomes` 回合结果 | 胜方和从冻结结束到回合结束的秒数，不能被公式引用。 |

跳过热身冻结事件。回合计数回退时，从该局起采用重开后的记录。无法确认回合结束时保留空值。做固定时刻预测时，应事先决定如何处理该时刻之前已结束的回合。

## 本地缓存与隐私

页面只将所选文件传给本机环回服务。浏览器单文件上限 8 GiB，按文件顺序处理，需留出一份录像的临时磁盘空间。解析后会移除临时副本。请只打开可信来源的录像。默认缓存目录为 `~/.cs2-feature-builder/cache`，保留回合边界、所选时点的选手属性及按需提取的匿名事件、轨迹与装备快照。缓存属于本地比赛数据，应妥善保管。逐回合表中不写入姓名、路径或 Steam ID，但内容摘要仍可能关联到具体比赛。

修改筛选、聚合和公式可以复用同一时点的快照。增加时间点时只补读缺少的 tick。若输入齐全，命令行 `features` 可直接读取可信的 `<sha256>.cs2cache.gz`。缓存不全、损坏或过期时，请重新选择原始录像。已有的 v1 快照缓存会在原位置复用。可用命令行 `--cache` 或环境变量 `CS2FB_CACHE` 指定缓存目录。删除缓存只会丢弃中间结果。

## 署名与许可

原始录像由 [LaihoE 的 demoparser2](https://github.com/LaihoE/demoparser) 0.42.2 解析。本项目提供双语编辑器、回合筛选、增量缓存、特征计算、可用时点分离和表格导出。详见 [MIT 许可证](LICENSE)、[第三方声明](THIRD_PARTY.md) 和 [Windows 构建步骤](README.en.md#build-the-windows-package)。
