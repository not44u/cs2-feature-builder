"""Local calculator and demo builder. Never accept a client-supplied filesystem path."""

import errno
import json
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .demos import example
from .economy import (
    MODES,
    BuyPlan,
    RoundEvent,
    example_match,
    integer,
    require,
    simulate_round,
)
from .exports import FORMATS, encode
from .features import EXAMPLE, TABLES, compute, positions, synthetic
from .frames import NeedsDemo, source
from .recipe import check, validate


def play_round(state, move):
    require(isinstance(move, dict), "回合参数无效")
    for side in ("ct", "t"):
        mode = move[side]
        require(mode in MODES, "无效购买方案")
        state.buy_team(side, BuyPlan(mode))
    outcome = move["result"]
    require(outcome in ("ct", "t", "time", "defuse", "bomb"), "无效回合结果")
    event = RoundEvent(
        winner=outcome if outcome in ("ct", "t") else "",
        bomb_planted=outcome in ("defuse", "bomb"),
        defused=outcome == "defuse",
        exploded=outcome == "bomb",
        time_expired=outcome == "time",
    )
    return simulate_round(state, event, record=False)


def transition(state, receipt):
    """Expose round boundaries without parsing translated display strings."""
    if state.done:
        return {"kind": "end", "winner": receipt.winning_team}
    if receipt.note:
        return {
            "kind": "overtime" if state.overtime_round == 1 else "swap",
            "cash": receipt.ledger[0]["next"],
        }
    return None


def compare_buys(state, move):
    """Settle one hypothetical round per mode, tracking the squad across swaps."""
    require(
        isinstance(move, dict) and move.get("side") in ("ct", "t"), "请选择比较阵营"
    )
    if state.done:
        return []
    side = move["side"]
    plans = []
    for mode in MODES:
        branch = state.clone()
        squad = branch.team(side)
        receipt = play_round(branch, {**move, side: mode})
        paid = sum(row["spent"] for row in receipt.ledger if row["side"] == side)
        plans.append(
            {
                "mode": mode,
                "spent": paid,
                "next_cash": None if branch.done else squad.total_cash(),
                "kept": None
                if branch.done
                else sum(p.value(branch.rules) for p in squad.players),
                "note": receipt.note,
                "transition": transition(branch, receipt),
            }
        )
    return plans


def calculate(payload):
    state = example_match()
    if payload.get("start") == "pistol":
        for team in state.teams.values():
            team.score = 0
            team.loss_streak = state.rules["first"]
            for player in team.players:
                player.cash = 800
    else:
        require(payload.get("start") == "mid", "未知起点")
    initial = payload.get("cash")
    if initial is not None:
        require(isinstance(initial, list) and len(initial) == 10, "需要十人现金")
        for player, amount in zip(state.players(), initial):
            player.cash = integer(amount, "现金")
    history = payload.get("rounds", [])
    require(isinstance(history, list) and len(history) <= 120, "回合列表无效")
    log = []
    for move in history:
        receipt = play_round(state, move)
        log.append(
            {
                "round": receipt.round_number,
                "winner": receipt.winning_team,
                "result": move["result"],
                "reason": receipt.reason,
                "note": receipt.note,
                "transition": transition(state, receipt),
            }
        )
    output = {
        "teams": [
            {
                "name": t.name,
                "side": t.side.upper(),
                "score": t.score,
                "players": [
                    {"name": p.name, "cash": p.cash, "gear": p.items()}
                    for p in t.players
                ],
            }
            for t in state.teams.values()
        ],
        "ledger": state.last.ledger if state.last else [],
        "log": log,
        "done": state.done,
        "round": state.round_number,
        "sample": example(),
    }
    if "compare" in payload:
        output["comparison"] = compare_buys(state, payload["compare"])
    return output


