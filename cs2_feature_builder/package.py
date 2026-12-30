"""Self-describing, pseudonymous training data. No roster or input filename enters a ZIP."""

import ast
import io
import json
import zipfile
from collections import Counter

from . import __version__, exports, frames, recipe, study
from .recipe import check

# Types are shared by schema.json and the actual Parquet writer, even for empty tables.
DESCRIPTIONS = {
    "victim_side": ("text", "category", "Target side", "受害者阵营"),
    "relation": ("text", "category", "Enemy, teammate or self", "敌方、队友或自己"),
    "demo": ("text", "id", "Demo key within this export", "本次导出的录像编号"),
    "map": ("text", "id", "Internal map name", "地图标识"),
    "round": ("int", "index", "Live round number", "正式回合序号"),
    "player_id": ("text", "id", "Demo-scoped player alias", "录像内匿名队员编号"),
    "side": ("text", "category", "Side this round", "当局阵营"),
    "place": (
        "text",
        "tag",
        "Reported location at observation",
        "观测时的游戏区域标签",
    ),
    "from_place": ("text", "tag", "Previous adjacent location", "前一次连续采样的区域"),
    "time_s": ("float", "s", "Seconds since freeze end", "冻结结束后的秒数"),
    "health": ("int", "HP", "Health at sample", "采样时生命值"),
    "delta_xy": (
        "float",
        "units",
        "Horizontal displacement over one sample interval",
        "相邻采样水平位移",
    ),
    "speed_xy": (
        "float",
        "units/s",
        "Horizontal displacement per second",
        "相邻采样水平位移除以秒数",
    ),
    "carries_bomb": ("bool", "flag", "Carrying C4", "是否携带雷包"),
    "samples": (
        "int",
        "samples",
        "Observed live samples at 4 Hz",
        "存活位置采样数，每秒四次",
    ),
    "distance_xy": (
        "float",
        "units",
        "Sum of observed adjacent 0.25 s horizontal segments",
        "连续采样水平位移总和，跳过缺失段",
    ),
    "damage": (
        "int",
        "HP",
        "Recorded enemy HP damage dealt",
        "对敌造成的生命值伤害总和",
    ),
    "kills": ("int", "events", "Recorded enemy kills", "击杀敌方人数"),
    "throws": ("int", "events", "Recorded releases", "出手次数"),
    "first_damage_s": (
        "float",
        "s",
        "First observed enemy HP damage dealt",
        "首次对敌造成生命值伤害时刻",
    ),
    "event": ("text", "category", "Source event table", "事件类型"),
    "event_id": (
        "text",
        "id",
        "Event key within source and demo",
        "录像与事件表内编号",
    ),
    "weapon": ("text", "category", "Weapon or grenade", "武器或道具"),
    "victim_id": ("text", "id", "Target alias", "受害者匿名编号"),
    "victim_place": ("text", "tag", "Target location", "受害者区域标签"),
    "dmg_health": ("int", "HP", "Damage recorded in this event", "本次生命值伤害"),
    "action": ("text", "category", "Bomb action", "雷包动作"),
    "ct_n": ("int", "players", "Observed CTs in occupied cell", "格内已观测 CT 人数"),
    "t_n": ("int", "players", "Observed Ts in occupied cell", "格内已观测 T 人数"),
    "ct_win": (
        "int",
        "flag",
        "CT win 1, T win 0, unknown null",
        "CT 胜为 1，T 胜为 0，未知为空",
    ),
    "field": ("text", "id", "Feature key", "对应特征名"),
    "available_s": (
        "float",
        "s",
        "Observed or resolved at this time",
        "数值或状态可确定的时间",
    ),
    "status": (
        "text",
        "category",
        "Observation status, audit only",
        "观测状态，仅供审核",
    ),
    "is_ct": ("int", "flag", "CT 1, T 0", "CT 为 1，T 为 0"),
}
for axis in "xyz":
    DESCRIPTIONS["cell_" + axis] = (
        "int",
        "index",
        f"Floor of {axis} / cell width",
        f"{axis} 坐标除以格宽后向下取整",
    )
    for prefix in ("", "from_", "victim_"):
        key = prefix + axis
        DESCRIPTIONS[key] = (
            "float",
            "units",
            {"from_": "Previous ", "victim_": "Target ", "": ""}[prefix]
            + axis
            + " coordinate",
            {"from_": "前次采样 ", "victim_": "受害者 ", "": ""}[prefix]
            + axis
            + " 坐标",
        )
        DESCRIPTIONS[key + "_scaled"] = (
            "float",
            "1024 units",
            key + " / 1024",
            key + " 除以 1024",
        )


