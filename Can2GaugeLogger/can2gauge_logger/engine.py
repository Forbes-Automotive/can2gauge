"""The logging engine: finds a gauge, starts a session on it and writes it to disk. Runs in its own thread and knows
nothing about the window: it reports through a listener, listener(kind, payload), from its own thread.

Two ways to log:

  gauge  The gauge's own data logger records (exact timing, 1-50 samples a second, up to 16 values) and the engine
         copies the recording across as it grows (GET /api/log/data, or LOGDATA over USB on firmware 1.7.2+). The
         gauge keeps recording through a dropout; on reconnect the engine copies what it missed, as far back as the
         gauge's memory holds.

  live   The engine asks for the gauge's live values (GET /api/status) at the rate picked and stamps them with the PC's
         clock. Works over the USB console too. Timing is as good as the round trip (a few ms over USB).

Events (kind, payload):
  state     {"state": idle|searching|connected|logging|reconnecting, "text"}
  gauge     {"version", "uptime", "via", "address"} or {} when disconnected
  message   {"text", "level": info|warn|error}
  session   {"path", "channels": [Channel], "mode"}  a new file was started
  samples   {"times": [s], "values": [[...] per channel]}
  progress  {"rows", "duration", "lost", "rate", "gaugeMemory", "paused"}
  live      {"values": {key: (value, name, unit)}}  the gauge's live values while connected (about once a second)
  ended     {"path", "rows"}  the file was closed
  catalogue {"signals": [{"key", "name", "unit", ...}]}  answer to request_catalogue()
"""

from __future__ import annotations

import math
import os
import queue
import threading
import time
from dataclasses import dataclass, field, replace

from . import discovery, winwifi
from .csvlog import CsvLogWriter, make_file_name
from .protocol import LOG_CHANNELS, Channel, LogStatus, parse_piece, to_float
from .transport import GaugeRefused, NotSupported, Transport, TransportError

PIECE_MAX_SAMPLES = 5000     # samples asked for per /api/log/data request (the gauge sends at most 64 KB)
PIECES_PER_TICK = 12         # most requests in one catch-up round
GAUGE_TICK_S = 0.5           # how often the gauge's recording is checked while logging
STATUS_TICK_S = 1.0          # how often the live values are asked for while connected but not logging
SEARCH_PAUSE_S = 2.0         # between searches
LIVE_CHANNELS_MAX = 32


def default_output_dir() -> str:
    home = os.path.expanduser("~")
    documents = os.path.join(home, "Documents")
    return os.path.join(documents if os.path.isdir(documents) else home, "Can2Gauge Logs")


@dataclass
class EngineConfig:
    connection: str = "auto"                # auto | wifi | serial
    hosts: list[str] = field(default_factory=lambda: list(discovery.DEFAULT_HOSTS))
    serial_port: str = "auto"               # "auto" = any ESP32-S3 USB serial port, else e.g. "COM5"
    join_wifi: bool = False                 # Windows: join a can2gauge-XXXX network when no gauge answers
    wifi_ssid: str = ""                     # "" = the first can2gauge-XXXX seen
    wifi_password: str = ""
    restart_usb_if_silent: bool = False     # restart a gauge on USB whose console isn't running (see discovery)
    mode: str = "auto"                      # auto (gauge over WiFi, live over USB) | gauge | live
    channels: list[str] | None = None       # signal keys; None = the gauge's own Log tab settings
    rate_hz: int = 10
    output_dir: str = field(default_factory=default_output_dir)
    start_on_connect: bool = True           # begin a session as soon as a gauge is found
    keep_searching: bool = True             # search again after losing the gauge (and carry on the same file)
    stop_gauge_on_stop: bool = True         # Stop also stops the gauge's own recorder
    restart_if_running: bool = False        # the gauge is already recording: True = start a new recording,
                                            # False = copy the one it has (from its oldest sample)


