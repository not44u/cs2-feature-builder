# CS2 Feature Builder v1.3 · 使用指南 / Walkthrough

[中文首页](README.zh-CN.md) · [English walkthrough](#try-it-in-english) · [Map presets / 地图模板](MAPS.md)

首次打开时，可直接在[战术分析](WORKSPACES.md)选择问题。用[2D 地图](TACTICAL.md)查看位置和回放，或在「数据集构建」生成训练数据。下列练习从顶部「经典 Tag」进入。

## 谁在什么时候、什么位置第一次受伤

1. 点顶部「事件触发快照」，再选录像。不选录像时会自动展示合成样例。也可以从「伤害」页点「查看首次受伤」。
2. 默认为「首次受到伤害（所有来源）」和「每回合每名队员首次」。不用建字段、选地点或填时间。切到 Inferno 合成示例，第 1 局 Player 05 在第 8 秒于香蕉道受到 68 点伤害，攻击者 Player 10 位于 B 包点。第 10 秒受伤的是另一名队员。
3. 改选「每回合全场首次」，这一局只显示第 8 秒那一行。改成「首次受到敌方伤害」可排除自伤、队伤和环境伤害。菜单也可查首次对敌伤害、击杀、阵亡、投掷、投火、成功下包和成功拆包。
4. 展开「筛选结果」可限定队员、回合、阵营和时间。先取首次，再过滤结果。例如第 8 秒受伤的选手在第 18 秒再次受伤，将起始时间设为 15 秒会排除该队员的这条记录。要看第 18 秒的伤害，请去「伤害」。
5. 点「导出当前表」保存全部记录。昵称默认包含在界面导出的明细中。匿名分享前，展开「自定义导出列」，将所有昵称列换成 ID。参阅[示例模板](examples/first-hurt.json)和[判定规则](FIELDS.zh-CN.md)。

![首次受伤时间与双方位置](firsts.zh-CN.png)

## 先试外场的列名和位置

1. 在 Nuke 基础模板点「＋ 新增字段」，从「列名」选 `ct_outside_20s`。时间、CT、存活、人数和外场会一起载入。
2. 点「精确标签」，只会看到外场、车库、油罐。选「车库」后，统计只匹配 `Garage`。要找黄房，先把「所属大区」切到 A 区。切换大区时请核对默认选中的第一项。
3. 选回车库，从列名里的推荐名选 `ct_garage_20s`。也可选「自定义列名…」。改名时后面公式里的引用会自动更新，改动条件则保留已有列名。
4. 公式编辑器里可下拉选前面的列。明细页也可下拉勾选输出列，带勾的列再次点选即可移除。

![Nuke 外场大区与精确标签](locations.zh-CN.png)

## 切换本图模板和查看公式

选一张地图，再用「本图模板」切换基础和教练。两套草稿分开保留，换图后会带上对应模式。九张图的区域和下载文件见[地图模板索引](MAPS.md)。混合批次或其他地图使用通用字段。

选 Inferno 的基础模板，点左侧 `banana_diff_20s` 或表头的同名列。右侧「公式含义」会显示两个输入和实例。第 1 局第 20 秒，香蕉道存活 CT 为 2 人，存活 T 为 0 人，相减得到 2 人。若两边都是 1 人，差值同样为 0，所以要判断是否无人还得看原始人数。再点 `b_setup_20s`，查看两个条件如何得到 1 或 0。

![人数差公式](formula.zh-CN.png)

## 先试一局香蕉道复盘

1. 在解压目录中运行 `CS2-Feature-Builder.exe`，保持控制台打开。先用合成样例，点「导入」并选 [examples/coach.json](examples/coach.json)，然后点「运行预览」。也可以直接选 Inferno 和「教练」。导入文件会替换本图的「已载入」草稿。
2. 点 `banana_fire_30s`。第 1 局从香蕉道出手 1 颗火，第 3 局只打了 14 秒，计数留空。改成 CT 或 T 可以单独统计。看出手人、时间、ID 和 XYZ 时切换到「道具投掷」。
3. 点 `ct_banana_entry` 看首次进入。第 1 局 CT 在 7.5 秒首次进入。两位队员先后进入，前 30 秒合计停留 44.5 人秒。点 `ct_banana_person_s` 对照。
4. 点 `ct_before_banana_hit` 看首个符合条件的伤害发生前两秒。第 1 局在第 8 秒触发，所以取第 6 秒的站位，结果为 0。把预测截止时间改成 7 再运行，这一列就进了「7 秒后才知道」。
5. 用 `hit_to_kill_5s` 检查同一受害者后续是否被击杀，用 `first_death_support` 看首位阵亡者到最近存活队友的三维距离。距离无法判定视野或能否补枪。

![合成样例的区间、事件与区域字段](coach.zh-CN.png)

想保留当前列时，选单图并从「新增字段指南 · 教练示例」追加五个示例。Nuke 示例使用铁板，Inferno 示例使用香蕉道。后续可修改地点，或直接复用已画好的 XYZ 框。详见[不同字段的输入和判定规则](FIELDS.zh-CN.md)。旧的逐回合模板仍可用。复用已有明细表时只补取缺失的表和时点。老快照缺少队员关联信息时，最近队友距离需要重读对应 tick。

## 查看完整标签和开局装备差

选 Nuke 的 `ct_ramp`，将「所属大区」切换到「全部标签」，即可在精确标签中查看全图的 29 个内置选项，或选择「其他标签…」。Inferno 内置 22 个。逐回合首次读取会额外汇总整份录像的区域名并缓存。批量时会合并所有成功录像的标签，含热身等时刻。标签只提供选择，计数仍看本局指定时刻。

点 `gear_diff` 可以查看 `ct_gear - t_gear` 的含义和一局算式。正数表示 CT 的开局装备更贵，负数表示 T 的更贵，0 表示相等，不计剩余现金。

## 先试这三类字段

地图、标签、武器、物品和回合号都可以直接展开完整候选列表。需要使用列表之外的值时选「其他」。列名支持自定义。秒数、表达式和坐标仍可手动填写。

在地图下拉框选 Inferno，展开「新增字段指南」。每类都有独立的输入说明和示例按钮。依次添加三个示例，把预测截止时间改成 30 秒，再点「运行预览」。合成示例第 1 局的三列分别为 2、1、1。

| 类型 | 要填写的内容 | 结果 |
| --- | --- | --- |
| 选手快照 | 30 秒、T、存活、中路 Middle、人数 | 该时刻中路的 T 方人数 |
| 公式 / 条件组合 | `ct_banana_20s >= 2 and t_banana_20s == 0` | 20 秒香蕉道有至少 2 名 CT 且没有 T 时记 1 |
| 首杀后补枪 | 窗口填 `3` | 首杀后 3 秒内成功补枪记 1 |

选 `ct_banana_20s` 后点「细分点位」，在放大的坐标图上拖框新增一列，再填写点位名和 Z 范围。点位按 XYZ 单独统计。树位、石板后、木板后需要结合录像校准，尚未内置。请用真实录像校准，合成坐标只供演示。

## 切换地图和新增字段

选择录像时自动读取本机文件头。[Inferno](examples/inferno.json) 预设香蕉道、中路、公寓、B 包点等字段。[Nuke](examples/nuke.json) 保留铁板、外场和装备差。未内置的地图默认用全图字段，混合地图使用 [通用模板](examples/general.json)。读不到文件头时沿用当前选择，正式解析仍会校验地图。每张地图和每个页面的草稿分开保留，刷新或退出前请保存或导出 JSON。

把地图改为 `de_inferno`，展开「新增字段指南」并点「添加示例快照」。把「预测截止时间」调到 30 秒，运行预览后看最后一列 `t_mid_30s`。它统计第 30 秒还活着且位置标签为 `Middle` 的 T 方人数。[查看详细规则与示例](FIELDS.zh-CN.md)。

## 选人和时间

按录像内的游戏昵称选择队员。以第 10 到 30 秒为例，起始填 10、截止填 30，点击「运行预览」。起止时刻都计入。留空一端即可只设下限或上限。快捷按钮可选 0–15、0–30、30–60 秒。点「整场比赛」清空时间和局号，或选「整小局」再指定局号。

`player_name` 来自录像的选手名单。缺失时显示 `player_id`，这是单份录像内用于跨表关联的匿名编号。同名队员在下拉框中会附带编号。匿名导出请取消所有昵称列，勾选需要的 ID。旧模板保留原来的列，可手动勾选昵称。

## 查看所有人的投掷位置

点「道具投掷」并选择录像。点「只看燃烧类」，阵营、回合、选手、标签和时间留空，点「运行预览」。XYZ 为出手时选手位置。勾选生效 XYZ 可查看能明确关联的起火点。切换到另一份录像前请检查地图和筛选项。

本版会复查旧版的空道具缓存。没有正式投掷事件的录像会额外读取投射物轨迹，并在出手时刻查询选手坐标。此过程可能需要更多内存，首次修复需有原始录像。

## 查看解析进度

选择录像后，进度条显示在文件名和地图设置的下方。下滚时它会停在页面顶部。可以看到正在处理第几份录像、当前文件名、处理步骤和本批次已用时间。

![解析中的合成示例](progress.zh-CN.png)

每份录像依次经过本机读取、校验及检查缓存、识别正式回合、提取数据、复核及保存缓存、生成预览。读取文件时显示实际传输百分比。后续进度按步骤推进，缓存命中时跳过已有步骤。底层解析没有逐 tick 百分比，耗时较长的步骤中，计时会继续更新。进度条不预测剩余时间。

批量处理时，个别文件失败会继续处理后续文件。结束后检查成功和失败数量，具体原因列在预览表上方。可点「收起」关闭提示。

## 先试这三个问题

双击同目录下的 `CS2-Feature-Builder.exe`，保留控制台。浏览器打开本机页面后，先用内置的 6 个合成回合。要结束运行，在控制台按 Ctrl+C。以下练习可在 v1.3 免安装包中直接完成。

1. **开局 20 秒内谁先到铁板，待了多久？** 点「区域进出」，选 CT，位置标签选 `Ramp`，截止秒数填 20。点「运行预览」应得到 9 段停留。再选回合 1，能看到 Player 01 在 7.5 秒到达，Player 02 在 8 秒到达。也可导入 [visits.json](examples/visits.json) 后运行。若想只看某一层，在「逐回合特征」中复制快照字段，框选 XY 并设置 Z，切回「区域进出」选用这个框。
2. **雷包什么时候换手？** 点「雷包事件」，回合填 1，运行预览。可以看见 Player 06 在 8 秒掉包，Player 07 在 9 秒捡包。切到「移动轨迹」选择 Player 07，查看相应时点的坐标和携包状态。
3. **开局装备差多少，有哪些购买能核实？** 导入 [loadouts.json](examples/loadouts.json) 后运行，查看双方装备差和背包里的道具。再切到「购买明细」，选择「未扣款」，示例中有 6 条记录。真实录像里，物品记录也可能来自拾取，不能直接把标价相加。

以上三个练习从 Nuke 合成示例开始。使用真实录像时，请选择一份或多份已解压的 `.dem`。勾选 `demo`、`round`、`player_id`、`tick` 方便跨表核对。匿名选手 ID 只在同一录像内通用。预览最多 200 行，导出包含所有成功解析的行。

## 怎么读数据

| 表 | 口径 |
| --- | --- |
| 移动轨迹 | 存活选手每 0.25 秒采样一次，导出步长可选 0.25、0.5、1、2、5 秒。水平速度取两次坐标的直线距离除以时间，单位为游戏坐标每秒。观测中断后不跨断点计算。 |
| 区域进出 | 连续观测到的停留分段统计。时间筛选按首次观测，离开可能晚于截止时间。标签可能滞后，三维框包含上下界。缺失观测或死亡导致中断时，离开和时长留空。最后一个采样间隔内回合结束则截到局末。短于采样间隔的进出可能被漏掉。 |
| 雷包事件 | 只展示 Demo 实际记录的动作，包点编号为原值，A/B 来自相关选手的包点标签。XYZ 是选手位置。与购买明细一样从正式局开始算到回合结束，负秒数表示冻结期。 |
| 装备快照 | 按冻结结束后的指定时点读取。已结束的回合跳过。装备差按本方减对方计算，任一方不足五名有效选手则留空。队伍合计在每名选手行重复，不能再次求和。 |
| 购买明细 | `cash_drop` 为上一 tick 现金减当前现金。仅单件扣款与标价相符且未标记售出的记录有 `verified_cost`。同刻多件不拆分金额，未知值留空。核实额不能当成全局净消费。 |

明细表用于复盘，不受逐回合特征的时间截止保护。请勿把后续离开时间、售出标记、投掷效果等信息用于预测过去。首读轨迹可能较慢，区域进出和不同步长会复用同一份缓存。更改装备快照时点可能需要原始录像。合成样例用于演示操作，不能替代真实比赛。

## Try it in English

Use [Tactical analysis and Dataset builder](WORKSPACES.md#english) for guided questions or training tables. Try the [2D map](TACTICAL.md#tactical-map) to replay a round or define a region. For the following exercises open **Classic Tag → First events**. Select Inferno and leave the defaults in place. In round 1 of the synthetic example, Player 05 loses 68 HP at Banana at 8 s. The attacker, Player 10, is at BombsiteB. Another player first loses HP at 10 s. Choose **Once per round** to keep only the 8 s event. **First HP lost to an enemy** excludes self, team and world damage. You can also select damage dealt, kills, deaths, throws, fire grenades, plants or defuses.

![Location and first damage taken](firsts.png)

The event is selected before filtering by time or player. Unobserved events have no row. Use **Customize export columns** to switch names to IDs before sharing. These details are independent of the round feature cutoff.

Select **Map → Inferno** and **Preset → Basic**. Click `banana_diff_20s` in the field list or results. The formula panel uses the selected filters to describe the difference in living CT and T player counts at Banana. The first round shows 2 − 0 = 2 players. A zero difference can also mean equal nonzero counts. See the [map index](MAPS.md) for all nine maps.

Choose **Coach** or import [examples/coach.json](examples/coach.json) and click **Run preview**. The six rounds are fictional. Round 1 has one fire grenade thrown from Banana in the first 30 seconds. The first CT entry is at 7.5 s, with 44.5 player-seconds of occupancy by 30 s. The first enemy hit on a victim at Banana is at 8 s. The triggered count looks back to 6 s and is available at 8 s. Reduce the cutoff to 7 s to send that value to **Known after 7 s**. Round 3 ends at 14 s and its 30-second count is blank.

![Coach fields and availability](coach.png)

To keep existing columns, open **How to add a field · Coach examples** and append the five examples. Adjust the acting side, actor or victim location, throw type and time range. Independent filters apply to each step. A link starts on the next tick. Choose **Same victim** to test a kill within five seconds of the first enemy damage. For a teammate killing the opener use **Opening trade**. XYZ distance measures straight-line spacing only. First entry requires consecutive outside and inside observations. A return requires the same player to leave and re-enter. Each 0.25-second segment contributes its starting player count times 0.25 to occupancy. Missing samples or unconfirmed locations can leave cells blank. Cached event tables and requested ticks are shared. Older snapshots without anonymous player keys may need the original demo for ally distances.

In the Nuke basic example, choose **Add field → Column name → ct_outside_20s**. Select **Garage** to count only the CTs at Garage, then pick `ct_garage_20s` in the rename suggestions. Loading a preset replaces the selected rule. Renaming a column keeps its filters and updates later formulas. Use the expression dropdown to insert an earlier column. In a detail tab, the column dropdown toggles output columns.

![Exact labels in the Outside area](locations.png)

Choose **Area → All labels** for the full list of 29 Nuke labels or a custom value. Inferno has 22 built-in labels. On first use, the round builder also reads place names across the entire demo and caches the distinct names. Several files contribute to one list. Warmup labels may appear, but counts only use live rounds at the requested time. Select `gear_diff` to see a worked example of CT equipment value minus T equipment value at freeze end, excluding cash.

Select files to detect the map locally, or choose Inferno from **Map** to try the [Inferno preset](examples/inferno.json). All suggestion lists open as dropdowns. Choose **Other** to enter a custom value where available.

![Field guide with coach examples](guide.png)

1. **Player snapshot** · Open **How to add a field**, click **Add this snapshot**, set **Prediction cutoff** to 30 seconds and run the preview. The new column counts living Ts at Middle after 30 seconds. A cutoff of 20 seconds sends the same value to **Known after 20 s**.
2. **Formula / rule** · Click **Add this formula** or enter `ct_banana_20s >= 2 and t_banana_20s == 0` in Expression. It returns 1 when at least two CTs and no Ts are on Banana at 20 seconds. Use earlier columns only.
3. **Opening trade** · Click **Add this trade** or enter 3 in the window field. A teammate of the first victim must kill the opener in the same round within 3 seconds. No opening kill leaves a blank.

Select `ct_banana_20s` and **Define a spot**. Hover for the round and XYZ, then drag to create a separate column. Name the spot, check its Z range and save the template. The box is independent of the game label. Verify cover positions against a real demo. The synthetic coordinates are invented and there are no built-in cover boundaries.

All nine listed maps have their own presets. Unknown maps use whole-map counts and health. Mixed maps use the [general preset](examples/general.json). A customized wildcard round template can still run on one map. If the header probe fails, check the map manually. Drafts are separate for each map and tab. Save or export before refreshing. Loading a round template replaces the Imported draft for the map. Resetting the example replaces round fields on the current map and clears the file selection.

Choose a nickname, set the inclusive time range in seconds from freeze end and run the preview. The time shortcuts cover 0–15, 0–30 and 30–60 seconds. Existing templates retain their selected columns. To anonymize an export, deselect all name columns and use IDs. The demo-specific ID also serves as a fallback for missing names.

Select **Grenades**, choose your demo and click **Fire only**. Leave other filters blank and run the preview. The builder rechecks older empty grenade caches against the original demo and can recover releases from projectile spawns when live throw events are absent. Recovery may need more memory.

Run `CS2-Feature-Builder.exe` with the entire extracted folder intact. Keep the console open. Click **EN** to use English. Stop the server with Ctrl+C.

![Parsing a synthetic demo](progress.png)

The pinned progress bar shows the current file, batch position, stage and elapsed time. Local file transfer shows the actual byte percentage. The bar then advances by processing stage. Cached steps can be skipped. A single parser call may take a while and does not report a tick percentage. Check the completion summary and any file errors above the results.

- **Region visits** · Import [visits.json](examples/visits.json) and run the preview. Nine observed CT stays start at Ramp by 20 seconds across the six synthetic rounds. Filter to round 1 to see Player 01 at 7.5 s and Player 02 at 8 s. Use a game label or reuse a box drawn in Round features. The time filter applies to entry. Gaps and deaths interrupt observation, leaving exit and duration blank. The final sampling interval is capped at round end.
- **Bomb** and **Movement** · In round 1, Player 06 drops the bomb at 8 s and Player 07 picks it up at 9 s. Filter movement by Player 07. Live positions are sampled every 0.25 s and reused for both movement and visits. Short crossings may be missed. XY speed measures straight-line displacement per second. Bomb positions refer to players. A/B is inferred from site labels. Only recorded actions through round end appear.
- **Loadouts** · Import [loadouts.json](examples/loadouts.json). Check the inventory and team equipment gap at freeze end. Team totals repeat per player. The gap requires five players on each side and is calculated as own minus opposing team. Snapshots at or beyond round end are omitted.
- **Item records** · Filter by **No debit** to see six synthetic rows. Negative times on bomb and item records indicate freeze time. Item records may include pickups. Cash decrease equals previous minus current balance. Verified cost requires a single item that tick for that player, an exact debit and an explicit unsold flag. Treat the result as partial evidence of spending.

Use `demo`, `round`, `player_id` and `tick` to compare tables within a demo. Each tab retains its own draft. The preview shows up to 200 rows. Export includes all successful rows. Detail tables can include future observations, including sale flags, exits and effects. Apply your own time controls before using these as predictors.

[简体中文说明](README.zh-CN.md) · [English guide](README.md) · [分享分析建议 / Suggest an analysis](https://github.com/not44u/cs2-feature-builder/issues/new)