def describe(f, previous):
    kind = f["kind"]
    if kind == "formula":
        expr = f["expr"]
        node, refs = recipe.expression(expr, previous)
        units = {previous[r] for r in refs}
        flag = (
            isinstance(node, (ast.Compare, ast.BoolOp))
            or isinstance(node, ast.UnaryOp)
            and isinstance(node.op, ast.Not)
        )
        unit = (
            "flag"
            if flag
            else next(iter(units))
            if len(units) == 1
            and isinstance(node, ast.BinOp)
            and isinstance(node.op, (ast.Add, ast.Sub))
            and isinstance(node.left, ast.Name)
            and isinstance(node.right, ast.Name)
            else "derived"
        )
        return (
            ("int" if flag else "float", unit, "Rule " + expr, "条件 " + expr)
            if flag
            else ("float", unit, "Formula " + expr, "公式 " + expr)
        )
    if kind == "trade":
        return (
            "int",
            "flag",
            f"Opening frag traded within {f['window']} s",
            f"首杀后 {f['window']} 秒内补枪",
        )
    if kind in ("snapshot", "trigger"):
        agg = f.get("agg", "count")
        metric = f.get("metric", "current_equip_value")
        unit = {
            "health": "HP",
            "balance": "USD",
            "armor_value": "armor",
            "current_equip_value": "USD",
        }.get(metric, "units")
        at = (
            str(f["at"]) + " s"
            if kind == "snapshot"
            else str(f["on"]["event"]) + f" {f['offset']:+g} s"
        )
        parts = [
            at,
            f.get("side", "any"),
            f.get("place") or f.get("box_name") or ("XYZ" if "box" in f else "*"),
            f.get("life", "alive"),
        ]
        zh = {
            "mean": "平均",
            "sum": "合计",
            "min": "最小",
            "max": "最大",
            "median": "中位数",
            "std": "总体标准差",
        }
        values = {
            "health": "生命值",
            "balance": "现金",
            "armor_value": "护甲值",
            "current_equip_value": "装备价值",
        }
        title = " · ".join(parts)
        cn = (
            title.replace("alive", "存活")
            .replace("dead", "阵亡")
            .replace("any", "不限")
        )
        if agg == "count":
            return ("int", "players", title + " · players", cn + " · 人数")
        return (
            "float",
            unit,
            title + " · " + agg + " " + metric,
            cn + " · " + values.get(metric, metric) + zh[agg],
        )
    m = f["measure"]
    units = {
        "occurred": "flag",
        "players": "players",
        "count": "events",
        "returns": "events",
        "person_s": "player·s",
        "damage_sum": "HP",
        "duel": "units",
        "nearest_ally": "units",
    }
    unit = units.get(m, "s")
    zh = {
        "occurred": "是否发生",
        "players": "不同队员数",
        "count": "事件数",
        "returns": "返回次数",
        "person_s": "停留人秒",
        "damage_sum": "伤害总和",
        "duel": "双方间距",
        "nearest_ally": "受害者最近队友距离",
        "first_s": "首次时间",
        "entry_s": "首次进入",
        "exit_s": "首次离开",
        "first_seen_s": "首次观测到",
        "delay_s": "后续事件间隔",
    }
    area = f.get("on", f)
    scope = " · ".join(
        str(x)
        for x in (
            area.get("event", "region"),
            area.get("side"),
            area.get("place"),
            area.get("weapon"),
            f.get("then", {}).get("event"),
        )
        if x
    )
    if "to_s" in f:
        scope += f" · {f['from_s']}–{f['to_s']} s"
    if "window" in f:
        scope += f" · {f['window']} s"
    return (
        "int" if unit in ("flag", "players", "events", "HP") else "float",
        unit,
        scope + (" · full round" if f.get("period") == "round" else "") + " · " + m,
        scope + (" · 整小局" if f.get("period") == "round" else "") + " · " + zh[m],
    )


def dictionary(doc):
    custom = {}
    units = {}
    for f in doc["fields"]:
        description = describe(f, units)
        custom[f["id"]] = description
        units[f["id"]] = description[1]
    schema = []
    for table, cols in study.columns(doc).items():
        for k in cols:
            dynamic = table == "features" and k not in study.KEY
            dtype, unit, en, zh = custom[k] if dynamic else DESCRIPTIONS[k]
            role = (
                "key"
                if k in study.KEY
                else "label"
                if table == "labels"
                else "audit"
                if table == "timing"
                else "identifier"
                if not dynamic and unit == "id"
                else "input"
            )
            at = {"label": "round_end", "audit": "audit_only", "key": "key"}.get(
                role,
                "timing.available_s"
                if dynamic
                else "cutoff"
                if table == "players"
                else "time_s",
            )
            schema.append(
                {
                    "table": table,
                    "column": k,
                    "type": dtype,
                    "unit": unit,
                    "role": role,
                    "availability": at,
                    "en": en,
                    "zh": zh,
                }
            )
    return schema


