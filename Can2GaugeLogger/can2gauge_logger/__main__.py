"""Can2GaugeLogger: the window, or --headless to log from the command line (e.g. a laptop left in the car)."""

from __future__ import annotations

import argparse
import os
import signal
import sys
import time


def headless(args) -> int:
    from .engine import Engine, EngineConfig

    config = EngineConfig()
    if args.host:
        config.hosts = [h.strip() for h in args.host.split(",") if h.strip()]
    if args.serial:
        config.serial_port = args.serial
    config.connection = args.connection
    config.mode = args.mode
    config.rate_hz = args.rate
    config.channels = [c.strip() for c in args.channels.split(",") if c.strip()] or None if args.channels else None
    if args.out:
        config.output_dir = args.out
    config.join_wifi = args.join_wifi
    config.restart_usb_if_silent = args.restart_usb
    config.start_on_connect = True
    config.keep_searching = True

    def show(kind, payload):
        if kind == "message":
            print(time.strftime("%H:%M:%S"), payload["text"], flush=True)
        elif kind == "progress" and args.verbose:
            print(f"  {payload['rows']} samples, {payload['duration']:.1f} s", flush=True)

    engine = Engine(show)
    engine.start()
    engine.connect(config)
    stop = []
    signal.signal(signal.SIGINT, lambda *_: stop.append(1))
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *_: stop.append(1))
    deadline = time.monotonic() + args.duration if args.duration else None
    while not stop and (deadline is None or time.monotonic() < deadline):
        time.sleep(0.2)
    engine.shutdown()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="Can2GaugeLogger", description=__doc__)
    parser.add_argument("--headless", action="store_true", help="no window: find the gauge, log, Ctrl+C to stop")
    parser.add_argument("--connection", choices=["auto", "wifi", "serial"], default="auto")
    parser.add_argument("--host", help="gauge address(es), comma separated (default 192.168.1.1, c2g.local)")
    parser.add_argument("--serial", help="serial port, e.g. COM5 (default: any gauge on USB)")
    parser.add_argument("--mode", choices=["auto", "gauge", "live"], default="auto")
    parser.add_argument("--rate", type=int, default=10, help="samples a second (1, 2, 5, 10, 20, 50)")
    parser.add_argument("--channels", help="signal keys, comma separated (default: the gauge's Log tab channels)")
    parser.add_argument("--out", help="folder for the logs")
    parser.add_argument("--join-wifi", action="store_true", help="join a can2gauge-XXXX network (Windows)")
    parser.add_argument("--restart-usb", action="store_true", help="restart a gauge on USB whose console is off")
    parser.add_argument("--duration", type=float, help="stop after this many seconds")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--config", help="settings file (default: %%APPDATA%%\\Can2GaugeLogger\\config.json)")
    parser.add_argument("--search", action="store_true", help="window: look for the gauge straight away")
    parser.add_argument("logs", nargs="*", help="CSV logs to open")
    args = parser.parse_args()
    if args.headless:
        return headless(args)

    from PySide6.QtWidgets import QApplication

    from . import APP_NAME
    from .ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    window = MainWindow(args.config, autostart=args.search)
    for path in args.logs:
        if os.path.exists(path):
            window.open_log_file(path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