class Request(BaseHTTPRequestHandler):
    def send_body(self, code, data, mime="application/json"):
        body = (
            data
            if isinstance(data, bytes)
            else json.dumps(data, ensure_ascii=False).encode()
        )
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        assets = {
            "/": ("index.html", "text/html"),
            "/builder": ("builder.html", "text/html"),
            "/builder.css": ("builder.css", "text/css"),
            "/builder.js": ("builder.js", "text/javascript"),
            "/nuke.json": (EXAMPLE, "application/json"),
            "/strings.js": ("strings.js", "text/javascript"),
            "/ui.js": ("ui.js", "text/javascript"),
        }
        if self.path not in assets:
            return self.send_body(404, {})
        name, mime = assets[self.path]
        file = name if isinstance(name, Path) else Path(__file__).with_name(name)
        self.send_body(200, file.read_bytes(), mime)

    def upload(self, size):
        check(
            self.headers.get_content_type() == "application/octet-stream"
            and 4 < size <= 8 * 1024**3,
            "Invalid demo size / 录像大小无效",
        )
        length = int.from_bytes(self.rfile.read(4), "big")
        check(0 < length <= 32768 and length + 4 < size, "Invalid template / 模板无效")
        doc = json.loads(self.rfile.read(length))
        validate(doc)
        remaining = size - 4 - length
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.dem"
            with path.open("wb") as out:
                while remaining:
                    chunk = self.rfile.read(min(remaining, 1024 * 1024))
                    check(chunk, "Incomplete transfer / 录像传输中断")
                    out.write(chunk)
                    remaining -= len(chunk)
            return doc, source(doc, path)

    @staticmethod
    def cached(doc, key):
        if key == "sample":
            return synthetic(doc), {"ticks": 0, "deaths": False}
        return source(doc, digest=key)

    def do_POST(self):
        host = self.headers.get("Host")
        if host not in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        ) or (self.headers.get("Origin") not in (None, "http://" + host)):
            return self.send_body(403, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.path == "/extract":
                doc, (data, stats) = self.upload(size)
            else:
                check(
                    self.headers.get_content_type() == "application/json"
                    and 0 < size <= 262144,
                    "Invalid request / 请求无效",
                )
                payload = json.loads(self.rfile.read(size))
                check(isinstance(payload, dict), "Invalid request / 请求无效")
                if self.path == "/calculate":
                    return self.send_body(200, calculate(payload))
                doc = payload["template"]
                validate(doc)
                if self.path == "/validate":
                    return self.send_body(200, {})
                if self.path == "/download":
                    table, fmt, ids = (
                        payload["table"],
                        payload["format"],
                        payload["ids"],
                    )
                    check(
                        table in TABLES
                        and fmt in FORMATS
                        and isinstance(ids, list)
                        and 1 <= len(ids) <= 2000,
                        "Invalid export / 导出参数无效",
                    )
                    rows = []
                    for key in dict.fromkeys(ids):
                        rows.extend(compute(doc, self.cached(doc, key)[0])[table])
                    return self.send_body(200, encode(rows, fmt), FORMATS[fmt])
                check(self.path == "/preview", "Invalid request / 请求无效")
                data, stats = self.cached(doc, payload["id"])
            result = {
                "tables": compute(doc, data),
                "id": data["demo"],
                "reads": stats,
                "dots": positions(data, doc),
            }
        except NeedsDemo as err:
            return self.send_body(409, {"error": str(err)})
        except (ValueError, KeyError, TypeError, RecursionError, RuntimeError) as err:
            return self.send_body(400, {"error": str(err)})
        except ImportError:
            return self.send_body(
                400, {"error": "Install / 请安装 requirements-demo.txt"}
            )
        except BaseException as err:
            if (
                not isinstance(err, Exception)
                and type(err).__name__ != "PanicException"
            ):
                raise
            return self.send_body(
                400,
                {
                    "error": "Check demo, disk space and dependencies / 检查录像、磁盘空间和依赖"
                },
            )
        self.send_body(200, result)


def serve(port, auto_open, builder=False):
    try:
        local = ThreadingHTTPServer(("127.0.0.1", port), Request)
    except OSError as exc:
        if not (builder and auto_open and exc.errno == errno.EADDRINUSE):
            raise
        local = ThreadingHTTPServer(("127.0.0.1", 0), Request)
    with local as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        if builder:
            url += "builder"
        print(url, flush=True)
        if auto_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