GUIDE = """# CS2 Feature Builder

Use template.json to reproduce this export. Files are grouped by demo when the batch contains multiple distinct recordings. The included schema lists types, units, roles and availability. All times are seconds after freeze end. Only rounds with a confirmed end strictly after the cutoff are included.

Join labels on demo, map and round. Train on inputs only. Never feed labels, identifiers, timing or metadata to the estimator. Split by match before fitting imputers or encoders. Demos from the same match may need manual grouping. Empty means unknown or unavailable. Zero is an observed value. See template.json for exact filters and formula dependencies. Player aliases are local to a demo. Replays and pseudonymous data may still reveal tactics.

Positions sample living players. Gaps break displacement. Transitions require two adjacent 0.25 s samples and a label change. Labels may lag. Events use actor position and omit subsequent grenade effects. First events are selected before display filters. Event filters only affect events and transitions. Players aggregate observed actors and movement through the cutoff. Sparse grid rows represent observed occupied 3D cells only. A missing row is not evidence of zero. Scaled coordinates divide by a fixed 1024. No transformation uses match-wide extrema.

## 使用方法

用 demo、map、round 三列关联胜负。训练前按比赛分组划分数据，先划分再拟合缺失值处理和分类编码。不要把编号、胜负、时点审核或元数据送入模型。表内空白代表未知或不可用，0 是实际观测值。不同地图和版本的坐标不可直接混用。仅保留确认在截止时刻后结束的回合。合成数据只用于验证流程。可将 template.json 导入数据集工作区重用。多份录像按目录分开。

位置表只采样存活队员。缺帧断开距离计算。地点变化表要求连续两帧的标签发生变化，游戏标签可能滞后。事件按行动者位置筛选，不含后续生效信息。先取每局首次再筛选。时间段、地点和阵营只筛选事件与地点变化。队员表按截止前观测汇总。三维网格只列有采样的格子，缺行不代表没人。缩放坐标固定除以 1024。

## Python / pandas

```python
from pathlib import Path
import pandas as pd
root = Path(".")  # extracted directory
def load(table):
    files = sorted(root.rglob(table + ".{ext}"))
    return pd.concat([pd.{reader}(p) for p in files], ignore_index=True)

labels = load("labels")
table = load("{table}")
joined = table.merge(labels, on=["demo", "map", "round"], validate="many_to_one")
print(joined.head())
```
"""


def archive(doc, ids, fmt):
    study.validate(doc)
    check(
        doc["workspace"] == "dataset"
        and fmt in exports.FORMATS
        and isinstance(ids, list)
        and 1 <= len(ids) <= 2000
        and all(isinstance(k, str) for k in ids),
        "Invalid data export / 数据集导出参数无效",
    )
    ids = list(dict.fromkeys(ids))
    check(
        "sample" not in ids or len(ids) == 1,
        "Do not mix fixtures with real data / 合成与真实数据请分开导出",
    )
    schema = dictionary(doc)
    meta = {
        "version": __version__,
        "parser": "demoparser2 0.42.2",
        "tick_rate": frames.RATE,
        "cutoff_s": doc["cutoff"],
        "synthetic": ids == ["sample"],
        "join_keys": study.KEY,
        "format": fmt,
        "sources": [],
        "totals": Counter(),
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for i, key in enumerate(ids, 1):
            demo = f"D{i:03}"
            data, _ = study.load(doc, key=key)
            output, labels, excluded = study.build(doc, data, demo)
            meta["sources"].append(
                {
                    "demo": demo,
                    "map": data["map"],
                    "eligible": len(labels),
                    "excluded": excluded,
                }
            )
            for name, rows in output.items():
                meta["totals"][name] += len(rows)
                fields = {
                    item["column"]: item["type"]
                    for item in schema
                    if item["table"] == name
                }
                prefix = demo + "/" if len(ids) > 1 else ""
                z.writestr(
                    prefix + name + "." + fmt,
                    exports.encode(rows, fmt, list(fields), column_types=fields),
                )
            del data, output, rows
        for name, obj in (("schema", schema), ("metadata", meta), ("template", doc)):
            z.writestr(
                name + ".json",
                json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False),
            )
        z.writestr(
            "data_dictionary.csv",
            exports.encode(schema, "csv", column_types={k: "text" for k in schema[0]}),
        )
        reader = {"parquet": "read_parquet", "csv": "read_csv", "xlsx": "read_excel"}[
            fmt
        ]
        z.writestr(
            "README.md", GUIDE.format(ext=fmt, reader=reader, table=doc["include"][0])
        )
    return out.getvalue()
