import math
import os
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dev"))

from can2gauge_logger.csvlog import CsvLogWriter, read_csv  # noqa: E402
from can2gauge_logger.engine import Engine, EngineConfig  # noqa: E402
from can2gauge_logger.protocol import Channel, LogStatus, build_piece, parse_piece  # noqa: E402
from can2gauge_logger.transport import NotSupported, SerialTransport  # noqa: E402
from fake_gauge import FakeGauge  # noqa: E402


# ----- formats -----
def test_piece_round_trip_and_cut_short():
    samples = [(1000 + i * 100, [float(i), math.nan, -1.5]) for i in range(5)]
    data = build_piece(7, 42, samples, 3)
    piece = parse_piece(data, 1000)
    assert piece.session == 7 and piece.first == 42 and piece.count == 5
    assert piece.times_s == [0.0, 0.1, 0.2, 0.3, 0.4]
    assert piece.values[0] == [0.0, 1.0, 2.0, 3.0, 4.0]
    assert all(math.isnan(v) for v in piece.values[1])
    # a piece cut off mid-sample keeps only the whole samples
    assert parse_piece(data[:-5], 1000).count == 4
    assert parse_piece(b"\x00" * 8, 0) is None


def test_piece_time_survives_millis_wrap():
    piece = parse_piece(build_piece(1, 0, [(5, [1.0])], 1), 0xFFFFFFFF - 994)
    assert piece.times_s == [1.0]


def test_log_status_older_firmware_without_oldest():
    status = LogStatus.from_json({"total": 150, "capacity": 100, "bufferKb": 64, "channels": [{"key": "rpm",
                                                                                              "name": "RPM"}]})
    assert status.oldest == 50 and status.memory_kb == 64 and status.channels[0].label == "RPM"


def test_csv_matches_web_ui_and_reads_back(tmp_path):
    path = str(tmp_path / "a.csv")
    writer = CsvLogWriter(path, [Channel("boost", "Boost", "bar"), Channel("lambda", "Lambda", "")])
    writer.write([0.0, 0.1], [[1.23456, math.nan], [1.0, 0.98]])
    writer.close()
    text = open(path, encoding="utf-8", newline="").read()
    assert text == 'Time (s),"Boost (bar)","Lambda"\r\n0.000,1.2346,1\r\n0.100,,0.98\r\n'
    log = read_csv(path)
    assert [c.label for c in log.channels] == ["Boost (bar)", "Lambda"]
    assert log.times == [0.0, 0.1] and math.isnan(log.values[0][1])
    assert os.path.exists(str(tmp_path / "a.json"))


