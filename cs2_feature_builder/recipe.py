"""Small, versioned JSON feature language. Interpret a closed set of AST nodes."""

import ast
import keyword
import math
import operator
import re

METRICS = ("current_equip_value", "health", "armor_value", "balance", "X", "Y", "Z")
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Not: operator.not_,
    ast.And: all,
    ast.Or: any,
}
RESERVED = {"demo", "round", "map", "field", "available_s", "status", "winner", "end_s"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def number(x, low=0, high=300):
    return type(x) in (int, float) and low <= x <= high


def expression(text, previous):
    check(
        isinstance(text, str) and 0 < len(text) <= 256 and text.isascii(),
        "Formula length / 公式长度 1–256",
    )
    try:
        node = ast.parse(text.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError) as exc:
        raise ValueError("Invalid formula / 公式语法错误") from exc
    refs = set()
    nodes = list(ast.walk(node))
    check(len(nodes) <= 96, "Formula too complex / 公式太复杂")
    for n in nodes:
        if isinstance(n, ast.Name):
            check(n.id in previous, f"Unknown or later field / 未定义或后置字段 {n.id}")
            refs.add(n.id)
        elif isinstance(n, ast.Constant):
            check(number(n.value, -1e9, 1e9), "Numeric constants only / 仅支持数字常量")
        elif type(n) not in OPS and not isinstance(
            n, (ast.Load, ast.UnaryOp, ast.BinOp, ast.BoolOp, ast.Compare)
        ):
            raise ValueError("Unsupported operation / 不支持此运算")
    check(refs, "Reference an earlier field / 请引用前面的字段")
    return node, refs


def evaluate(n, values):
    if isinstance(n, ast.Name):
        return values[n.id]
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.Compare):
        left = evaluate(n.left, values)
        for op, item in zip(n.ops, n.comparators):
            right = evaluate(item, values)
            if not OPS[type(op)](left, right):
                return 0
            left = right
        return 1
    fn = OPS[type(n.op)]
    if isinstance(n, ast.BoolOp):
        return int(fn(evaluate(x, values) for x in n.values))
    if isinstance(n, ast.UnaryOp):
        result = fn(evaluate(n.operand, values))
    else:
        result = fn(evaluate(n.left, values), evaluate(n.right, values))
    if not math.isfinite(result) or abs(result) > 1e15:
        raise ArithmeticError
    return int(result) if isinstance(result, bool) else result


def validate_snapshot(f):
    check(
        f.keys()
        <= {
            "id",
            "kind",
            "at",
            "side",
            "life",
            "place",
            "box",
            "box_name",
            "weapon",
            "gear",
            "min_value",
            "agg",
            "metric",
        },
        "Unknown filter / 未知筛选项",
    )
    check(number(f.get("at")), "Seconds / 秒数 0–300")
    check(
        f.get("side", "any") in ("CT", "T", "any")
        and f.get("life", "alive") in ("alive", "dead", "any")
        and f.get("gear", "any") in ("any", "helmet", "defuser", "armor")
        and number(f.get("min_value", 0), 0, 100000),
        "Invalid player filters / 选手筛选无效",
    )
    for key in ("place", "weapon"):
        text = f.get(key, "")
        check(
            (key != "place" or key not in f or text)
            and isinstance(text, str)
            and len(text) <= 64
            and text == text.strip()
            and (not text or text.isprintable()),
            f"Invalid / 无效 {key}",
        )
    validate_box(f)
    check(
        f.get("agg", "count") in ("count", "sum", "mean", "min", "max", "median", "std")
        and f.get("metric", "current_equip_value") in METRICS,
        "Invalid metric / 聚合无效",
    )


def validate_box(f):
    if "box_name" in f:
        name = f["box_name"]
        check(
            "box" in f
            and isinstance(name, str)
            and 1 <= len(name) <= 40
            and name == name.strip()
            and name.isprintable(),
            "Invalid spot name / 点位名称仅用于三维框，限 1–40 个可见字符",
        )
    if "box" in f:
        bounds = f["box"]
        check(
            not f.get("place")
            and isinstance(bounds, list)
            and len(bounds) == 6
            and all(number(x, -65536, 65536) for x in bounds)
            and all(a < b for a, b in zip(bounds[::2], bounds[1::2])),
            "Use a place OR an ordered XYZ box / 请选择标签或有效的三维框",
        )


def validate(doc):
    from . import coach

    check(
        isinstance(doc, dict)
        and set(doc) == {"version", "map", "cutoff", "fields"}
        and type(doc["version"]) is int
        and doc["version"] == 1,
        "Expected a v1 template / 需要 v1 模板",
    )
    check(
        isinstance(doc["map"], str)
        and re.fullmatch(r"\*|[a-z0-9_]{1,64}", doc["map"])
        and number(doc["cutoff"]),
        "Check map and cutoff / 检查地图和截止时间",
    )
    fields = doc["fields"]
    check(
        isinstance(fields, list) and 1 <= len(fields) <= 64,
        "1–64 fields / 需要 1–64 个字段",
    )
    seen, formulas, match_fields = set(), {}, set()
    for index, f in enumerate(fields, 1):
        check(isinstance(f, dict), f"Invalid field / 字段无效 #{index}")
        key = f.get("id")
        check(
            isinstance(key, str)
            and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,39}", key)
            and key not in seen | RESERVED
            and not keyword.iskeyword(key),
            f"Invalid or duplicate ID / 字段名无效或重复 #{index}",
        )
        kind = f.get("kind")
        if kind == "snapshot":
            validate_snapshot(f)
        elif kind in coach.KINDS:
            coach.validate_field(f)
            if f.get("period") == "match":
                match_fields.add(key)
        elif kind == "formula":
            check(set(f) == {"id", "kind", "expr"}, "Invalid formula / 公式无效")
            formulas[key] = expression(f["expr"], seen)
            check(
                not match_fields.intersection(formulas[key][1]),
                "Round formulas cannot use match totals / 逐回合公式不能引用整场汇总",
            )
        elif kind == "trade":
            check(
                set(f) == {"id", "kind", "window"} and number(f["window"], 0.1, 60),
                "Trade window / 补枪窗口 0.1–60 s",
            )
        else:
            raise ValueError("Invalid field type / 字段类型无效")
        seen.add(key)
    return formulas
