# 地图模板 / Map presets

在「逐回合特征」里选地图，再展开「本图模板」。**基础**默认在第 20 秒观察站位，**教练**默认截止到第 30 秒。没有选录像时会使用六个虚构回合，选好录像后切换模板会重新预览。点左侧公式列或结果表的列名即可查看公式含义和代入数值。

Choose **Round features → Map → Preset**. **Basic** uses a 20-second cutoff and **Coach** uses 30 seconds. With no file selected you can try six fictional rounds. Click a formula or the corresponding table header to inspect its inputs, units and a worked round.

| 地图 / Map | 教练重点区域 / Focus | 基础模板中的其他地点或指标 / Other examples | 基础 / Basic | 教练 / Coach |
| --- | --- | --- | --- | --- |
| Nuke | 铁板 · `Ramp` | 外场 Outside、开局装备差 / opening equipment gap | [8 列](examples/nuke.json) | [10 列](examples/coach-nuke.json) |
| Inferno | 香蕉道 · `Banana` | B 包点 BombsiteB、中路 Middle、公寓 Apartments | [8 列](examples/inferno.json) | [10 列](examples/coach-inferno.json) |
| Mirage | 中路 · `Middle` | 拱门 Connector、A 二楼 PalaceInterior、B 二楼 Apartments | [8 列](examples/mirage.json) | [10 列](examples/coach-mirage.json) |
| Dust2 | A 大 · `LongA` | 中门 MidDoors、B 洞上层 UpperTunnel、A 大门 LongDoors | [8 列](examples/dust2.json) | [10 列](examples/coach-dust2.json) |
| Ancient | 中路 · `Middle` | 侧门 SideEntrance、主厅 MainHall、斜坡 Ramp | [8 列](examples/ancient.json) | [10 列](examples/coach-ancient.json) |
| Anubis | 水道 · `Canal` | 连接 Connector、桥 Bridge、A 主道 Main | [8 列](examples/anubis.json) | [10 列](examples/coach-anubis.json) |
| Train | 绿通 · `Ivy` | A 包点 BombsiteA、匪口 TMain、隧道 Tunnels | [8 列](examples/train.json) | [10 列](examples/coach-train.json) |
| Overpass | 连接通道 · `Connector` | 公园下层 LowerPark、喷泉 Fountain、水渠 Canal | [8 列](examples/overpass.json) | [10 列](examples/coach-overpass.json) |
| Vertigo | A 包点 · `BombsiteA` | 中路 Middle、B 包点 BombsiteB | [8 列](examples/vertigo.json) | [10 列](examples/coach-vertigo.json) |

## 每回合在看什么

基础模板显示该区域 CT 和 T 的存活人数。除 Nuke 之外，人数差均按同一时点的 CT 人数减去 T 人数，站位条件检查重点区域至少有 2 名 CT，且另一个指定区域至少有 1 名 CT。Nuke 沿用铁板至少 2 人、外场恰好 1 人，以及开局 CT 装备总价值减去 T 装备总价值。

教练模板中的第 20 秒 CT 人数、前 30 秒投火数、首次敌我伤害前 2 秒的 CT 人数、CT 首次进入、累计人秒、返回次数都针对表内重点区域。投掷取出手位置，伤害取受害者位置。`fire_and_two_ct` 同时要求前 30 秒从该区域至少投出 1 颗火，且第 20 秒有至少 2 名 CT 存活在这里。该条件允许任一方投火。剩下三项按全图计算，分别是首位受敌方伤害的选手随后 5 秒内是否被击杀、首位阵亡者到最近存活队友的距离，以及首杀后 5 秒内是否补枪。

- 「所属大区」是为找标签手工整理的菜单分组。Nuke 外场组有 `Outside`、`Garage`、`Silo`，黄房 `Hut` 在 A 区。选车库只统计 `Garage`。需要分别看三个地点时，给每个标签建一列。导出模板只保存所选标签。
- 模板的时间和区域均可修改。地点匹配区分大小写，游戏标签可能滞后。中文名用于帮助辨认，请以英文原始标签和实际录像为准。未出现的标签可能使整列都为 0。可选「所属大区 → 全部标签」并展开列表，核对本批录像实际出现过的标签，或画 XYZ 框。
- 九张图都用合成示例测试过。八张图已用真实录像核对，Vertigo 暂只验证了合成样例。地图外的自定义名称或混合批次用[通用模板](examples/general.json)。旧版 [coach.json](examples/coach.json) 保留为 Inferno 教练模板的兼容副本。
- 同一页面中，每张图的基础、教练和已载入的逐回合模板分别保留草稿。再次导入或读取保存项会替换该图的「已载入」草稿。关页前请保存或导出 JSON。

## Reading the results

Basic counts living players by side. The signed count difference is CT minus T. The two-location rule requires at least two CTs at the focus and at least one CT in the other specified area. Nuke keeps its original rule with exactly one CT Outside and its separate opening equipment-value gap.

Coach uses the focus for CT presence at 20 s, fire grenades released by either side in the first 30 s, CT presence two seconds before a victim there first takes enemy damage, and CT entry, occupancy and returns. The combined rule requires at least one such throw and at least two CTs present at 20 s. Three fields apply map-wide. They check a subsequent enemy kill of the first damaged victim within five seconds, the first victim’s distance to their closest living teammate at the opening kill, and a five-second opening trade.

Area groups are manually organized menus. Outside on Nuke offers `Outside`, `Garage` and `Silo`. Hut is under A site. Only the selected exact label is saved and counted. Use **All labels** for ungrouped or custom values.

Check exact labels against your demo. Names may persist after a player leaves. Use XYZ bounds for tighter spots. All nine presets have synthetic tests. Only Vertigo still needs a real-demo check. Unknown and mixed maps use the [general template](examples/general.json). Basic, Coach and Imported have separate drafts per map. Importing or loading another template replaces the Imported draft. Save or export before closing.

![以合成回合解释香蕉道人数差 / Worked example](formula.zh-CN.png)
