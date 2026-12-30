# 战术地图与整场报告 / Tactical map and match report

[English](#tactical-map) · [中文首页](README.zh-CN.md) · [Main guide](README.md)

## 在地图上选楼层和位置

在「经典 Tag」中，想保留原来的统计列，可以先点「复制」。新位置只会替换当前规则的地点条件，列名、时间、阵营和武器等保持原样。

1. **选位置对象**。选手快照统计框内的队员。事件关联可给首次和后续事件分别选位置。交火按所选的攻击者或受害者定位。道具按出手者的位置筛选，落点不限。道具等明细可以点「取消选区」恢复全图。单独的首次事件明细页不提供该筛选。
2. **先选楼层**。例如「在地图上选点 → 下层 · B → 放大查看 B」。也可以选「上层 · A」或「全部楼层」。切换楼层时保留矩形的水平位置。字母用于辨认楼层，仍需在地图上点出具体范围。单层图直接选点。
3. **定位再选点**。滚轮缩放。若有已解析的地点，可跳到这层的观测地点，程序会放大首份成功录像中该标签的密集采样区。跳转只改变视野。单击选一个方框，小、中、大分别宽 96、192、384 个游戏单位，默认中。也可以按住拖出任意矩形。
4. **命名和核对**。点「使用这个位置 → 运行预览」。点位名可用中文，列名可另外修改。保存模板或导出 JSON 可保留范围和名称。Esc 或「取消」会放弃本次修改。

![用合成观测点演示按楼层选位置](media/spots.zh-CN.png)

Nuke、Train、Vertigo 优先读取本机 CS2 雷达分层，缺失时使用参考分界并提示。分界值归上层。楼梯、斜坡及同层多处掩体要结合录像确认。选区仅按矩形和高度统计，原来的游戏标签不再是筛选条件。没有本机雷达时用已有的观测点定位，这些点不能表示墙体。该层没有观测点时可改用其他楼层或先预览站位。合成示例坐标是虚构的，不会叠加在游戏雷达上。

## 切换经典 Tag 和 2D 地图

v1.3 本地预览 5 保留了原有的单表、字段和公式编辑器。点顶部「经典 Tag」切回，点「战术分析」或「数据集构建」返回新版。选好的录像保留在同一浏览器页面，已提取的表可以复用。浏览器在同一地址记住最近选择的工作区。也可以在本机地址后加 `#classic`、`#review`、`#dataset` 或 `#tactical` 直接进入相应页面。刷新会清空浏览器选择的文件，请先保存模板。

1. **浏览底图**。没有选择录像时点「2D 地图」，可查看本机安装的 CS2 雷达。滚轮缩放，拖动平移。「雷达底图」只展示地图。选择真实录像后可叠加热力、路线、道具、首次敌我伤害、首杀与补枪，或以 0.5 至 8 倍速回放。未选录像时切换到数据图层会显示合成样例，合成坐标与游戏地图分开显示。
2. **从问题跳到地图**。例如在「战术分析 → 道具投掷」设置 5–20 秒、燃烧瓶和燃烧弹，点「开始分析 → 查看 2D 地图」。会带入可映射的时间、地点、阵营、回合、队员和道具条件。地图单次查看一份录像，未指定时显示第一份。赛果和复杂公式不会作为地图筛选条件。行动时间线打开单局回放，首杀补枪支持 5 秒窗口。
3. **画一个数据区域**。地图上方选楼层，点「选点 / 框选」，单击选 192 × 192 的方框或拖出矩形。点位筛选作用于存活位置、出手者或攻击者。区域人数走势随框选范围变化。手工 Z 范围与所选楼层取交集，可以留空。框选时会清空原精确标签，之后可叠加标签筛选。
4. **切换时段**。左侧选「整小局」和局号，或点「整场比赛」清除局号和时间范围。起止秒数都留空时查完整时段。逐秒回放一次只能看一局。
5. **生成新字段**。在右侧「Tag 统计时段」选择「指定时刻」统计某一秒的存活人数，或选「整小局」「整场比赛」统计不同人数、累计人秒、返回次数等。在道具投掷图层，还可选「事件次数」统计从框内出手的指定道具。点「添加到经典 Tag」生成 `zone_1` 等字段。仅继承 XYZ、阵营和投掷统计的道具类型，左侧临时的单人、局号、标签和时间筛选不写入 Tag。在「时段汇总」里可以单独导出一局。下图是预览 3 的框选界面。

![合成示例上的选框和逐回合字段](media/regions.zh-CN.png)

**本机素材**。打开地图时在 Steam 库中只读查找本机 CS2 的区域参数和雷达图。也可将环境变量 `CS2FB_CSGO` 指向自己安装中含 `pak01_dir.vpk` 的 `game/csgo` 目录，重启程序。当前支持 VPK v2 与单级 BGRA 雷达纹理。素材仅供本地查看，程序包不分发游戏纹理，导出 PNG 和整场报告用轨迹范围代替本机游戏底图。自行导入图片可能包含在当前视图的 PNG 中。请核对游戏与录像地图版本，改版后可能错位。没有安装游戏、找不到雷达或纹理版本不兼容时，自动使用轨迹底图。

## 用六局样例复盘 Inferno

公开版 v1.2 的安装包尚未包含战术地图。完整解压预览包，运行 `CS2-Feature-Builder.exe`，点「2D 地图」并选择 Inferno。也可以在本机控制台给出的地址后加 `#tactical`，直接打开 Inferno 合成示例。

![合成样例生成的整场分析报告](media/tactical-report.zh-CN.png)

**第一个问题是开局的火从哪里扔出来。** 点地图下方「5–20 秒投火」。六局里找到六次投火，五次能关联生效位置。点第 3 局的记录，Player 06 在第 7.1875 秒从 B 包点投出的燃烧瓶没有确定的生效位置。图上保留出手点和记录，生效点留空。实心点为出手位置，空心圈为确认的生效位置。虚线只连接端点，不能用来还原飞行路线或瞄点。

**第二个问题是早期交火后有没有人补枪。** 点「首杀后补枪」。五局有可判定的首杀，三局在 5 秒内由首位受害者的队友击杀首杀者，比例为 60%。第 2 局首杀发生在 18 秒，25 秒才反杀，超出 5 秒窗口。第 6 局没有首杀，排除在分母外。切到「首次敌我伤害」看首次造成正生命值伤害的攻击者和受害者，包含道具伤害。先选每局首次，再按时间、行动者和地点筛选。

**第三个问题是第 20 秒香蕉道的站位。** 点「站位热力」→「重置筛选」，选 `Banana`。第 3 局 14 秒结束，因此 20 秒只剩五个可观测回合。CT 的当秒人数依次为 2、0、1、3、2，平均 1.6 人。T 平均 0.2 人。点「逐秒回放」，选第 5 局并拖到 20 秒，可以看到三名 CT。点「前 20 秒 CT 路线」看双方换边后各局 CT 的路线。

以上记录、坐标及移动均为合成演示。示例中的事件和轨迹各自用于演示对应的数据表，虚构位置不能用于推断真实地图的掩体和投掷点。

## 使用自己的录像

- 选一份或多份已解压的 `.dem`。第一次打开战术地图会补读移动、投掷、受伤和击杀，可能需要较多时间和内存。已缓存部分按需复用。相同录像只计一次。批量时用「当前录像」切换，避免把不同地图或版本叠加。
- 滚轮缩放、按住拖动平移、悬停查看秒数与 XYZ。左侧按回合、阵营、队员、精确标签、时间和 Z 高度筛选，起止值都包含。交火按攻击者筛选，道具按出手者筛选。Nuke 可手动限制 Z 分开楼层。已关联的另一端仍会显示。切换图层保留通用筛选，三个快捷示例会重设筛选。
- 热力反映当前视图中每 0.25 秒一次的存活位置采样密度，颜色按当前视图归一化。请勿直接跨图比较颜色。移动路线只连接同一回合、同一队员的连续采样。逐秒回放默认选一局，每次前进 0.25 秒，缺失时不插值。
- 如果选择「轨迹范围」，底图来自所选高度范围内整份录像出现过的位置。未走到的路线可能为空，轮廓不是精确墙体。地点文字根据高频采样位置放置，游戏标签也可能滞后。可在「本地雷达底图」选择自己有权使用的正方形 PNG、JPEG 或 WebP，填写同版本地图 overview 的 `pos_x`、`pos_y` 和 `scale`。左上角世界坐标为 (pos_x, pos_y)，图宽为 1024 × scale 个世界单位，向右为 +X，向下为 −Y。图片最大 4096 × 4096、12 MiB，切换录像会清除底图。
- 右侧曲线分别计算 CT 和 T 每秒观测到的平均存活人数。按回合、时间、地点、高度过滤。未结束且该阵营当秒有可用采样的回合进入该阵营分母，悬停看 n。无法确定标签或高度时相应分组留空。缺失采样可能低估人数。人数走势不能直接说明一方取得控制权。
- 「整场报告」覆盖当前录像所有已确认结束的正式回合。报告里的区域走势只受所选地点影响，默认取本图教练模板的重点区域，显示前 60 秒。未确认结束的回合跳过。报告不含姓名和自选底图，仍可能体现私人战术。
- 「导出 PNG」保存当前视图和筛选摘要。「筛选结果 CSV」导出当前匹配的全部记录，逐秒回放只导出当前时刻。列表只显示前 60 条。两种导出可能包含昵称，分享前勾选「使用匿名编号」并检查内容。复盘数据含后续生效、补枪等信息，不受逐回合预测截止保护。

## Tactical map

Local v1.3 preview 5 keeps the original workflows under **Classic Tag**. Switch between Tactical analysis, Dataset builder, 2D map and Classic Tag in the top bar. The current page keeps its file selection and field drafts. Save templates before refreshing.

**Pick a spot directly in Classic Tag.** Duplicate a field to keep the original. Click **Choose on map → Lower · B → Zoom to B** on Nuke. You can also zoom to an observed label on the current floor when samples exist. This centers the camera on a frequently visited part of the first successful demo. Click to select a square or drag a rectangle, enter an optional name, then **Use this area → Run preview**. Small, medium and large squares have sides of 96, 192 and 384 world units. Medium is the default. Press Escape to discard changes.

Switching floors preserves the horizontal bounds. The floor controls height automatically. Nuke, Train and Vertigo use installed metadata first and display a warning when using reference heights. Check stairs, ramps and map revisions against the demo. The saved box replaces the game label for this filter only. Throws use the release position. The separate First events table does not offer a box filter. Save JSON to reuse the spot. Without a local radar the picker uses sampled positions, which cannot establish walls. Practice positions stay separate from the installed radar.

![Picking a spot on one floor using synthetic observations](media/spots.png)

Choose **2D map** to browse radar images from your installed copy of CS2. Select a demo to overlay positions or use **View on 2D map** in a supported analysis question. This transfers applicable time, side, player, round, place and utility filters for one demo. Outcome filters stay in review. Replay runs at 0.5× to 8×.

In **2D map**, choose a floor above the map. Choose **Select area** and click for a 192 × 192 square or drag a rectangle. Optional height bounds further restrict the selection. The boundary belongs to the upper floor. Choose **Full round** and a round number or **Full match** in the left panel. Blank times use the whole selected period. Replay covers one round at a time.

On the right, **Tag time range** supports a snapshot, a full round or a full match. Choose distinct players, player-seconds, returns or a first occurrence. The Grenades layer also offers **Event count** using the selected utility type and release position. **Add to Classic Tag** copies the box and side. Player, round, time and label display filters stay on the map. Select a specific round in Period totals to export just that round. The screenshot shows the previous preview.

![Region selection on the synthetic backdrop](media/regions.png)

Game images are read locally from Steam libraries or the `game/csgo` directory configured via `CS2FB_CSGO`. VPK v2 and single-level BGRA radar textures are supported. Check that the installed map version matches the demo. The package and exported PNGs omit installed game art. Missing or incompatible assets fall back to the observed backdrop. Custom images may appear in view exports.

Choose **2D map → Inferno** without a file and select a data layer, or append `#tactical` to the local URL. The six rounds and their coordinates are fictional. Event and movement fixtures illustrate their respective tables independently.

![Match report generated from synthetic rounds](media/tactical-report.png)

1. **Fire in 5–20 s** finds six releases and five matched effects. Round 3 retains its release at 7.1875 s even though no ignition is confirmed. Solid markers show releases. Rings show effects. Dashed links connect endpoints only.
2. **Opening trades** finds three replies in five eligible rounds (60%). Round 2 took seven seconds. Round 6 had no opener. First enemy damage includes utility. First occurrences are selected before filters. Filter by the attacker or thrower.
3. **Position heatmap → Reset filters → Banana** shows an average of 1.6 CTs and 0.2 Ts after 20 s. The third round ended after 14 s and is excluded. In **Round replay**, scrub round 5 to 20 s to see three CTs.

The map requests movement, throws, damage and kills on first use. Cached inputs are shared with table views. Pick a single demo from the batch to review. The filters include both time and Z endpoints. Zoom using the wheel, drag to pan and hover to inspect coordinates. Routes only connect consecutive samples for one player in one round. Replay advances in 0.25 s steps. Heat is relative to the current view.

The observed backdrop uses all sampled routes in the height band. Empty space can be unvisited. Labels can lag. For precise alignment supply an authorized square PNG, JPEG or WebP up to 4096 px and 12 MiB. Enter the overview's top-left world coordinates `pos_x`, `pos_y` and `scale` for the same map version. World width equals 1024 × scale. Positive Y points up. Images stay in the tab and clear on demo changes.

The presence chart averages observed living players by side each second. Its filters are round, time, place and height. Each side has its own denominator of live rounds with usable observations. Missing samples may undercount players. Hover for the denominators. Presence alone cannot establish control.

**Match report** uses all rounds with confirmed ends. Only the place selection affects its first-minute presence chart. The default is the map's focus area. Reports omit nicknames and custom backgrounds. The filtered PNG and CSV can identify players. Select **Use player IDs** before sharing and review the result. The list shows 60 rows. CSV includes all matching rows or the current replay instant. Review outputs may include future information relative to a prediction cutoff.
