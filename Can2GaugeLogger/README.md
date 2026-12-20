# Can2GaugeLogger

A Windows app that logs a **can2gauge** straight to a laptop over **WiFi** or **USB**, with live graphs that overlay
any of the values. It finds the gauge and starts the session itself, so nothing needs pressing in the gauge's web UI
or on the phone.

![Live session: values on the left with their readings at the cursor, the graph scaled to fit](docs/live.png)

## What It Does

- **Finds the gauge.** It tries the gauge's own WiFi (`192.168.1.1`, `c2g.local`, or any address you enter), then any
  can2gauge on a USB port. On Windows it can also **join the `can2gauge-XXXX` network by itself**.
- **Starts the session.** With *Start logging as soon as a gauge is found* ticked, the gauge's recorder starts the moment
  the gauge answers, using the channels and rate set in the app (or the gauge's own Log tab settings).
- **Saves to the laptop as it goes.** One CSV per session, flushed every second, in `Documents\Can2Gauge Logs`. It's the
  same format as the web UI's *Download CSV*, so it opens in Excel, MegaLogViewer and Datazap the same way. A `.json`
  beside each CSV holds the gauge version, the start time and any samples lost.
- **Rides out dropouts.** If the WiFi drops, the gauge keeps recording into its memory. When the laptop reconnects, the
  app copies what it missed into the **same file**. Nothing is lost unless the gauge's memory went all the way round
  (about 1 h 40 min for 16 values at 10/s), and the app counts any samples that were.
- **Graphs.** One plot with every value *scaled to fit*, one plot in *real units*, or *stacked* (one plot per value). A
  crosshair reads every value at one moment. **File > Open Log** opens any saved CSV for review, including ones from
  the phone.

## Two Ways to Record

| | Gauge recorder (WiFi, or USB on firmware 1.7.2+) | Live values (WiFi or USB) |
|---|---|---|
| Who keeps time | The gauge (its own logger: `/api/log`, or `LOGDATA` over USB) | The laptop asks for `/api/status` at the rate picked |
| Rate | 1, 2, 5, 10, 20 or 50 a second, exact | Up to what the link answers (USB: tens a second) |
| Values | Up to 16 | Any number |
| A dropout | Copied afterwards from the gauge's memory | A gap in the file |

**Record with: Auto** uses the gauge recorder whenever the connection can copy it: always on WiFi, and over USB on
firmware 1.7.2 or later. Older firmware over USB gets live values (the event log says which it found).

## Waking the Gauge

The app can't power a gauge up. What it can do:

- **WiFi.** The gauge's WiFi stays on for 5 minutes after power-up and then sleeps a minute after the last device
  leaves. Once the app is connected the WiFi stays awake for as long as the app stays on it. If it has gone to sleep,
  open the menu on the gauge's screen (or switch the ignition off and on), and the app picks it up on its next search
  (every 2 seconds). To keep it from sleeping at all, set **Settings > WiFi > WiFi stays on: Always** in the web UI.
- **USB.** On firmware 1.7.2 and later the USB console is always on: plug the laptop in whenever you like. Older
  firmware starts it **only if a PC is on the USB port when the gauge powers up**. If the laptop was plugged in later,
  press **Restart Gauge over USB Now**, or tick *Restart a gauge whose USB console is off*. Either one restarts the
  ESP32-S3 through its USB reset line (the way esptool does, not into the bootloader), and it comes back with the
  console on. The screen goes off for a few seconds.
- **Recording keeps the WiFi up.** On firmware 1.7.2 and later the WiFi doesn't sleep while the gauge's recorder is
  running (ignition on), and a recording started from the screen or by *Auto Start* wakes it.

## Using It

1. **Connect by**: *Auto*, *WiFi* or *USB serial*. For WiFi, join the gauge's network (or tick *Join the gauge's WiFi by
   itself* and fill in its password, if it has one). For USB, plug it in and press ↻.
2. **Values**: *The gauge's own Log tab channels*, or *Picked here* > **Choose...** (it lists every value the gauge
   knows; the ones with a reading now come first). **Rate** and **Save to** as you like.
3. Press **Find Gauge**. With *Start logging as soon as a gauge is found* ticked, the session starts by itself;
   otherwise press **Start Logging**. **Stop Logging** closes the file (and, if ticked, stops the gauge's recorder too).

If the gauge is **already recording** (started on the phone, or by its *Auto Start* setting), the app copies that
recording from its start instead of starting a new one. Tick *Gauge already recording: start a new recording* to start
fresh instead. If the phone or the screen starts a new recording mid-session, the app follows it into a new file.

### Without the Window

For a laptop left in the car:

```
Can2GaugeLogger.exe --headless --channels rpm,boost,coolant --rate 20 --out D:\logs
```

It searches until it finds the gauge, logs, reconnects after dropouts, and stops on Ctrl+C (or after `--duration`
seconds). `--help` lists the rest (`--connection`, `--host`, `--serial COM5`, `--mode live`, `--join-wifi`,
`--restart-usb`).

## Install

**Download** the build from GitHub: *Actions* > *Can2GaugeLogger* > the latest run > *Artifacts* >
`Can2GaugeLogger-windows`. Unzip it anywhere and run `Can2GaugeLogger.exe`. No installer and no admin rights are needed.

**Build it yourself** on Windows with Python 3.11+: run `packaging\build_windows.bat`. It makes a virtual environment,
runs the tests and leaves the app in `dist\Can2GaugeLogger\`.

**From source** (any OS): `pip install -r requirements.txt`, then `python run.py`. Joining the gauge's WiFi by itself is
Windows-only; everything else works on Linux and macOS too.

## Development

```
pip install -r requirements-dev.txt
python -m pytest -q tests                      # engine, formats and the window, against a pretend gauge
python dev/fake_gauge.py --http 8080 --serial  # a pretend gauge: web API on :8080, USB console on a pty
python run.py                                  # then set the address to 127.0.0.1:8080
```

`dev/fake_gauge.py` answers like firmware 1.7: the logger routes and its binary pieces, status, settings, signals and
actions, and the USB console with its debug lines in between and no `/api/log` routes.

| File | What's in it |
|---|---|
| `can2gauge_logger/protocol.py` | `/api/log` status and the `/api/log/data` binary format |
| `can2gauge_logger/transport.py` | HTTP, and the USB console (`@@C2G <code> <json>` lines) |
| `can2gauge_logger/discovery.py` | Probing addresses and serial ports, the USB restart |
| `can2gauge_logger/winwifi.py` | Joining `can2gauge-XXXX` on Windows (WLAN API scan, netsh) |
| `can2gauge_logger/engine.py` | The logging engine (its own thread): search, sessions, catch-up, reconnects |
| `can2gauge_logger/csvlog.py` | The CSV writer and reader |
| `can2gauge_logger/ui/` | The window, the graph, the channel picker |

## Firmware 1.7.2

The USB side needs three firmware changes, made in the firmware source as 1.7.2 (kept with the firmware, not in this
repository):

1. **The USB console is always on**, not only when a PC was on the USB port at power-up.
2. **The recorder over USB**: `GET /api/log`, and `LOGDATA <from> <max>`, which sends the same bytes as
   `/api/log/data` the way FILEGET sends a file (`@@B64` lines, then the size and a CRC32), at most 16 KB a piece.
   `PING` says `"logdata":1` on a gauge that has it.
3. **Recording keeps the WiFi awake** (and wakes it), so a laptop that drops off finds the gauge again.

The app works with older firmware too: over USB it logs live values there and offers the USB restart.
