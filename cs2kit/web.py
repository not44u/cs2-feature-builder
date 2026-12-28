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
        require(isinstance(move, dict), "回合参数无效")
        for side in ("ct", "t"):
            mode = move[side]
            require(mode in MODES[:4], "无效购买方案")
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
        receipt = simulate_round(state, event)
        log.append(
            {
                "round": receipt.round_number,
                "winner": receipt.winning_team,
                "reason": receipt.reason,
                "note": receipt.note,
            }
        )
    return {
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
        if self.path != "/":
            return self.send_body(404, {})
        self.send_body(
            200, Path(__file__).with_name("index.html").read_bytes(), "text/html"
        )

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
