"""Stateless, local-only round calculator. Opening the page starts no background jobs."""

import json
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
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        assets = {
            "/": ("index.html", "text/html"),
            "/strings.js": ("strings.js", "text/javascript"),
            "/ui.js": ("ui.js", "text/javascript"),
        }
        if self.path not in assets:
            return self.send_body(404, {})
        name, mime = assets[self.path]
        self.send_body(200, Path(__file__).with_name(name).read_bytes(), mime)

    def do_POST(self):
        if (
            self.path != "/calculate"
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send_body(400, {"error": "请求格式错误"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            require(0 < size <= 32768, "请求大小无效")
            doc = json.loads(self.rfile.read(size))
            require(isinstance(doc, dict), "缺少局面")
            result = calculate(doc)
        except (ValueError, KeyError, TypeError, RecursionError) as err:
            return self.send_body(400, {"error": str(err)})
        self.send_body(200, result)


def serve(port, auto_open):
    with ThreadingHTTPServer(("127.0.0.1", port), Request) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url, flush=True)
        if auto_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