# ----- the engine against the pretend gauge -----
class Recorder:
    def __init__(self):
        self.events = []
        self.lock = threading.Lock()

    def __call__(self, kind, payload):
        with self.lock:
            self.events.append((kind, payload))

    def of(self, kind):
        with self.lock:
            return [p for k, p in self.events if k == kind]

    def wait_for(self, test, timeout=15.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if test():
                return True
            time.sleep(0.05)
        raise AssertionError("timed out; messages: " + "\n".join(m["text"] for m in self.of("message")))

    def rows(self):
        progress = self.of("progress")
        return progress[-1]["rows"] if progress else 0


@pytest.fixture
def gauge():
    fake = FakeGauge(capacity=100000)
    server = fake.serve_http(0)
    fake.host = f"127.0.0.1:{server.server_address[1]}"
    yield fake
    server.shutdown()
    fake.stop()


def run_engine(config):
    recorder = Recorder()
    engine = Engine(recorder)
    engine.start()
    engine.connect(config)
    return engine, recorder


def test_wifi_starts_gauge_recorder_and_copies_it(gauge, tmp_path):
    config = EngineConfig(connection="wifi", hosts=[gauge.host], channels=["rpm", "boost", "speed"], rate_hz=50,
                          output_dir=str(tmp_path))
    engine, rec = run_engine(config)
    try:
        rec.wait_for(lambda: rec.rows() >= 100)
        assert gauge.running and gauge.channels == ["rpm", "boost", "speed"] and gauge.rate == 50
        assert gauge.settings["log"]["manualChannels"] == 1
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
    finally:
        engine.shutdown()
    assert not gauge.running  # Stop stopped the gauge's recorder too
    ended = rec.of("ended")[-1]
    log = read_csv(ended["path"])
    assert [c.label for c in log.channels] == ["RPM (rpm)", "Boost (bar)", "Speed (km/h)"]
    assert len(log.times) == ended["rows"] == gauge.total  # every sample the gauge took, none twice
    steps = [b - a for a, b in zip(log.times, log.times[1:])]
    assert all(0.0 <= s < 0.2 for s in steps)  # in order, no gaps


def test_wifi_dropout_catches_up_without_gaps(gauge, tmp_path):
    config = EngineConfig(connection="wifi", hosts=[gauge.host], rate_hz=20, output_dir=str(tmp_path))
    engine, rec = run_engine(config)
    try:
        rec.wait_for(lambda: rec.rows() >= 20)
        gauge.offline = True
        rec.wait_for(lambda: any(s["state"] == "reconnecting" for s in rec.of("state")))
        time.sleep(2.0)
        gauge.offline = False
        rec.wait_for(lambda: rec.of("state")[-1]["state"] == "logging", timeout=20)
        taken = gauge.total
        rec.wait_for(lambda: rec.rows() >= taken)
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
    finally:
        engine.shutdown()
    assert len(rec.of("session")) == 1  # one file all the way through
    log = read_csv(rec.of("ended")[-1]["path"])
    assert len(log.times) == gauge.total
    assert max(b - a for a, b in zip(log.times, log.times[1:])) < 0.2


def test_wrapped_memory_is_reported_as_lost(tmp_path):
    fake = FakeGauge(capacity=10)
    server = fake.serve_http(0)
    host = f"127.0.0.1:{server.server_address[1]}"
    try:
        engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[host], rate_hz=50, output_dir=str(tmp_path)))
        rec.wait_for(lambda: rec.rows() >= 5)
        fake.offline = True
        time.sleep(3.0)
        fake.offline = False
        rec.wait_for(lambda: rec.of("progress")[-1]["lost"] > 0, timeout=20)
        engine.shutdown()
    finally:
        server.shutdown()
        fake.stop()


def test_attaches_to_a_recording_already_running(gauge, tmp_path):
    gauge.action({"action": "logStart"})
    time.sleep(0.5)
    session = gauge.session
    engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[gauge.host], output_dir=str(tmp_path),
                                          stop_gauge_on_stop=False))
    try:
        rec.wait_for(lambda: rec.rows() >= 8)
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
    finally:
        engine.shutdown()
    assert gauge.session == session and gauge.running  # not restarted, and left running
    log = read_csv(rec.of("ended")[-1]["path"])
    assert log.times[0] < 0.2  # copied from the recording's start, before the PC connected


def test_new_recording_on_the_gauge_starts_a_new_file(gauge, tmp_path):
    engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[gauge.host], output_dir=str(tmp_path)))
    try:
        rec.wait_for(lambda: rec.rows() >= 5)
        gauge.action({"action": "logStart"})  # the phone pressed Start
        rec.wait_for(lambda: len(rec.of("session")) == 2)
    finally:
        engine.shutdown()
    paths = [s["path"] for s in rec.of("session")]
    assert paths[0] != paths[1] and all(os.path.exists(p) for p in paths)


def test_gauge_refusing_to_start_is_reported(gauge, tmp_path):
    engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[gauge.host], channels=["none"],
                                          output_dir=str(tmp_path)))
    gauge.settings["log"]["signals"] = ["none"] * 16
    try:
        rec.wait_for(lambda: any("didn't start" in m["text"] or "refused" in m["text"] for m in rec.of("message")))
    finally:
        engine.shutdown()
    assert not rec.of("session")