class Engine:
    def __init__(self, listener=None):
        self.listener = listener or (lambda kind, payload: None)
        self.config = EngineConfig()
        self.state = "idle"
        self.transport: Transport | None = None
        self.gauge: discovery.GaugeInfo | None = None
        self.want_logging = False
        self.mode = ""                      # the mode of the session now ("gauge" / "live")
        self.writer: CsvLogWriter | None = None
        self.identity: tuple[int, int] | None = None   # the gauge recording being copied
        self.next_sample = 0
        self.lost = 0
        self.live_keys: list[str] = []
        self.live_t0 = 0.0
        self.live_next_due = 0.0
        self.live_buffer: tuple[list, list] | None = None
        self.live_last_emit = 0.0
        self.live_count = 0
        self.live_first_time: float | None = None
        self.last_status_poll = 0.0
        self.last_tick = 0.0
        self.restarted_ports: set[str] = set()
        self.wifi_tried_at = 0.0
        self._commands: queue.Queue = queue.Queue()
        self._thread: threading.Thread | None = None
        self._stopping = False

    # ----- called from any thread -----
    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="can2gauge-engine", daemon=True)
            self._thread.start()

    def connect(self, config: EngineConfig) -> None:
        self._commands.put(("connect", replace(config)))

    def disconnect(self) -> None:
        self._commands.put(("disconnect", None))

    def start_logging(self, config: EngineConfig | None = None) -> None:
        self._commands.put(("start", replace(config) if config else None))

    def stop_logging(self) -> None:
        self._commands.put(("stop", None))

    def request_catalogue(self) -> None:
        """Asks for the gauge's list of every value it knows (answered with a "catalogue" event)."""
        self._commands.put(("catalogue", None))

    def restart_usb(self, port: str) -> None:
        self._commands.put(("restart_usb", port))

    def shutdown(self, timeout: float = 10.0) -> None:
        self._commands.put(("shutdown", None))
        if self._thread is not None:
            self._thread.join(timeout)

    # ----- the engine's thread -----
    def _emit(self, kind: str, **payload) -> None:
        try:
            self.listener(kind, payload)
        except Exception:
            pass

    def _say(self, text: str, level: str = "info") -> None:
        self._emit("message", text=text, level=level)

    def _set_state(self, state: str, text: str = "") -> None:
        self.state = state
        self._emit("state", state=state, text=text)

    def _run(self) -> None:
        while not self._stopping:
            try:
                self._step()
            except TransportError as error:
                self._lost_gauge(str(error))
            except Exception as error:  # never let the thread die: say what happened and carry on
                self._say(f"Unexpected error: {error!r}", "error")
                self._wait(1.0)
        self._close_session(stop_gauge=False)
        self._drop_transport()

    def _wait(self, seconds: float) -> None:
        """Waits, running any commands that come in meanwhile."""
        deadline = time.monotonic() + seconds
        while not self._stopping:
            remaining = deadline - time.monotonic()
            try:
                command, argument = self._commands.get(timeout=max(0.0, remaining)) if remaining > 0 else \
                    self._commands.get_nowait()
            except queue.Empty:
                return
            self._command(command, argument)
            if self.state in ("idle",) and command in ("disconnect",):
                return

    def _command(self, command: str, argument) -> None:
        if command == "shutdown":
            if self.writer is not None:
                self._stop_session()
            self._stopping = True
        elif command == "connect":
            self.config = argument
            self.restarted_ports.clear()
            self.wifi_tried_at = 0.0
            self.want_logging = self.config.start_on_connect
            if self.transport is None:
                self._set_state("searching", "Looking for a gauge...")
            elif self.want_logging and self.writer is None:
                self._begin_session()
        elif command == "disconnect":
            if self.writer is not None:
                self._stop_session()
            self.want_logging = False
            self._drop_transport()
            self._set_state("idle", "Not connected")
        elif command == "start":
            if argument is not None:
                self.config = argument
            self.want_logging = True
            if self.transport is None:
                if self.state == "idle":
                    self._set_state("searching", "Looking for a gauge...")
            elif self.writer is None:
                self._begin_session()
        elif command == "stop":
            self.want_logging = False
            if self.writer is not None:
                self._stop_session()
        elif command == "restart_usb":
            self._restart_usb(argument)
        elif command == "catalogue":
            if self.transport is None:
                self._say("Connect to a gauge first to list its values", "warn")
                return
            try:
                catalogue = self.transport.get_json("/api/signals", timeout=8.0)
            except TransportError as error:
                self._say(f"Couldn't get the gauge's value list: {error}", "warn")
                return
            signals = [s for s in (catalogue.get("signals", []) if isinstance(catalogue, dict) else [])
                       if isinstance(s, dict) and s.get("key") not in (None, "none")]
            self._emit("catalogue", signals=signals)

    def _step(self) -> None:
        self._wait(0)
        if self._stopping:
            return
        if self.state in ("searching", "reconnecting"):
            if not self._search():
                self._wait(SEARCH_PAUSE_S)
            return
        if self.transport is None:
            self._wait(0.25)
            return
        if self.writer is not None:
            if self.mode == "gauge":
                self._gauge_tick()
                self._wait(GAUGE_TICK_S)
            else:
                self._live_tick()
            return
        if self.want_logging:
            self._begin_session()
            return
        now = time.monotonic()
        if now - self.last_status_poll >= STATUS_TICK_S:
            self.last_status_poll = now
            self._emit_live(self.transport.get_json("/api/status"))
        self._wait(0.2)

    # ----- finding the gauge -----
    def _search(self) -> bool:
        config = self.config
        found = None
        if config.connection in ("auto", "wifi"):
            for host in config.hosts:
                if not host.strip():
                    continue
                found = discovery.probe_http(host.strip())
                if found:
                    break
                self._wait(0)
                if self._stopping or self.state == "idle":
                    return False
            if not found and config.join_wifi and winwifi.is_supported() and \
                    time.monotonic() - self.wifi_tried_at > 20.0:
                self.wifi_tried_at = time.monotonic()
                found = self._join_gauge_wifi()
        if not found and config.connection in ("auto", "serial"):
            found = self._search_serial()
        if not found:
            return False
        self.transport, self.gauge = found
        self._emit("gauge", version=self.gauge.version, uptime=self.gauge.uptime_s, via=self.gauge.via,
                   address=self.gauge.address)
        how = "WiFi" if self.gauge.via == "wifi" else \
            ("USB, recorder copy" if self.transport.supports_log_data else "USB, live values only")
        self._say(f"Found can2gauge {self.gauge.version} on {self.gauge.address} ({how}), up {self.gauge.uptime_s} s")
        self._set_state("connected", f"Connected to {self.gauge.address}")
        if self.writer is not None or self.want_logging:
            self._begin_session()
        return True

    def _join_gauge_wifi(self):
        winwifi.request_scan()
        self._wait(3.0)
        networks = winwifi.visible_gauges()
        if self.config.wifi_ssid:
            networks = [n for n in networks if n == self.config.wifi_ssid]
        if not networks:
            return None
        ssid = networks[0]
        self._say(f"Joining the gauge's WiFi {ssid}...")
        if not winwifi.connect(ssid, self.config.wifi_password):
            self._say(f"Windows didn't join {ssid} (wrong password, or the gauge's WiFi is asleep)", "warn")
            return None
        for _ in range(10):  # the address takes a moment to come
            for host in ("192.168.1.1",) + tuple(self.config.hosts):
                found = discovery.probe_http(host)
                if found:
                    return found
            self._wait(1.0)
        return None

    def _search_serial(self):
        port = self.config.serial_port
        if port and port != "auto":
            candidates = [discovery.SerialCandidate(port, port, True)]
        else:
            candidates = [c for c in discovery.serial_candidates() if c.is_espressif]
        for candidate in candidates:
            found = discovery.probe_serial(candidate.device)
            if found:
                return found
            if self.config.restart_usb_if_silent and candidate.device not in self.restarted_ports:
                self.restarted_ports.add(candidate.device)
                self._restart_usb(candidate.device)
                return None
            self._say(f"{candidate.device}: no answer from a gauge console (a gauge has one only if the PC was "
                      f"plugged in when it started - try Restart Gauge over USB)", "warn")
        return None

    def _restart_usb(self, port: str) -> None:
        if self.transport is not None and getattr(self.transport, "port_name", None) == port:
            self._drop_transport()
        self._say(f"Restarting the gauge on {port} so its USB console starts...")
        try:
            discovery.restart_over_usb(port)
        except Exception as error:
            self._say(f"Couldn't restart over {port}: {error}", "error")
            return
        self._wait(6.0)  # the chip restarts and the port comes back
        if self.state == "idle":
            self._set_state("searching", "Looking for a gauge...")

    def _drop_transport(self) -> None:
        if self.transport is not None:
            self.transport.close()
        self.transport = None
        if self.gauge is not None:
            self.gauge = None
            self._emit("gauge")

    def _lost_gauge(self, reason: str) -> None:
        self._drop_transport()
        if self.config.keep_searching and (self.state != "idle"):
            self._say(f"Lost the gauge ({reason}) - looking for it again", "warn")
            self._set_state("reconnecting", "Lost the gauge - reconnecting...")
            if self.writer is not None and self.mode == "live":
                self._live_flush(force=True)
        else:
            self._say(f"Lost the gauge ({reason})", "error")
            self._close_session(stop_gauge=False)
            self._set_state("idle", "Not connected")
        self._wait(1.0)

    # ----- sessions -----
    def _pick_mode(self) -> str:
        assert self.transport is not None
        mode = self.config.mode
        if mode == "auto":
            return "gauge" if self.transport.supports_log_data else "live"
        if mode == "gauge" and not self.transport.supports_log_data:
            self._say("This gauge's firmware can't copy its recording over USB (1.7.2 can) - logging live values instead",
                      "warn")
            return "live"
        return mode

    def _begin_session(self) -> None:
        mode = self._pick_mode()
        if self.writer is not None and self.mode == mode:
            if mode == "live":
                self._set_state("logging", "Logging (live values) - reconnected")
                return
            status = LogStatus.from_json(self.transport.get_json("/api/log"))
            if status.identity == self.identity:
                self._say("Reconnected to the same recording - copying what was missed")
                self._set_state("logging", "Logging (gauge recorder)")
                return
            self._say("The gauge has a different recording now (it restarted?) - starting a new file", "warn")
            self._close_session(stop_gauge=False)
        elif self.writer is not None:
            self._close_session(stop_gauge=False)
        try:
            if mode == "gauge":
                self._begin_gauge_session()
            else:
                self._begin_live_session()
        except GaugeRefused as error:
            self.want_logging = False
            self._say(f"The gauge didn't start recording: {error}", "error")
            self._set_state("connected", "Connected - not logging")
        except NotSupported as error:
            if mode == "gauge":
                self._say(f"{error} - logging live values instead", "warn")
                self._begin_live_session()
            else:
                raise

    def _session_meta(self, mode: str) -> dict:
        return {"app": "Can2GaugeLogger", "mode": mode,
                "gauge": {"version": self.gauge.version if self.gauge else "", "via": self.gauge.via if self.gauge else "",
                          "address": self.gauge.address if self.gauge else ""}}

    def _configure_gauge_logger(self) -> None:
        """Writes the channels / rate picked in the app into the gauge's Log tab settings (as the web UI does)."""
        config = self.config
        settings = self.transport.get_json("/api/settings")
        log = dict(settings.get("log", {}) if isinstance(settings, dict) else {})
        signals = list(log.get("signals", []) or [])
        manual = int(log.get("manualChannels", 0) or 0)
        if config.channels:
            signals = list(config.channels[:LOG_CHANNELS])
            manual = 1
        signals = (signals + ["none"] * LOG_CHANNELS)[:LOG_CHANNELS]
        new_log = {"signals": signals, "rateHz": int(config.rate_hz), "autoStart": int(log.get("autoStart", 0) or 0),
                   "manualChannels": manual}
        if new_log != {k: log.get(k) for k in new_log}:
            answer = self.transport.post_json("/api/settings", {"log": new_log})
            if isinstance(answer, dict) and answer.get("error"):
                raise GaugeRefused(f"the gauge refused the logger settings: {answer['error']}")

    def _begin_gauge_session(self) -> None:
        status = LogStatus.from_json(self.transport.get_json("/api/log"))
        if status.running and status.channels and not self.config.restart_if_running:
            self._say(f"The gauge is already recording ({len(status.channels)} values at {status.rate_hz}/s) - "
                      f"copying its recording from the start")
        else:
            self._configure_gauge_logger()
            answer = self.transport.action("logStart")
            status = LogStatus.from_json(self.transport.get_json("/api/log"))
            if not status.running:
                reason = status.error or answer.get("status") or "it didn't start"
                self.want_logging = False
                self._say(f"The gauge didn't start recording: {reason}", "error")
                self._set_state("connected", "Connected - not logging")
                return
            self._say(f"Gauge recording started: {len(status.channels)} values at {status.rate_hz}/s")
        self.mode = "gauge"
        self.identity = status.identity
        self.next_sample = status.oldest
        self.lost = 0
        meta = self._session_meta("gauge")
        meta.update({"rateHz": status.rate_hz, "gaugeSession": status.session})
        self._open_writer(status.channels, meta)
        self._set_state("logging", "Logging (gauge recorder)")
        self._gauge_tick()

    def _open_writer(self, channels: list[Channel], meta: dict) -> None:
        path = make_file_name(self.config.output_dir)
        self.writer = CsvLogWriter(path, channels, meta)
        self._emit("session", path=path, channels=list(channels), mode=self.mode)
        self._say(f"Writing {path}")

    def _gauge_tick(self) -> None:
        status = LogStatus.from_json(self.transport.get_json("/api/log"))
        if status.identity != self.identity:
            self._close_session(stop_gauge=False)
            if status.running and status.channels:
                self._say("A new recording was started on the gauge (phone or screen) - following it in a new file")
                self._begin_session()
            else:
                self._say("The recording was stopped or cleared on the gauge", "warn")
                self.want_logging = False
                self._set_state("connected", "Connected - not logging")
            return
        caught_up = self._copy_new(status)
        writer = self.writer
        if writer is None:
            return
        self._emit("progress", rows=writer.rows, duration=writer.last_time or 0.0, lost=self.lost,
                   rate=status.rate_hz, gaugeMemory=(min(status.total, status.capacity) / status.capacity
                                                     if status.capacity else 0.0), paused=status.paused)
        if caught_up and not status.running:
            self._say("The gauge stopped recording - file closed")
            self.want_logging = False
            self._close_session(stop_gauge=False)
            self._set_state("connected", "Connected - not logging")

    def _copy_new(self, status: LogStatus) -> bool:
        """Copies samples the gauge has and the file doesn't. True once caught up."""
        for _ in range(PIECES_PER_TICK):
            if self.next_sample < status.oldest:
                self._note_lost(status.oldest - self.next_sample)
                self.next_sample = status.oldest
            if self.next_sample >= status.total:
                return True
            piece = parse_piece(self.transport.get_log_data(self.next_sample, PIECE_MAX_SAMPLES), status.start_ms)
            if piece is None or piece.session != status.session or piece.count == 0:
                return True  # a new recording meanwhile, or nothing yet: the next tick sorts it out
            if piece.first < self.next_sample:
                return True  # a piece already written (can't happen with one reader, but never write it twice)
            if piece.first > self.next_sample:
                self._note_lost(piece.first - self.next_sample)
            self.writer.write(piece.times_s, piece.values)
            self._emit("samples", times=piece.times_s, values=piece.values)
            self.next_sample = piece.first + piece.count
            self._wait(0)
            if self.writer is None:  # stopped meanwhile
                return True
        return False

    def _note_lost(self, count: int) -> None:
        self.lost += count
        self._say(f"{count} samples were written over on the gauge before they could be copied "
                  f"(its memory went round while the PC was away)", "warn")
        if self.writer is not None:
            self.writer.note("lostSamples", self.lost)

    def _begin_live_session(self) -> None:
        status = self.transport.get_json("/api/status")
        signals = status.get("signals", {}) if isinstance(status, dict) else {}
        keys = list(self.config.channels or [])
        if not keys:
            try:  # the gauge's own logger channels (WiFi only, or newer firmware)
                keys = [c.key for c in LogStatus.from_json(self.transport.get_json("/api/log")).channels]
            except NotSupported:
                keys = []
        if not keys:
            try:
                settings = self.transport.get_json("/api/settings")
                log = settings.get("log", {}) if isinstance(settings, dict) else {}
                if int(log.get("manualChannels", 0) or 0):
                    keys = [k for k in log.get("signals", []) if k and k != "none"]
            except NotSupported:
                keys = []
        if not keys:
            keys = list(signals.keys())[:LIVE_CHANNELS_MAX]
            self._say(f"No channels picked: logging every value the gauge has now ({len(keys)})")
        names = {}
        missing = [k for k in keys if k not in signals]
        if missing:
            try:
                catalogue = self.transport.get_json("/api/signals")
                names = {s["key"]: s for s in catalogue.get("signals", [])}
            except TransportError:
                names = {}
        channels = []
        for key in keys:
            info = signals.get(key) or {}
            fallback = names.get(key, {})
            channels.append(Channel(key, str(info.get("n") or fallback.get("name") or key),
                                    str(info.get("u") or fallback.get("unit") or "")))
        if not channels:
            self.want_logging = False
            self._say("The gauge has no values to log yet", "error")
            self._set_state("connected", "Connected - not logging")
            return
        self.mode = "live"
        self.live_keys = keys
        self.live_t0 = time.monotonic()
        self.live_next_due = self.live_t0
        self.live_buffer = ([], [[] for _ in keys])
        self.live_last_emit = self.live_t0
        self.live_count = 0
        self.live_first_time = None
        self.lost = 0
        meta = self._session_meta("live")
        meta["rateHz"] = self.config.rate_hz
        self._open_writer(channels, meta)
        self._say(f"Logging {len(channels)} live values at up to {self.config.rate_hz}/s")
        self._set_state("logging", "Logging (live values)")

    def _live_tick(self) -> None:
        period = 1.0 / max(1, self.config.rate_hz)
        now = time.monotonic()
        if now < self.live_next_due:
            self._wait(self.live_next_due - now)
            if self.writer is None or self.transport is None:
                return
        asked = time.monotonic()
        status = self.transport.get_json("/api/status")
        answered = time.monotonic()
        self.live_next_due = max(self.live_next_due + period, answered)  # can't keep up: as fast as it answers
        signals = status.get("signals", {}) if isinstance(status, dict) else {}
        stamp = (asked + answered) / 2 - self.live_t0
        times, values = self.live_buffer
        times.append(stamp)
        for index, key in enumerate(self.live_keys):
            entry = signals.get(key)
            values[index].append(to_float(entry.get("v")) if isinstance(entry, dict) else math.nan)
        self.live_count += 1
        self._live_flush()
        if answered - self.last_status_poll >= STATUS_TICK_S:
            self.last_status_poll = answered
            self._emit_live(status)

    def _live_flush(self, force: bool = False) -> None:
        if self.live_buffer is None or self.writer is None:
            return
        now = time.monotonic()
        times, values = self.live_buffer
        if not times or (not force and now - self.live_last_emit < 0.2):
            return
        self.writer.write(times, values)
        self._emit("samples", times=list(times), values=[list(v) for v in values])
        if self.live_first_time is None:
            self.live_first_time = times[0]
        elapsed = max(1e-6, times[-1] - self.live_first_time)
        self.live_buffer = ([], [[] for _ in self.live_keys])
        self.live_last_emit = now
        self._emit("progress", rows=self.writer.rows, duration=self.writer.last_time or 0.0, lost=0,
                   rate=round(self.writer.rows / elapsed, 1) if self.writer.rows > 1 else 0.0, gaugeMemory=None,
                   paused=False)

    def _emit_live(self, status) -> None:
        if not isinstance(status, dict):
            return
        values = {}
        for key, entry in (status.get("signals") or {}).items():
            if isinstance(entry, dict):
                values[key] = (to_float(entry.get("v")), str(entry.get("n", key)), str(entry.get("u", "")))
        if self.gauge is not None and "uptime" in status:
            self.gauge.uptime_s = int(status.get("uptime") or 0)
        self._emit("live", values=values)

    def _stop_session(self) -> None:
        self._close_session(stop_gauge=self.config.stop_gauge_on_stop)
        if self.transport is not None:
            self._set_state("connected", "Connected - not logging")
        elif self.state == "reconnecting":
            self._set_state("idle", "Not connected")

    def _close_session(self, stop_gauge: bool) -> None:
        writer = self.writer
        if writer is None:
            return
        try:
            if self.mode == "gauge" and self.transport is not None:
                if stop_gauge:
                    try:
                        self.transport.action("logStop")
                        self._say("Gauge recording stopped")
                    except (TransportError, GaugeRefused) as error:
                        self._say(f"Couldn't stop the gauge's recorder: {error}", "warn")
                try:  # what came in since the last tick
                    status = LogStatus.from_json(self.transport.get_json("/api/log"))
                    if status.identity == self.identity:
                        self._copy_new(status)
                except TransportError:
                    pass
            elif self.mode == "live":
                self._live_flush(force=True)
        finally:
            writer.close()
            self.writer = None
            self.identity = None
            self._emit("ended", path=writer.path, rows=writer.rows)
            self._say(f"Saved {writer.rows} samples to {writer.path}")
