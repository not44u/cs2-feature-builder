"""Local CS2 Feature Builder server. Never accept a client-supplied filesystem path."""

import errno
import json
import keyword
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import coach, events, firsts, overviews, package, study, tactics, tracking
from .exports import (
    FORMATS,
    encode,
    results,
    sample,
    tables,
)
from .exports import validate as validate_template
from .features import EXAMPLE, example_template, positions
from .frames import NeedsDemo, parser_for, source
from .maps import BASIC, COACH, PLACES
from .recipe import RESERVED, check, number


def spot_points(data, fallback=()):
    """Bounded visual context from already parsed data, never used to count."""
    rows = data.get("datasets", {}).get("movement") or fallback
    step = max(1, (len(rows) + 2999) // 3000)
    return [
        [row["x"], row["y"], row["z"], row.get("place")]
        for row in rows[::step]
        if all(number(row.get(k), -65536, 65536) for k in "xyz")
    ]


def validate(doc):
    if isinstance(doc, dict) and "workspace" in doc:
        return study.validate(doc)
    return validate_template(doc)


class Request(BaseHTTPRequestHandler):
    # An opt-in stream uses the same connection and never stores jobs or file names.
    streaming = False

    def stream_line(self, message):
        self.wfile.write(json.dumps(message, ensure_ascii=False).encode() + b"\n")
        self.wfile.flush()

    def progress(self, stage, count=None):
        if self.streaming:
            self.stream_line({"stage": stage, "count": count})

    def send_body(self, code, data, mime="application/json"):
        if self.streaming:
            # Headers have already been sent. Keep late failures explicit.
            return self.stream_line({"status": code, "result": data})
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
        if self.path == "/presets.json":
            return self.send_body(
                200,
                {
                    "presets": {name: example_template(name) for name in BASIC},
                    "coaches": {
                        name: example_template(name, coach=True) for name in COACH
                    },
                    "places": PLACES,
                    "reserved": sorted(RESERVED | set(keyword.kwlist)),
                },
            )
        if self.path == "/datasets.json":
            catalog = {
                key: {
                    "template": events.template(key, nicknames=True),
                    "fields": fields,
                }
                for key, fields in events.FIELDS.items()
            }
            catalog["firsts"]["variants"] = {
                event: {
                    "template": events.template("firsts", nicknames=True, event=event),
                    "fields": events.with_names(firsts.fields(event)),
                }
                for event in firsts.SOURCES
            }
            return self.send_body(200, catalog)
        assets = {
            "/": ("builder.html", "text/html"),
            "/builder": ("builder.html", "text/html"),
            "/builder.css": ("builder.css", "text/css"),
            "/builder.js": ("builder.js", "text/javascript"),
            "/availability.js": ("availability.js", "text/javascript"),
            "/studio.js": ("studio.js", "text/javascript"),
            "/studio.css": ("studio.css", "text/css"),
            "/tactical.js": ("tactical.js", "text/javascript"),
            "/radar.js": ("radar.js", "text/javascript"),
            "/spots.js": ("spots.js", "text/javascript"),
            "/report.js": ("report.js", "text/javascript"),
            "/tactical.css": ("tactical.css", "text/css"),
            "/events.js": ("events.js", "text/javascript"),
            "/firsts.js": ("firsts.js", "text/javascript"),
            "/progress.js": ("progress.js", "text/javascript"),
            "/formulas.js": ("formulas.js", "text/javascript"),
            "/locations.js": ("locations.js", "text/javascript"),
            "/fieldNames.js": ("fieldNames.js", "text/javascript"),
            "/coach.js": ("coach.js", "text/javascript"),
            "/rounds.js": ("rounds.js", "text/javascript"),
            "/choices.js": ("choices.js", "text/javascript"),
            "/nuke.json": (EXAMPLE, "application/json"),
            "/strings.js": ("strings.js", "text/javascript"),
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
        check(0 < length <= 131072 and length + 4 < size, "Invalid template / 模板无效")
        doc = json.loads(self.rfile.read(length))
        validate(doc)
        if self.tactical:
            tactics.validate(doc)
        remaining = size - 4 - length
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.dem"
            with path.open("wb") as out:
                while remaining:
                    chunk = self.rfile.read(min(remaining, 1024 * 1024))
                    check(chunk, "Incomplete transfer / 录像传输中断")
                    out.write(chunk)
                    remaining -= len(chunk)
            if self.headers.get("Accept") == "application/x-ndjson":
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True
                self.streaming = True
            if "workspace" in doc:
                return doc, study.load(
                    doc, path=path, progress=self.progress, rosters=self.rosters
                )
            return doc, source(
                doc,
                path,
                progress=self.progress,
                rosters=self.rosters,
                index_places=True,
                tactical=self.tactical,
            )

    @property
    def rosters(self):
        return self.server.__dict__.setdefault("rosters", {})

    def cached(self, doc, key, index_places=False):
        if "workspace" in doc and not self.tactical:
            return study.load(doc, key=key, rosters=self.rosters)
        if self.tactical:
            tactics.validate(doc)
            if key == "sample":
                return tactics.example(doc["map"]), {"ticks": 0, "fresh": False}
            return source(doc, digest=key, rosters=self.rosters, tactical=True)
        if key == "sample":
            return sample(doc), {"ticks": 0, "deaths": False}
        return source(doc, digest=key, rosters=self.rosters, index_places=index_places)

    def do_POST(self):
        self.tactical = (
            self.path in ("/preview", "/extract")
            and self.headers.get("X-CS2-View") == "map"
        )
        if self.path not in (
            "/preview",
            "/download",
            "/validate",
            "/extract",
            "/demo-map",
            "/package",
            "/local-radar",
        ):
            return self.send_body(404, {})
        host = self.headers.get("Host")
        if host not in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        ) or (self.headers.get("Origin") not in (None, "http://" + host)):
            return self.send_body(403, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.path == "/demo-map":
                check(
                    self.headers.get_content_type() == "application/octet-stream"
                    and 16 < size <= 65536,
                    "Invalid header length / 录像头长度无效",
                )
                header = self.rfile.read(size)
                check(
                    len(header) == size and header.startswith(b"PBDEMS2\x00"),
                    "Invalid demo header / 无法识别录像头",
                )
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "header.dem"
                    path.write_bytes(header)
                    name = parser_for(path).parse_header().get("map_name", "").lower()
                return self.send_body(200, {"map": name})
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
                if self.path == "/local-radar":
                    check(
                        set(payload) == {"map"}, "Expected a map ID / 只能传入地图标识"
                    )
                    return self.send_body(200, overviews.local_radar(payload["map"]))
                doc = payload["template"]
                validate(doc)
                if self.path == "/validate":
                    return self.send_body(200, {})
                if self.path == "/package":
                    return self.send_body(
                        200,
                        package.archive(doc, payload["ids"], payload["format"]),
                        "application/zip",
                    )
                if self.path == "/download":
                    check(
                        "workspace" not in doc, "Use dataset export / 请使用数据集导出"
                    )
                    table, fmt, ids = (
                        payload["table"],
                        payload["format"],
                        payload["ids"],
                    )
                    check(
                        table in tables(doc)
                        and fmt in FORMATS
                        and isinstance(ids, list)
                        and 1 <= len(ids) <= 2000,
                        "Invalid export / 导出参数无效",
                    )
                    scope = payload.get("scope")
                    if scope is not None:
                        check(
                            table == "summary"
                            and isinstance(scope, str)
                            and (
                                scope in ("match", "round")
                                or (
                                    scope.isascii()
                                    and scope.isdigit()
                                    and 0 < len(scope) <= 8
                                )
                            ),
                            "Invalid period filter / 时段范围无效",
                        )
                    rows = []
                    for key in dict.fromkeys(ids):
                        rows.extend(results(doc, self.cached(doc, key)[0])[table])
                    if scope is not None:
                        rows = [
                            r
                            for r in rows
                            if r["period"] == scope
                            or (r["period"] == "round" and str(r["round"]) == scope)
                        ]
                    return self.send_body(
                        200, encode(rows, fmt, doc.get("columns")), FORMATS[fmt]
                    )
                data, stats = self.cached(doc, payload["id"], index_places=True)
            self.progress("building")
            if "workspace" in doc:
                return self.send_body(200, study.preview(doc, data, stats))
            if self.tactical:
                return self.send_body(200, tactics.project(data, stats))
            output = results(doc, data)
            if "dataset" in doc:
                kind = doc["dataset"]
                rows = output[kind]
                candidates = (
                    list(firsts.rows(doc, data))
                    if kind == "firsts"
                    else data["datasets"][tracking.key(doc)]
                )
                options = {
                    k: sorted({r[k] for r in candidates if r.get(k)})
                    for k in ("weapon", "player_id", "place", "item")
                }
                options["round"] = sorted({r["round"] for r in data["rounds"]})
                return self.send_body(
                    200,
                    {
                        "tables": {kind: rows[:200]},
                        "count": len(rows),
                        "id": data["demo"],
                        "reads": stats,
                        "options": options,
                        "spot_points": spot_points(data, candidates),
                        "names": {
                            pid: data.get("roster", {}).get(pid, pid)
                            for pid in options["player_id"]
                        },
                    },
                )
            result = {
                "tables": output,
                "review_events": coach.review_events(doc, data),
                "id": data["demo"],
                "reads": stats,
                "dots": positions(data, doc),
                "spot_points": spot_points(data),
                "place_names": data.get("place_names", []),
                "inventory": sorted(
                    {
                        item
                        for frame in data["frames"].values()
                        for p in frame
                        for item in (p.get("inventory") or [])
                        if isinstance(item, str) and item
                    }
                ),
            }
        except ConnectionError:
            if self.streaming:
                return
            raise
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


class LocalServer(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR lets two previews bind to the same address.
    allow_reuse_address = False


def local_server(port, auto_open):
    try:
        return LocalServer(("127.0.0.1", port), Request)
    except OSError as exc:
        busy = exc.errno == errno.EADDRINUSE or getattr(exc, "winerror", None) in (
            10048,
            10013,
        )
        if not (port and auto_open and busy):
            raise
        return LocalServer(("127.0.0.1", 0), Request)


def serve(port, auto_open):
    with local_server(port, auto_open) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url, flush=True)
        if auto_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
