"""A pretend can2gauge for testing Can2GaugeLogger without a car: the web API over HTTP (the logger routes, status,
settings, signals, actions) and the USB bench console on a pseudo-terminal (Linux / macOS), answering the way firmware
1.x does - the console has no /api/log routes, and prints debug lines between its answers.

    python dev/fake_gauge.py --http 8080 --serial     # prints the pty path to open as the serial port
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from can2gauge_logger.protocol import build_piece  # noqa: E402

SIGNALS = [
    ("none", "None", ""),
    ("rpm", "RPM", "rpm"),
    ("boost", "Boost", "bar"),
    ("coolant", "Coolant", "\u00b0C"),
    ("speed", "Speed", "km/h"),
    ("throttle", "Throttle", "%"),
    ("lambda", "Lambda", ""),
    ("battery", "Battery", "V"),
]


class FakeGauge:
    def __init__(self, version: str = "1.7.0", capacity: int = 100000):
        self.version = version
        self.boot = time.perf_counter()  # high resolution on Windows too (monotonic ticks every ~16 ms there)
        self.capacity = capacity
        self.lock = threading.Lock()
        self.settings = {"log": {"signals": ["rpm", "boost", "coolant"] + ["none"] * 13, "rateHz": 10,
                                 "autoStart": 0, "manualChannels": 1}}
        self.session = 0
        self.running = False
        self.paused = False
        self.start_ms = 0
        self.total = 0
        self.samples: list[tuple[int, list[float]]] = []  # the ring (only the last `capacity` kept)
        self.channels: list[str] = []
        self.rate = 10
        self.stale = set()          # keys reported NaN
        self.offline = False        # HTTP answers nothing (a WiFi dropout)
        self.requests = 0
        self._stop = False
        threading.Thread(target=self._logger_task, daemon=True).start()

    def millis(self) -> int:
        return int((time.perf_counter() - self.boot) * 1000)

    def value(self, key: str, t: float) -> float:
        if key in self.stale:
            return math.nan
        return {
            "rpm": 2500 + 2000 * math.sin(t / 3),
            "boost": max(0.0, 1.2 * math.sin(t / 3)),
            "coolant": 80 + 10 * (1 - math.exp(-t / 60)),
            "speed": 60 + 40 * math.sin(t / 10),
            "throttle": 50 + 50 * math.sin(t / 2),
            "lambda": 1.0 + 0.05 * math.sin(t),
            "battery": 13.9,
        }.get(key, 0.0)

    def _logger_task(self) -> None:
        next_due = time.monotonic()
        while not self._stop:
            with self.lock:
                rate = self.rate
                if self.running and not self.paused:
                    now = self.millis()
                    t = now / 1000
                    self.samples.append((now, [self.value(k, t) for k in self.channels]))
                    if len(self.samples) > self.capacity:
                        del self.samples[: len(self.samples) - self.capacity]
                    self.total += 1
            next_due += 1.0 / rate
            time.sleep(max(0.0, next_due - time.monotonic()))
            if next_due < time.monotonic() - 1:
                next_due = time.monotonic()

    # ----- the API, shared by HTTP and the console -----
    def status(self) -> dict:
        t = self.millis() / 1000
        signals = {}
        for key, name, unit in SIGNALS[1:]:
            value = self.value(key, t)
            if math.isnan(value):
                continue
            signals[key] = {"v": f"{value:.3f}", "n": name, "u": unit, "d": 1}
        return {"version": self.version, "uptime": int(t), "heap": 100000, "signals": signals, "can": {}}

    def log_status(self) -> dict:
        with self.lock:
            oldest = self.total - self.capacity if self.total > self.capacity else 0
            names = {k: (n, u) for k, n, u in SIGNALS}
            return {"running": self.running, "paused": self.paused, "session": self.session, "rateHz": self.rate,
                    "recordBytes": 4 + 4 * len(self.channels), "capacity": self.capacity, "total": self.total,
                    "oldest": oldest, "startMs": self.start_ms, "nowMs": self.millis(), "bufferKb": 4096,
                    "memoryKb": 4096, "error": "",
                    "channels": [{"key": k, "name": names[k][0], "unit": names[k][1]} for k in self.channels]}

    def log_data(self, start: int, max_count: int) -> bytes:
        with self.lock:
            oldest = self.total - len(self.samples)
            start = max(start, oldest)
            max_count = min(max_count, 65536 // (4 + 4 * max(1, len(self.channels))))
            index = start - oldest
            piece = self.samples[index: index + max_count] if index >= 0 else []
            return build_piece(self.session, start, piece, len(self.channels))

    def action(self, body: dict) -> dict:
        name = body.get("action")
        with self.lock:
            if name == "logStart":
                log = self.settings["log"]
                self.channels = [k for k in log["signals"] if k and k != "none"]
                if not self.channels:
                    return {"error": "pick at least one value to record"}
                self.rate = int(log.get("rateHz", 10))
                self.session += 1
                self.samples = []
                self.total = 0
                self.start_ms = self.millis()
                self.running = True
                return {"status": "recording"}
            if name == "logStop":
                self.running = False
                return {"status": "stopped - the recording stays until the next Start"}
            if name == "logClear":
                self.running = False
                self.session += 1
                self.samples = []
                self.total = 0
                self.channels = []
                return {"status": "recording cleared"}
        return {"error": "unknown action"}

    def post_settings(self, body: dict) -> dict:
        with self.lock:
            for key, value in body.items():
                if isinstance(value, dict):
                    self.settings.setdefault(key, {}).update(value)
        return {"status": "saved"}

    def catalogue(self) -> dict:
        return {"signals": [{"key": k, "name": n, "unit": u, "min": 0, "max": 100, "redline": 0} for k, n, u in SIGNALS],
                "styles": ["Needle"]}

    # ----- HTTP -----
    def serve_http(self, port: int = 0) -> ThreadingHTTPServer:
        gauge = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, code: int, body: bytes, kind: str = "application/json"):
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                gauge.requests += 1
                if gauge.offline:
                    self.close_connection = True
                    time.sleep(2.5)
                    return
                url = urlparse(self.path)
                if url.path == "/api/status":
                    return self._send(200, json.dumps(gauge.status()).encode())
                if url.path == "/api/log":
                    return self._send(200, json.dumps(gauge.log_status()).encode())
                if url.path == "/api/log/data":
                    query = parse_qs(url.query)
                    data = gauge.log_data(int(query.get("from", ["0"])[0]), int(query.get("max", ["2000"])[0]))
                    return self._send(200, data, "application/octet-stream")
                if url.path == "/api/settings":
                    return self._send(200, json.dumps(gauge.settings).encode())
                if url.path == "/api/signals":
                    return self._send(200, json.dumps(gauge.catalogue()).encode())
                self._send(404, b"Not found", "text/plain")

            def do_POST(self):
                gauge.requests += 1
                if gauge.offline:
                    self.close_connection = True
                    time.sleep(2.5)
                    return
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                if self.path == "/api/action":
                    return self._send(200, json.dumps(gauge.action(body)).encode())
                if self.path == "/api/settings":
                    return self._send(200, json.dumps(gauge.post_settings(body)).encode())
                self._send(404, b"Not found", "text/plain")

        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server

    # ----- the USB console on a pty -----
    def serve_console(self, debug_noise: bool = True, logdata: bool = False) -> str:
        """logdata=True answers like firmware 1.7.2: PING says "logdata":1, GET /api/log and LOGDATA work."""
        import pty
        import tty

        master, slave = pty.openpty()
        tty.setraw(slave)
        path = os.ttyname(slave)
        gauge = self

        def reply(code: int, data) -> None:
            os.write(master, f"@@C2G {code} {json.dumps(data, separators=(',', ':'))}\n".encode())

        def send_bytes(data: bytes) -> None:  # the way the firmware's consoleSendBytes / FILEGET send a block
            import base64
            import zlib

            reply(200, {"size": len(data)})
            for at in range(0, len(data), 576):
                os.write(master, b"@@B64 " + base64.b64encode(data[at:at + 576]) + b"\n")
            reply(200, {"size": len(data), "crc32": zlib.crc32(data)})

        def run():
            buffer = b""
            while not gauge._stop:
                try:
                    chunk = os.read(master, 4096)
                except OSError:
                    return
                buffer += chunk
                while b"\n" in buffer:
                    raw, buffer = buffer.split(b"\n", 1)
                    line = raw.decode().strip("\r")
                    if not line:
                        continue
                    if debug_noise:
                        os.write(master, b"[  1234][I] LOGGER: tick\n")
                    if line == "PING":
                        answer = {"version": gauge.version, "uptime": gauge.millis() // 1000}
                        if logdata:
                            answer["logdata"] = 1
                        reply(200, answer)
                    elif logdata and line == "GET /api/log":
                        reply(200, gauge.log_status())
                    elif logdata and (line == "LOGDATA" or line.startswith("LOGDATA ")):
                        parts = (line.split() + ["0", "0"])[1:3]
                        start, count = int(parts[0]), int(parts[1]) or 2000
                        with gauge.lock:
                            record = 4 + 4 * max(1, len(gauge.channels))
                        send_bytes(gauge.log_data(start, min(count, 16384 // record)))
                    elif line == "GET /api/status":
                        reply(200, gauge.status())
                    elif line == "GET /api/settings":
                        reply(200, gauge.settings)
                    elif line == "GET /api/signals":
                        reply(200, gauge.catalogue())
                    elif line.startswith("POST /api/action "):
                        reply(200, gauge.action(json.loads(line.split(" ", 2)[2])))
                    elif line.startswith("POST /api/settings "):
                        reply(200, gauge.post_settings(json.loads(line.split(" ", 2)[2])))
                    elif line.startswith("GET ") or line.startswith("POST "):
                        reply(404, {"error": "not a console route"})
                    else:
                        reply(400, {"error": "unknown command"})

        threading.Thread(target=run, daemon=True).start()
        self._pty = (master, slave)
        return path

    def stop(self) -> None:
        self._stop = True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--http", type=int, default=8080, help="HTTP port (0 = none)")
    parser.add_argument("--serial", action="store_true", help="also open the USB console on a pseudo-terminal")
    args = parser.parse_args()
    gauge = FakeGauge()
    if args.http:
        gauge.serve_http(args.http)
        print(f"web API on http://127.0.0.1:{args.http}")
    if args.serial:
        print(f"USB console on {gauge.serve_console()}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
