# 战术地图与整场报告 / Tactical map and match report

[English](#tactical-map) · [中文首页](README.zh-CN.md) · [Main guide](README.md)

## 用六局样例复盘 Inferno

这是 v1.3 本地预览 1 的功能。公开版 v1.2 的安装包尚未包含战术地图。完整解压预览包，运行 `CS2-Feature-Builder.exe`，点「战术地图」并选择 Inferno。也可以在本机控制台给出的地址后加 `#tactical`，直接打开 Inferno 合成示例。

![合成样例生成的整场分析报告](media/tactical-report.zh-CN.png)

**第一个问题是开局的火从哪里扔出来。** 点地图下方「5–20 秒投火」。六局里找到六次投火，五次能关联生效位置。点第 3 局的记录，Player 06 在第 7.1875 秒从 B 包点投出的燃烧瓶没有确定的生效位置。图上保留出手点和记录，生效点留空。实心点为出手位置，空心圈为确认的生效位置。虚线只连接端点，不能用来还原飞行路线或瞄点。

**第二个问题是早期交火后有没有人补枪。** 点「首杀后补枪」。五局有可判定的首杀，三局在 5 秒内由首位受害者的队友击杀首杀者，比例为 60%。第 2 局首杀发生在 18 秒，25 秒才反杀，超出 5 秒窗口。第 6 局没有首杀，排除在分母外。切到「首次敌我伤害」看首次造成正生命值伤害的攻击者和受害者，包含道具伤害。先选每局首次，再按时间、行动者和地点筛选。

**第三个问题是第 20 秒香蕉道的站位。** 点「站位热力」→「重置筛选」，选 `Banana`。第 3 局 14 秒结束，因此 20 秒只剩五个可观测回合。CT 的当秒人数依次为 2、0、1、3、2，平均 1.6 人。T 平均 0.2 人。点「逐秒回放」，选第 5 局并拖到 20 秒，可以看到三名 CT。点「前 20 秒 CT 路线」看双方换边后各局 CT 的路线。

以上记录、坐标及移动均为合成演示。示例中的事件和轨迹各自用于演示对应的数据表，虚构位置不能用于推断真实地图的掩体和投掷点。

## 使用自己的录像

- 选一份或多份已解压的 `.dem`。第一次打开战术地图会补读移动、投掷、受伤和击杀，可能需要较多时间和内存。已缓存部分按需复用。相同录像只计一次。批量时用「当前录像」切换，避免把不同地图或版本叠加。
- 滚轮缩放、按住拖动平移、悬停查看秒数与 XYZ。左侧按回合、阵营、队员、精确标签、时间和 Z 高度筛选，起止值都包含。交火按攻击者筛选，道具按出手者筛选。Nuke 可手动限制 Z 分开楼层。已关联的另一端仍会显示。切换图层保留通用筛选，三个快捷示例会重设筛选。
- 热力反映当前视图中每 0.25 秒一次的存活位置采样密度，颜色按当前视图归一化。请勿直接跨图比较颜色。移动路线只连接同一回合、同一队员的连续采样。逐秒回放默认选一局，每次前进 0.25 秒，缺失时不插值。
- 底图来自所选高度范围内整份录像出现过的位置。未走到的路线可能为空，轮廓不是精确墙体。地点文字根据高频采样位置放置，游戏标签也可能滞后。可在「本地雷达底图」选择自己有权使用的正方形 PNG、JPEG 或 WebP，填写同版本地图 overview 的 `pos_x`、`pos_y` 和 `scale`。左上角世界坐标为 (pos_x, pos_y)，图宽为 1024 × scale 个世界单位，向右为 +X，向下为 −Y。图片最大 4096 × 4096、12 MiB，切换录像会清除底图。
- 右侧曲线分别计算 CT 和 T 每秒观测到的平均存活人数。按回合、时间、地点、高度过滤。未结束且该阵营当秒有可用采样的回合进入该阵营分母，悬停看 n。无法确定标签或高度时相应分组留空。缺失采样可能低估人数。人数走势不能直接说明一方取得控制权。
- 「整场报告」覆盖当前录像所有已确认结束的正式回合。报告里的区域走势只受所选地点影响，默认取本图教练模板的重点区域，显示前 60 秒。未确认结束的回合跳过。报告不含姓名和自选底图，仍可能体现私人战术。
- 「导出 PNG」保存当前视图和筛选摘要。「筛选结果 CSV」导出当前匹配的全部记录，逐秒回放只导出当前时刻。列表只显示前 60 条。两种导出可能包含昵称，分享前勾选「使用匿名编号」并检查内容。复盘数据含后续生效、补枪等信息，不受逐回合预测截止保护。

## Tactical map

The tactical view is available in the local v1.3 preview. Run the extracted program, choose **Tactical map → Inferno** without a file, or append `#tactical` to the local URL. The six rounds and their coordinates are fictional. Event and movement fixtures illustrate their respective tables independently.

![Match report generated from synthetic rounds](media/tactical-report.png)

1. **Fire in 5–20 s** finds six releases and five matched effects. Round 3 retains its release at 7.1875 s even though no ignition is confirmed. Solid markers show releases. Rings show effects. Dashed links connect endpoints only.
2. **Opening trades** finds three replies in five eligible rounds (60%). Round 2 took seven seconds. Round 6 had no opener. First enemy damage includes utility. First occurrences are selected before filters. Filter by the attacker or thrower.
3. **Position heatmap → Reset filters → Banana** shows an average of 1.6 CTs and 0.2 Ts after 20 s. The third round ended after 14 s and is excluded. In **Round replay**, scrub round 5 to 20 s to see three CTs.

The map requests movement, throws, damage and kills on first use. Cached inputs are shared with table views. Pick a single demo from the batch to review. The filters include both time and Z endpoints. Zoom using the wheel, drag to pan and hover to inspect coordinates. Routes only connect consecutive samples for one player in one round. Replay advances in 0.25 s steps. Heat is relative to the current view.

The backdrop is based on all observed routes in the height band. Empty space can be unvisited. Labels can lag. For precise alignment supply an authorized square PNG, JPEG or WebP up to 4096 px and 12 MiB. Enter the overview's top-left world coordinates `pos_x`, `pos_y` and `scale` for the same map version. World width equals 1024 × scale. Positive Y points up. Images stay in the tab and clear on demo changes.

The presence chart averages observed living players by side each second. Its filters are round, time, place and height. Each side has its own denominator of live rounds with usable observations. Missing samples may undercount players. Hover for the denominators. Presence alone cannot establish control.

**Match report** uses all rounds with confirmed ends. Only the place selection affects its first-minute presence chart. The default is the map's focus area. Reports omit nicknames and custom backgrounds. The filtered PNG and CSV can identify players. Select **Use player IDs** before sharing and review the result. The list shows 60 rows. CSV includes all matching rows or the current replay instant. Review outputs may include future information relative to a prediction cutoff.
