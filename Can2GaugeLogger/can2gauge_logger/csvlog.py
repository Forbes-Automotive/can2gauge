"""Log files on the PC. The CSV is the same as the web UI's Log tab "Download CSV" (logview.js), so it opens in Excel,
MegaLogViewer and Datazap the same way: "Time (s)", then one "Name (unit)" column per value; an empty cell is a value
that had gone stale. A small .json beside it holds what the CSV can't (gauge version, the PC clock at the start ...).

Rows are written as they arrive and flushed every second, so a crash or a pulled power cable loses at most a moment.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import time
from dataclasses import dataclass, field
from datetime import datetime

from .protocol import Channel


def _cell(value: float) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    rounded = round(float(value), 4)
    text = repr(rounded)
    if text.endswith(".0"):
        text = text[:-2]
    if text == "-0":
        text = "0"
    return text


def make_file_name(folder: str, when: datetime | None = None, suffix: str = "") -> str:
    when = when or datetime.now()
    base = "can2gauge_" + when.strftime("%Y-%m-%d_%H%M%S") + (("_" + suffix) if suffix else "")
    path = os.path.join(folder, base + ".csv")
    number = 2
    while os.path.exists(path):
        path = os.path.join(folder, f"{base}_{number}.csv")
        number += 1
    return path


class CsvLogWriter:
    def __init__(self, path: str, channels: list[Channel], meta: dict | None = None):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.path = path
        self.channels = channels
        self.meta = dict(meta or {})
        self.meta.setdefault("started", datetime.now().isoformat(timespec="milliseconds"))
        self.meta["channels"] = [{"key": c.key, "name": c.name, "unit": c.unit} for c in channels]
        self.rows = 0
        self.last_time = None
        self._file = open(path, "w", newline="", encoding="utf-8")
        header = ["Time (s)"] + ['"' + c.label.replace('"', "'") + '"' for c in channels]
        self._file.write(",".join(header) + "\r\n")
        self._last_flush = time.monotonic()
        self._last_sync = time.monotonic()
        self._write_meta()

    @property
    def meta_path(self) -> str:
        return os.path.splitext(self.path)[0] + ".json"

    def _write_meta(self) -> None:
        self.meta["rows"] = self.rows
        self.meta["lastTime"] = self.last_time
        with open(self.meta_path, "w", encoding="utf-8") as handle:
            json.dump(self.meta, handle, indent=2)

    def write(self, times: list[float], values: list[list[float]]) -> None:
        """values[channel][sample], as protocol.Piece holds them."""
        lines = []
        for index, time_s in enumerate(times):
            cells = [f"{time_s:.3f}"]
            for channel in range(len(self.channels)):
                column = values[channel] if channel < len(values) else []
                cells.append(_cell(column[index]) if index < len(column) else "")
            lines.append(",".join(cells))
        if lines:
            self._file.write("\r\n".join(lines) + "\r\n")
            self.rows += len(lines)
            self.last_time = times[-1]
        self.flush()

    def note(self, key: str, value) -> None:
        self.meta[key] = value

    def flush(self, force: bool = False) -> None:
        now = time.monotonic()
        if force or now - self._last_flush >= 1.0:
            self._file.flush()
            self._last_flush = now
        if force or now - self._last_sync >= 5.0:
            try:
                os.fsync(self._file.fileno())
            except OSError:
                pass
            self._last_sync = now
            self._write_meta()

    def close(self) -> None:
        if self._file.closed:
            return
        self.meta["ended"] = datetime.now().isoformat(timespec="milliseconds")
        self.flush(force=True)
        self._file.close()
        self._write_meta()


@dataclass
class LoadedLog:
    path: str
    channels: list[Channel]
    times: list[float] = field(default_factory=list)
    values: list[list[float]] = field(default_factory=list)


_UNIT_RE = re.compile(r"^(.*?)\s*\(([^()]*)\)\s*$")


def read_csv(path: str) -> LoadedLog:
    """A can2gauge CSV (from this app or the web UI's Log tab). The first column is the time in seconds."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if not header:
            raise ValueError("the file is empty")
        channels = []
        for column in header[1:]:
            match = _UNIT_RE.match(column)
            if match:
                channels.append(Channel(match.group(1), match.group(1), match.group(2)))
            else:
                channels.append(Channel(column, column, ""))
        log = LoadedLog(path, channels, [], [[] for _ in channels])
        for row in reader:
            if not row or not row[0].strip():
                continue
            try:
                log.times.append(float(row[0]))
            except ValueError:
                continue
            for index in range(len(channels)):
                cell = row[index + 1].strip() if index + 1 < len(row) else ""
                try:
                    log.values[index].append(float(cell) if cell else math.nan)
                except ValueError:
                    log.values[index].append(math.nan)
    return log
