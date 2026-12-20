"""The two ways to talk to a gauge: its web API over WiFi, and its USB bench console over the serial port.

Both answer the same JSON for the routes they share. The USB console (firmware can2gauge_Console.cpp) takes one
command per line and answers one line "@@C2G <code> <json>"; everything else on the serial is the gauge's debug output:

    PING                  -> @@C2G 200 {"version": "...", "uptime": s}
    GET <path>            -> the same JSON the web UI gets (status, settings, signals, ...)
    POST <path> <json>    -> settings and action posts

The console starts only if a PC is on the USB port when the gauge boots, and it cannot serve routes that need query
parameters (so not /api/log/data).
"""

from __future__ import annotations

import json
import threading
import time
from typing import Any

import requests

CONSOLE_MARK = "@@C2G "
CONSOLE_LINE_MAX = 1500  # the console takes lines up to 1600 characters


class TransportError(Exception):
    """The gauge didn't answer, or answered something unreadable."""


class GaugeRefused(Exception):
    """The gauge answered and said no (e.g. "pick at least one value to record"). Not a lost connection."""


class NotSupported(TransportError):
    """The gauge answered, but this route isn't available over this transport (or on this firmware)."""


class Transport:
    kind = "?"
    description = "?"

    def get_json(self, path: str, timeout: float | None = None) -> Any:
        raise NotImplementedError

    def post_json(self, path: str, body: dict, timeout: float | None = None) -> Any:
        raise NotImplementedError

    def get_log_data(self, start: int, max_count: int) -> bytes:
        raise NotSupported("the recording can't be copied over this connection")

    @property
    def supports_log_data(self) -> bool:
        return False

    def close(self) -> None:
        pass

    def action(self, name: str, **extra) -> dict:
        body = {"action": name}
        body.update(extra)
        answer = self.post_json("/api/action", body)
        if isinstance(answer, dict) and answer.get("error"):
            raise GaugeRefused(str(answer["error"]))
        return answer if isinstance(answer, dict) else {}


class HttpTransport(Transport):
    kind = "wifi"

    def __init__(self, host: str, timeout: float = 3.0):
        host = host.strip().rstrip("/")
        if not host.startswith("http://") and not host.startswith("https://"):
            host = "http://" + host
        self.base = host
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "Can2GaugeLogger"
        self.description = host.split("://", 1)[1]

    def _request(self, method: str, path: str, timeout: float | None, **kwargs) -> requests.Response:
        try:
            response = self.session.request(method, self.base + path, timeout=timeout or self.timeout, **kwargs)
        except requests.RequestException as error:
            raise TransportError(f"no answer from {self.description}: {error.__class__.__name__}") from error
        if response.status_code == 404:
            raise NotSupported(f"{path} isn't on this gauge (older firmware?)")
        return response

    def get_json(self, path: str, timeout: float | None = None) -> Any:
        response = self._request("GET", path, timeout)
        try:
            return response.json()
        except ValueError as error:
            raise TransportError(f"{path}: not JSON") from error

    def post_json(self, path: str, body: dict, timeout: float | None = None) -> Any:
        response = self._request("POST", path, timeout, json=body)
        try:
            return response.json()
        except ValueError:
            return {"status": response.text}

    @property
    def supports_log_data(self) -> bool:
        return True

    def get_log_data(self, start: int, max_count: int) -> bytes:
        response = self._request("GET", f"/api/log/data?from={int(start)}&max={int(max_count)}", None)
        return response.content

    def close(self) -> None:
        self.session.close()


class SerialTransport(Transport):
    kind = "serial"

    def __init__(self, port: str, timeout: float = 3.0, serial_factory=None):
        import serial  # pyserial

        self.port_name = port
        self.timeout = timeout
        self.description = port
        self.lock = threading.Lock()
        self.debug_lines: list[str] = []  # the gauge's own debug output, last few lines (shown in the event log)
        factory = serial_factory or serial.Serial
        try:
            port_obj = factory()
            port_obj.port = port
            port_obj.baudrate = 115200   # ignored by the ESP32-S3's USB serial, needed by the API
            port_obj.timeout = 0.05
            port_obj.write_timeout = 2.0
            # DTR and RTS low: on the ESP32-S3's USB serial some DTR / RTS changes reset the chip
            port_obj.dtr = False
            port_obj.rts = False
            port_obj.open()
        except Exception as error:  # serial.SerialException, OSError
            raise TransportError(f"can't open {port}: {error}") from error
        self.serial = port_obj
        self._pending = b""

    def _read_line(self, deadline: float) -> str | None:
        while time.monotonic() < deadline:
            newline = self._pending.find(b"\n")
            if newline >= 0:
                line = self._pending[:newline]
                self._pending = self._pending[newline + 1:]
                return line.decode("utf-8", "replace").rstrip("\r")
            try:
                chunk = self.serial.read(max(1, self.serial.in_waiting or 1))
            except Exception as error:
                raise TransportError(f"{self.port_name} went away: {error}") from error
            if chunk:
                self._pending += chunk
        return None

    def command(self, line: str, timeout: float | None = None) -> tuple[int, Any]:
        """Sends one console line; returns (code, parsed JSON)."""
        if len(line) > CONSOLE_LINE_MAX:
            raise TransportError("command too long for the USB console")
        with self.lock:
            try:
                self.serial.reset_input_buffer()  # a late answer to an earlier command mustn't be taken for this one
            except Exception:
                pass
            self._pending = b""
            try:
                self.serial.write((line + "\n").encode("utf-8"))
                self.serial.flush()
            except Exception as error:
                raise TransportError(f"{self.port_name}: write failed: {error}") from error
            deadline = time.monotonic() + (timeout or self.timeout)
            while True:
                text = self._read_line(deadline)
                if text is None:
                    raise TransportError(f"no answer on {self.port_name} (is the USB console running?)")
                mark = text.find(CONSOLE_MARK)
                if mark < 0:
                    if text.strip():
                        self.debug_lines.append(text)
                        del self.debug_lines[:-50]
                    continue
                reply = text[mark + len(CONSOLE_MARK):]
                code_text, _, json_text = reply.partition(" ")
                try:
                    code = int(code_text)
                except ValueError:
                    continue
                try:
                    data = json.loads(json_text) if json_text.strip() else {}
                except ValueError as error:
                    raise TransportError(f"unreadable answer on {self.port_name}") from error
                return code, data

    def _check(self, path: str, code: int, data: Any) -> Any:
        if code == 404:
            raise NotSupported(f"{path} isn't available over the USB console")
        if code >= 400 and isinstance(data, dict) and "error" in data:
            raise TransportError(str(data["error"]))
        return data

    def ping(self, timeout: float = 1.5) -> dict:
        code, data = self.command("PING", timeout)
        return data if isinstance(data, dict) else {}

    def get_json(self, path: str, timeout: float | None = None) -> Any:
        code, data = self.command("GET " + path, timeout)
        return self._check(path, code, data)

    def post_json(self, path: str, body: dict, timeout: float | None = None) -> Any:
        text = json.dumps(body, separators=(",", ":"))
        code, data = self.command(f"POST {path} {text}", timeout)
        return self._check(path, code, data)

    def close(self) -> None:
        try:
            self.serial.close()
        except Exception:
            pass