def test_live_mode_over_wifi(gauge, tmp_path):
    engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[gauge.host], mode="live",
                                          channels=["rpm", "battery", "lambda"], rate_hz=20, output_dir=str(tmp_path)))
    try:
        rec.wait_for(lambda: rec.rows() >= 20)
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
    finally:
        engine.shutdown()
    log = read_csv(rec.of("ended")[-1]["path"])
    assert log.values[1][0] == pytest.approx(13.9)
    assert not gauge.running  # live mode leaves the gauge's recorder alone


@pytest.mark.skipif(sys.platform == "win32", reason="needs a pty")
def test_serial_console_falls_back_to_live_values(tmp_path):
    fake = FakeGauge()
    port = fake.serve_console()
    try:
        transport = SerialTransport(port)
        assert transport.ping()["version"] == "1.7.0"
        with pytest.raises(NotSupported):
            transport.get_json("/api/log")
        assert "LOGGER" in transport.debug_lines[-1]  # debug output is skipped, not taken for an answer
        transport.close()
        engine, rec = run_engine(EngineConfig(connection="serial", serial_port=port, channels=["rpm", "speed"],
                                              rate_hz=10, output_dir=str(tmp_path)))
        rec.wait_for(lambda: rec.rows() >= 10)
        assert rec.of("session")[0]["mode"] == "live"
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
        engine.shutdown()
        log = read_csv(rec.of("ended")[-1]["path"])
        assert [c.name for c in log.channels] == ["RPM", "Speed"] and len(log.times) >= 10
    finally:
        fake.stop()


def test_searches_until_the_gauge_appears(tmp_path):
    import socket

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    engine, rec = run_engine(EngineConfig(connection="wifi", hosts=[f"127.0.0.1:{port}"], output_dir=str(tmp_path)))
    try:
        time.sleep(1.0)
        assert rec.of("state")[-1]["state"] == "searching"
        fake = FakeGauge()
        server = fake.serve_http(port)  # the gauge powers up
        rec.wait_for(lambda: rec.rows() >= 5, timeout=20)  # found, and the session started by itself
        server.shutdown()
        fake.stop()
    finally:
        engine.shutdown()


@pytest.mark.skipif(sys.platform == "win32", reason="needs a pty")
def test_serial_with_firmware_1_7_2_copies_the_gauge_recorder(tmp_path):
    fake = FakeGauge()
    port = fake.serve_console(logdata=True)
    try:
        transport = SerialTransport(port)
        assert transport.ping()["logdata"] == 1 and transport.supports_log_data
        transport.close()
        engine, rec = run_engine(EngineConfig(connection="serial", serial_port=port, channels=["rpm", "boost"],
                                              rate_hz=50, output_dir=str(tmp_path)))
        rec.wait_for(lambda: rec.rows() >= 100)
        assert rec.of("session")[0]["mode"] == "gauge" and fake.running and fake.rate == 50
        engine.stop_logging()
        rec.wait_for(lambda: rec.of("ended"))
        engine.shutdown()
        log = read_csv(rec.of("ended")[-1]["path"])
        assert len(log.times) == fake.total  # every sample the gauge took, over USB, none twice
        assert all(0.0 <= b - a < 0.2 for a, b in zip(log.times, log.times[1:]))
        assert not fake.running
    finally:
        fake.stop()


@pytest.mark.skipif(sys.platform == "win32", reason="needs a pty")
def test_older_console_says_logdata_is_not_there():
    fake = FakeGauge()
    port = fake.serve_console(logdata=False)
    try:
        transport = SerialTransport(port)
        transport.ping()
        assert not transport.supports_log_data
        with pytest.raises(NotSupported):
            transport.get_bytes("LOGDATA 0 10")  # the old console answers 400 unknown command
        transport.close()
    finally:
        fake.stop()
