# 战术分析与数据集 · v1.3 本地预览 5

[English](#english) · [中文首页](README.zh-CN.md) · [原有字段指南](FIELDS.zh-CN.md)

完整解压后打开 `CS2-Feature-Builder.exe`。保持终端打开，切换到中文。默认的 Inferno 六局演示完全由合成数据构成。示例动作和坐标用于演示不同的数据表，不能推断真实比赛路线。旧版各个单表和公式页面保留在「经典 Tag」。[2D 地图与框选区域](TACTICAL.md) 可以查看本机雷达并将区域转成新字段。下方工作区截图来自预览 2，预览 3 的顶栏已增加地图入口。

## 选择一整局或整场

在「道具投掷」「行动时间线」「移动路线」「交火记录」或「雷包行动」中，点问句左边的「自定义秒数」。改选「整小局」后选择局号，也可以选「整场比赛」。点「开始分析」查看明细。每小局的开局指冻结结束，结尾取该局的实际结束。转为训练数据时请重新检查预测截止时间，复盘页选择的局号不会限制训练集。

要比较每局的次数或做整场去重，打开[经典 Tag 新增字段指南](FIELDS.zh-CN.md#整小局与整场比赛)。旧版在运行时，新程序会改用空闲的本地端口。请检查新页面顶栏的预览版本号，跨端口复用模板时请先导出 JSON。

## 先从一名队员开始

![合成队员行动时间线](media/workspaces.zh-CN.png)

1. 打开「战术分析 → 行动时间线」。在结果上方选 Player 06。时间按冻结结束算起。第 1 局在 7.0625 秒从 B 包点投出燃烧瓶，8 秒掉包。点「移动路线」只看区域变化。
2. 点「道具投掷」，默认筛选 5–20 秒、双方、全部出手位置、燃烧瓶和燃烧弹。6 局共有 6 条记录。指定地点筛选出手位置。改参数后点「开始分析」。复盘 CSV 导出所有匹配行，打印只含当前页。使用真实录像时，分享前勾选「使用匿名编号」并复查内容。
3. 点「首杀补枪」。合成数据中有 5 局可判定，其中 3 局及时补枪。另 1 局没有首杀。点「事件关联」，可统计第一次对敌造成伤害后 5 秒内同一队员是否击杀敌人。选「同一攻防组合」还能要求双方身份都一致。
4. 选「组合条件」再切换 Nuke。默认条件是开局 20 秒 CT 铁板至少 2 人、CT 外场正好 1 人。六个演示回合中第 1、5、6 局符合。第 3 局在 14 秒结束，无法观测。可以组合 1–6 个人数条件，选择全部或任一成立。任一输入缺失时整条条件留空。
5. 表格上方可以选择胜方或回合。按胜方对比事件时显示记录占比，站位及装备显示对应均值，条件显示各组成立比例。这些统计只能说明样本内的关联。

位置来自 `last_place_name`。只有同一回合、同一队员、同一阵营且间隔恰为 0.25 秒的两条存活采样发生已知标签变化时，才生成「从 A 移动到 B」。时间是首次观测到新标签的时间。标签可能滞后，也可能覆盖多处掩体。缺帧不连线，无法从粗略的 B 包点标签推断后点、棺材位等精确点位。可在经典 Tag 用[地图选点](TACTICAL.md#在地图上选楼层和位置)单独定义要统计的区域。

## 用同一问题导出训练样本

「经典 Tag」保留每小局的记录，便于检查提前结束和超过截止时间的情况。「数据集构建」只保留预测时仍在进行的回合。两处都能用「何时知道 / 为何留空」检查数值何时确定。用[合成示例对照三张表](FIELDS.zh-CN.md#读懂结果表)。

![逐回合、逐队员和坐标表](media/dataset.zh-CN.png)

回到 Inferno 的「道具投掷」，保持 5–20 秒，点「转换为机器学习数据」。此时训练事件表只有 **5 条**。因为第 3 局提前结束，20 秒预测时不再是可用样本。若该回合符合筛选的火在 7 秒已经投出，仍然只能留在复盘。转换复制问题本身，队员、回合、胜负等结果区筛选不会传入训练数据。整局事件、补枪和关联问题默认建议 20 秒截止，可手动调整。

勾选其他数据表并点「预览数据集」。展开「逐回合规则与快捷特征」可以追加指定时间的装备差、血量中位数及总体标准差、坐标中心及总体标准差、对敌伤害和 CT 伤害占比、投掷频率。统计时间固定在添加时，修改预测截止时间不会改写已有规则。需要精细筛选或跨字段计算时点「编辑字段和公式」，完成后直接切回「数据集构建」。公式缺失输入或除零会留空。可随时导出 JSON 模板，并在新会话导入。

| 表 | 每行代表 | 计算口径 |
|---|---|---|
| features | 每份录像的一个有效回合 | 截止时已知的快照、公式、事件关联等。人数与装备差均按 CT 减 T |
| players | 一名可观测队员在一局的汇总 | 已记录的对敌伤害、击杀、投掷、首次对敌伤害、采样数与相邻 0.25 秒采样的水平位移总和 |
| positions | 一名存活队员的采样 | XYZ、生命值、水平速度和持包状态，间隔可选 0.25、0.5、1、2、5 秒 |
| events | 一次动作 | 投掷、伤害、击杀或雷包动作。过滤攻击者或出手者位置，首次交火先选每局首次再筛选 |
| transitions | 一次标签变化 | 保留前后标签和两次 XYZ，地点按到达标签筛选 |
| grid | 每个采样时刻的一个已占用立方格 | 原点固定为世界坐标零点，格边长 64、128、256、512 游戏单位。按坐标除以格宽后向下取整，分阵营统计，缺行不能当作零人 |
| labels | 当局胜负 | CT 胜为 1，T 胜为 0，未知为空 |
| timing | 一项逐回合特征的时点审核 | 值可用的秒数和状态，可能包含截止后的信息，禁止送入模型 |

- 预测时点为冻结结束后的秒数。只纳入确认在该时刻之后结束的回合，未确认结束单列统计。明细只取从冻结结束至截止时刻的观测，端点包含。额外的时间、地点、阵营筛选只作用于事件与地点变化。投掷只含出手信息，避免混入后续生效或结束时间。逐回合特征若超时，数值留空，时点状态保存在独立审核表。
- 确认无人或没有记录到事件可为 0。未知、不可计算及尚不可用为缺失值。记录不完整会低估累计伤害、路程与人数。勾选附加数值编码会保留原列，另生成 CT 标记和可用坐标除以 1024 的缩放值。不同地图和版本需分开校准。
- 导出 ZIP 支持 Parquet、CSV 和 Excel，另含 `schema.json`、双语 `data_dictionary.csv`、`metadata.json`、`template.json` 和含 pandas 读取代码的 README。CSV 采用带 BOM 的 UTF-8。Excel 每张表最多 1,048,575 行数据。长轨迹优先选 Parquet。运行读取示例前请先完整解压 ZIP。
- 录像编号 D001 等仅在这次导出内有效，多份文件按编号分目录。相同内容在一个批次内去重。匿名队员编号只在同一份录像内关联。用 `demo`、`map`、`round` 三列关联胜负。勿将编号、标签、审核表或元数据当作模型特征。按真实比赛分组划分训练和测试，再拟合预处理参数。同一场的不同地图需另行分到同组。
- 切换工作区可复用已有缓存。缺少的快照或事件表会要求使用原始录像。批量文件较多时可分批处理，预览只展示前 100 行，ZIP 会包含全部匹配行。复盘昵称只在本地进程和自选的复盘导出里使用。自定义字段名、点位名与配方也可能包含敏感信息，分享前请检查。

## English

Use **When & why** to check when a field could be known and why it is blank. Classic Tag retains early finishes for review. Dataset builder keeps only rounds still live at the prediction cutoff. To select a precise spot, open a field in Classic Tag, choose **Choose on map**, select a floor and click or drag. Return to Dataset builder to include the edited field.

### Full periods

In a time-based review question choose **Full round** and a round number, or **Full match**. In Classic Tag detail tables, blank times cover the selected round. No round filter means all rounds. Full match clears both times and the round filter.

For counts, use **Classic Tag → Round features → + Full round** or **+ Full match**. Import [periods.json](examples/periods.json) and run the preview. The six synthetic rounds each contain two fire throws, including the 14-second third round. There are 12 throws by two distinct players across the match. **Period totals** lets you preview and export a single round, all per-round rows, match totals or both.

![Per-round and match-wide grenade counts](media/periods.png)

Interval and region fields accept `"period":"round"` or `"period":"match"` in place of both second bounds. Each live interval starts at freeze end and includes events at the recorded round end. Warmup and intermissions are excluded. First times use the indicated round's clock. Distinct player counts use the union of IDs across rounds in each demo. A detected gap in round numbers or an unconfirmed end leaves the match result blank. A recording truncated exactly between rounds can look complete. The review-only `summary` table supports CSV, Parquet and Excel. Match results cannot feed round formulas or training data. Prediction cutoffs still apply to round fields.

If an older preview is running, automatic launch picks an available local port. Check the version badge in the new tab. Export JSON to move a saved template between ports.

Choose **Tactical analysis** for readable actions, **Dataset builder** for numerical observations and **Classic Tag** for the original tables, custom XYZ regions and formulas. Run the extracted executable and leave its console open. The opening six rounds are synthetic. The screenshots show preview 2. The top bar in preview 3 also links to [2D map and drawn regions](TACTICAL.md#tactical-map).

![Synthetic player timeline](media/workspaces.png)

- Choose **Player timeline** and Player 06 to read the first Molotov at 7.0625 seconds in round 1. Place changes require consecutive 0.25 s living samples with different known game labels. Labels can lag and cannot resolve finer cover positions. CSV exports all matched records. Print uses the current page. Use anonymous IDs before sharing.
- Choose **Grenades** for six releases of fire utility in 5–20 seconds. **Use in dataset** retains five at a 20 s prediction cutoff. Round 3 ended after 14 seconds, so it is ineligible even though its throw is valid for review. Conversion carries over the question. Player, round and winner display filters remain in review.
- **Trades** gives three trades in five eligible rounds. **Event sequence** links the first matching action with the next qualifying event within a time limit. **Combine conditions** on Nuke finds rounds 1, 5 and 6 with at least two CTs on Ramp and exactly one Outside at 20 seconds.

![Dataset preview and output options](media/dataset.png)

Select round features, observed player totals, sampled positions, event rows, place transitions or occupied 3D cells. Multiple tables can be exported together. Open **Round rules and quick features** for equipment difference, HP median and population deviation, coordinate means and deviations, damage share and throw frequency. Changing the cutoff leaves existing measurement times fixed. Edit complex formulas in **Classic Tag**, then return to **Dataset builder**.

Only rounds with a confirmed end strictly after the cutoff enter the dataset. Time starts at freeze end. Detail filters apply to events and arrivals. Throws omit later effects. Gaps break movement segments. Grid indices are the floor of world coordinates divided by the selected width. Absent cells cannot establish zero. Optional numeric columns keep raw values and add a CT flag and XYZ divided by 1024.

Export Parquet, CSV or Excel in a ZIP with schema, bilingual dictionary, metadata, reusable template and a pandas example. Preview shows 100 rows per table at most. Each distinct demo has its own directory for batches. Never use identifiers, labels, audit times or metadata as model inputs. Join on demo, map and round. A label of 1 means CT won. Nulls are unknown or unavailable. Split by match before preprocessing. Review custom rules and private tactics before sharing.
