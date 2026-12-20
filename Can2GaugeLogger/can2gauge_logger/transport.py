"""The two ways to talk to a gauge: its web API over WiFi, and its USB bench console over the serial port.

Both answer the same JSON for the routes they share. The USB console (firmware can2gauge_Console.cpp) takes one
command per line and answers one line "@@C2G <code> <json>"; everything else on the serial is the gauge's debug output:

    PING                  -> @@C2G 200 {"version": "...", "uptime": s}
    GET <path>            -> the same JSON the web UI gets (status, settings, signals, ...)
    POST <path> <json>    -> settings and action posts

Firmware 1.7.2 and later also answer GET /api/log and LOGDATA <from> <max> (the /api/log/data bytes, sent like FILEGET:
"@@B64" lines and a CRC32), say "logdata":1 in PING, and start the console whether or not a PC was there at power-up.
Older firmware starts the console only if a PC is on the USB port when the gauge boots, and has no way to copy the
recording over USB (so the app logs live values there).
"""

from __future__ import annotations

import base64
import binascii
import json
import threading
import time
import zlib
from typing import Any

import requests

CONSOLE_MARK = "@@C2G "
DATA_MARK = "@@B64 "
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
        self.has_log_data = False  # set by ping()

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

    def _send(self, line: str) -> None:
        if len(line) > CONSOLE_LINE_MAX:
            raise TransportError("command too long for the USB console")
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

    def _next_reply(self, deadline: float, data_lines: list[bytes] | None = None) -> tuple[int, Any]:
        """The next "@@C2G <code> <json>" line. Debug lines are kept aside; "@@B64" lines go to data_lines if given."""
        while True:
            text = self._read_line(deadline)
            if text is None:
                raise TransportError(f"no answer on {self.port_name} (is the USB console running?)")
            if data_lines is not None and text.startswith(DATA_MARK):
                try:
                    data_lines.append(base64.b64decode(text[len(DATA_MARK):].strip(), validate=True))
                except (binascii.Error, ValueError) as error:
                    raise TransportError(f"damaged data line on {self.port_name}") from error
                continue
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

    def command(self, line: str, timeout: float | None = None) -> tuple[int, Any]:
        """Sends one console line; returns (code, parsed JSON)."""
        with self.lock:
            self._send(line)
            return self._next_reply(time.monotonic() + (timeout or self.timeout))

    def get_bytes(self, line: str, timeout: float | None = None) -> bytes:
        """A command answered the way FILEGET answers: @@C2G 200 {"size"}, "@@B64" lines, @@C2G 200 {"size","crc32"}.
        The size and the CRC32 are checked."""
        with self.lock:
            self._send(line)
            deadline = time.monotonic() + (timeout or self.timeout)
            code, head = self._next_reply(deadline)
            if code == 400 and isinstance(head, dict) and head.get("error") == "unknown command":
                raise NotSupported(f"{line.split()[0]} isn't on this gauge's USB console (older firmware)")
            if code != 200 or not isinstance(head, dict) or "size" not in head:
                raise TransportError(f"{line.split()[0]}: {head.get('error') if isinstance(head, dict) else head}")
            pieces: list[bytes] = []
            code, tail = self._next_reply(deadline, pieces)
        data = b"".join(pieces)
        if code != 200 or not isinstance(tail, dict) or tail.get("size") != len(data) or len(data) != head["size"]:
            raise TransportError(f"{line.split()[0]}: incomplete answer ({len(data)} of {head['size']} bytes)")
        if "crc32" in tail and int(tail["crc32"]) != zlib.crc32(data):
            raise TransportError(f"{line.split()[0]}: check value wrong - damaged on the way")
        return data

    def _check(self, path: str, code: int, data: Any) -> Any:
        if code == 404:
            raise NotSupported(f"{path} isn't available over the USB console")
        if code >= 400 and isinstance(data, dict) and "error" in data:
            raise TransportError(str(data["error"]))
        return data

    def ping(self, timeout: float = 1.5) -> dict:
        code, data = self.command("PING", timeout)
        data = data if isinstance(data, dict) else {}
        self.has_log_data = bool(data.get("logdata"))  # firmware 1.7.2+: GET /api/log and LOGDATA over USB
        return data

    @property
    def supports_log_data(self) -> bool:
        return self.has_log_data

    def get_log_data(self, start: int, max_count: int) -> bytes:
        if not self.has_log_data:
            raise NotSupported("the recording can't be copied over this gauge's USB console (firmware before 1.7.2)")
        return self.get_bytes(f"LOGDATA {int(start)} {int(max_count)}", timeout=max(self.timeout, 5.0))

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
