"""The gauge's data-logger formats, as the firmware's web UI uses them (logtab.js, can2gauge_Logger.h).

GET /api/log answers JSON:
    {"running", "paused", "session", "rateHz", "recordBytes", "capacity", "total", "oldest",
     "startMs", "nowMs", "bufferKb", "memoryKb", "error", "channels": [{"key", "name", "unit"}, ...]}

GET /api/log/data?from=<n>&max=<m> answers binary, little-endian:
    header (16 bytes): session u32, first sample number u32, sample count u32, bytes per sample u16, channels u16
    then per sample:   time in ms (gauge millis()) u32, then one float32 per channel (NaN = the value was stale)
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field

LOG_RATES = [1, 2, 5, 10, 20, 50]  # samples a second the gauge's logger offers
LOG_CHANNELS = 16                  # most channels the gauge's logger records
PIECE_HEADER = struct.Struct("<IIIHH")


@dataclass
class Channel:
    key: str
    name: str
    unit: str = ""

    @property
    def label(self) -> str:
        return f"{self.name} ({self.unit})" if self.unit else self.name


@dataclass
class LogStatus:
    running: bool = False
    paused: bool = False
    session: int = 0
    rate_hz: int = 0
    record_bytes: int = 0
    capacity: int = 0
    total: int = 0
    oldest: int = 0
    start_ms: int = 0
    now_ms: int = 0
    memory_kb: int = 0
    error: str = ""
    channels: list[Channel] = field(default_factory=list)

    @classmethod
    def from_json(cls, data: dict) -> "LogStatus":
        channels = [Channel(str(c.get("key", "")), str(c.get("name", "")), str(c.get("unit", "")))
                    for c in data.get("channels", []) or []]
        total = int(data.get("total", 0) or 0)
        capacity = int(data.get("capacity", 0) or 0)
        oldest = data.get("oldest")
        if oldest is None:  # older firmware: work it out
            oldest = total - capacity if total > capacity else 0
        memory = data.get("memoryKb", data.get("bufferKb", 0))
        return cls(
            running=bool(data.get("running", False)),
            paused=bool(data.get("paused", False)),
            session=int(data.get("session", 0) or 0),
            rate_hz=int(data.get("rateHz", 0) or 0),
            record_bytes=int(data.get("recordBytes", 0) or 0),
            capacity=capacity,
            total=total,
            oldest=int(oldest),
            start_ms=int(data.get("startMs", 0) or 0),
            now_ms=int(data.get("nowMs", 0) or 0),
            memory_kb=int(memory or 0),
            error=str(data.get("error", "") or ""),
            channels=channels,
        )

    @property
    def identity(self) -> tuple[int, int]:
        """What tells one recording apart from another, also across a gauge restart (session numbers start again)."""
        return (self.session, self.start_ms)


@dataclass
class Piece:
    session: int
    first: int
    times_s: list[float]           # seconds from the recording's start
    values: list[list[float]]      # values[channel][sample]; NaN = no value

    @property
    def count(self) -> int:
        return len(self.times_s)


def parse_piece(buffer: bytes, start_ms: int) -> Piece | None:
    """One /api/log/data answer. None if it is too short to hold the header. A piece cut short keeps whole samples."""
    if len(buffer) < PIECE_HEADER.size:
        return None
    session, first, count, record_bytes, channels = PIECE_HEADER.unpack_from(buffer, 0)
    if record_bytes != 4 + 4 * channels:
        return None
    available = (len(buffer) - PIECE_HEADER.size) // record_bytes if record_bytes else 0
    count = min(count, available)
    times: list[float] = []
    values: list[list[float]] = [[] for _ in range(channels)]
    sample = struct.Struct("<I" + "f" * channels)
    offset = PIECE_HEADER.size
    for _ in range(count):
        row = sample.unpack_from(buffer, offset)
        offset += record_bytes
        # millis() wraps after ~49 days: keep the difference in 32 bits
        times.append(((row[0] - start_ms) & 0xFFFFFFFF) / 1000.0)
        for channel in range(channels):
            values[channel].append(row[1 + channel])
    return Piece(session=session, first=first, times_s=times, values=values)


def build_piece(session: int, first: int, samples: list[tuple[int, list[float]]], channels: int) -> bytes:
    """The gauge's side of parse_piece (used by the simulator and the tests)."""
    record_bytes = 4 + 4 * channels
    out = bytearray(PIECE_HEADER.pack(session, first, len(samples), record_bytes, channels))
    sample = struct.Struct("<I" + "f" * channels)
    for time_ms, row in samples:
        out += sample.pack(time_ms & 0xFFFFFFFF, *row)
    return bytes(out)


def to_float(value) -> float:
    """A value from /api/status ("12.345", 12.3, None) as a float; NaN if it isn't a number."""
    try:
        result = float(value)
    except (TypeError, ValueError):
        return math.nan
    return result
