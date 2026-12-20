"""The main window: connection and logging settings on the left, the live graph, opened logs and the event log on
the right. All the work happens in the engine's thread; this window only sends it commands and shows its events."""

from __future__ import annotations

import os
from datetime import datetime

from PySide6.QtCore import QObject, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QCloseEvent, QDesktopServices, QFont, QKeySequence
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout, QFrame, QGroupBox, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QRadioButton,
                               QScrollArea, QSplitter, QTabWidget, QVBoxLayout, QWidget)

from .. import APP_NAME, __version__, appconfig, discovery, winwifi
from ..csvlog import read_csv
from ..engine import Engine, EngineConfig
from ..protocol import LOG_RATES
from .channels import GAUGE_LIMIT, ChannelDialog
from .graph import SURFACE, TEXT, TEXT_SECONDARY, GraphView

STATE_COLOURS = {"idle": "#9c9c9c", "searching": "#fbb315", "reconnecting": "#f18a59", "connected": "#338ced",
                 "logging": "#0aac23"}
STATE_WORDS = {"idle": "Not connected", "searching": "Searching", "reconnecting": "Reconnecting",
               "connected": "Connected", "logging": "Logging"}

STYLE = f"""
QWidget {{ background: #202020; color: {TEXT}; font-size: 10pt; }}
QGroupBox {{ border: 1px solid #383838; border-radius: 6px; margin-top: 14px; padding: 8px 6px 6px 6px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 8px; padding: 0 4px; color: {TEXT_SECONDARY}; }}
QLineEdit, QComboBox, QDoubleSpinBox, QPlainTextEdit, QTableWidget, QListWidget {{
    background: {SURFACE}; border: 1px solid #383838; border-radius: 4px; padding: 3px; }}
QPushButton {{ background: #2d2d2d; border: 1px solid #444; border-radius: 4px; padding: 5px 10px; }}
QPushButton:hover {{ background: #383838; }}
QPushButton:disabled {{ color: #666; }}
QPushButton#primary {{ background: #1b64be; border-color: #338ced; font-weight: bold; }}
QPushButton#primary:hover {{ background: #2370cd; }}
QPushButton#danger {{ background: #6b1f1f; border-color: #dc3c3d; font-weight: bold; }}
QTabWidget::pane {{ border: 1px solid #383838; }}
QTabBar::tab {{ background: #2a2a2a; padding: 6px 14px; border: 1px solid #383838; border-bottom: none; }}
QTabBar::tab:selected {{ background: {SURFACE}; }}
QHeaderView::section {{ background: #2a2a2a; border: none; padding: 4px; color: {TEXT_SECONDARY}; }}
QScrollArea {{ border: none; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 14px; height: 14px; border: 1px solid #777;
    background: {SURFACE}; }}
QCheckBox::indicator {{ border-radius: 3px; }}
QRadioButton::indicator {{ border-radius: 7px; }}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{ background: #338ced; border-color: #84b9f3; }}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{ border-color: #444; }}
"""


class EngineBridge(QObject):
    """Moves the engine's events (from its thread) onto the window's thread."""

    event = Signal(str, object)

    def __call__(self, kind: str, payload: dict) -> None:
        self.event.emit(kind, payload)


def _duration(seconds: float) -> str:
    seconds = int(seconds or 0)
    if seconds >= 3600:
        return f"{seconds // 3600} h {seconds % 3600 // 60:02d} min"
    if seconds >= 60:
        return f"{seconds // 60} min {seconds % 60:02d} s"
    return f"{seconds} s"


class MainWindow(QMainWindow):
    def __init__(self, config_file: str | None = None, autostart: bool = False):
        super().__init__()
        self.config_file = config_file
        self.config, self.window_settings = appconfig.load(config_file)
        self.catalogue: list[dict] = []
        self.live_values: dict = {}
        self.session_path = ""
        self.state = "idle"

        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.setStyleSheet(STYLE)
        self.bridge = EngineBridge()
        self.bridge.event.connect(self._engine_event)
        self.engine = Engine(self.bridge)
        self.engine.start()

        self._build()
        self._load_into_form()
        self._refresh_ports()
        geometry = self.window_settings.get("size")
        self.resize(QSize(*geometry) if geometry else QSize(1400, 860))
        self._set_state("idle", "Not connected")
        if autostart or self.window_settings.get("searchAtStartup"):
            QTimer.singleShot(300, self._find)

    # ----- layout -----
    def _build(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        open_action = QAction("&Open Log...", self, shortcut=QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_log)
        file_menu.addAction(open_action)
        folder_action = QAction("Open Logs &Folder", self)
        folder_action.triggered.connect(self._open_folder)
        file_menu.addAction(folder_action)
        file_menu.addSeparator()
        quit_action = QAction("E&xit", self, shortcut=QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)
        help_menu = self.menuBar().addMenu("&Help")
        about = QAction("&About", self)
        about.triggered.connect(self._about)
        help_menu.addAction(about)

        # --- the state strip across the top
        self.state_dot = QLabel("\u25cf")
        self.state_dot.setFont(QFont(self.font().family(), 16))
        self.state_label = QLabel()
        self.state_label.setFont(QFont(self.font().family(), 13, QFont.Weight.Bold))
        self.gauge_label = QLabel("")
        self.gauge_label.setStyleSheet(f"color: {TEXT_SECONDARY}")
        self.find_button = QPushButton("Find Gauge")
        self.find_button.setObjectName("primary")
        self.find_button.clicked.connect(self._find)
        self.disconnect_button = QPushButton("Disconnect")
        self.disconnect_button.clicked.connect(self.engine.disconnect)
        self.start_button = QPushButton("\u25cf  Start Logging")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self._start)
        self.stop_button = QPushButton("\u25a0  Stop Logging")
        self.stop_button.setObjectName("danger")
        self.stop_button.clicked.connect(self.engine.stop_logging)
        strip = QHBoxLayout()
        strip.addWidget(self.state_dot)
        strip.addWidget(self.state_label)
        strip.addSpacing(10)
        strip.addWidget(self.gauge_label, 1)
        for button in (self.find_button, self.disconnect_button, self.start_button, self.stop_button):
            button.setMinimumHeight(34)
            strip.addWidget(button)

        self.session_label = QLabel("No session")
        self.session_label.setStyleSheet(f"color: {TEXT_SECONDARY}")
        self.session_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        # --- the settings column
        settings = QWidget()
        column = QVBoxLayout(settings)
        column.addWidget(self._connection_box())
        column.addWidget(self._logging_box())
        column.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidget(settings)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setMinimumWidth(390)
        scroll.setMaximumWidth(460)

        # --- graphs and the event log
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        self.live_graph = GraphView(live=True)
        mode = self.window_settings.get("graphMode")
        if isinstance(mode, int):
            self.live_graph.mode_box.setCurrentIndex(mode)
        self.tabs.addTab(self.live_graph, "Live Session")
        self.events = QPlainTextEdit()
        self.events.setReadOnly(True)
        self.events.setMaximumBlockCount(5000)
        self.tabs.addTab(self.events, "Event Log")
        for index in (0, 1):
            self.tabs.tabBar().setTabButton(index, self.tabs.tabBar().ButtonPosition.RightSide, None)

        splitter = QSplitter()
        splitter.addWidget(scroll)
        splitter.addWidget(self.tabs)
        splitter.setStretchFactor(1, 1)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addLayout(strip)
        layout.addWidget(self.session_label)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #383838")
        layout.addWidget(line)
        layout.addWidget(splitter, 1)
        self.setCentralWidget(central)

    def _connection_box(self) -> QGroupBox:
        box = QGroupBox("Connection")
        form = QFormLayout(box)
        self.connection_box = QComboBox()
        self.connection_box.addItem("Auto (WiFi, then USB)", "auto")
        self.connection_box.addItem("WiFi", "wifi")
        self.connection_box.addItem("USB serial", "serial")
        form.addRow("Connect by", self.connection_box)

        self.hosts_edit = QLineEdit()
        self.hosts_edit.setToolTip("Addresses tried in order, comma separated. The gauge's own WiFi answers at "
                                   "192.168.1.1 and c2g.local")
        form.addRow("Gauge address", self.hosts_edit)

        ports = QHBoxLayout()
        self.port_box = QComboBox()
        self.port_box.setMinimumWidth(150)
        refresh = QPushButton("\u21bb")
        refresh.setToolTip("List the serial ports again")
        refresh.setMaximumWidth(36)
        refresh.clicked.connect(self._refresh_ports)
        ports.addWidget(self.port_box, 1)
        ports.addWidget(refresh)
        form.addRow("USB port", ports)

        self.join_wifi_box = QCheckBox("Join the gauge's WiFi by itself")
        self.join_wifi_box.setToolTip("When no gauge answers, look for a can2gauge-XXXX network and join it "
                                      "(Windows only). The PC loses its internet while joined.")
        self.ssid_edit = QLineEdit()
        self.ssid_edit.setPlaceholderText("any can2gauge-XXXX")
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("none (open)")
        form.addRow(self.join_wifi_box)
        form.addRow("Gauge WiFi", self.ssid_edit)
        form.addRow("WiFi password", self.password_edit)
        if not winwifi.is_supported():
            for widget in (self.join_wifi_box, self.ssid_edit, self.password_edit):
                widget.setEnabled(False)
            self.join_wifi_box.setText("Join the gauge's WiFi by itself (Windows)")

        self.restart_usb_box = QCheckBox("Restart a gauge whose USB console is off")
        self.restart_usb_box.setToolTip("The gauge's USB console only starts when the PC is plugged in at power-up. "
                                        "With this ticked, a gauge found on USB without one is restarted once.")
        form.addRow(self.restart_usb_box)
        restart = QPushButton("Restart Gauge over USB Now")
        restart.clicked.connect(self._restart_usb)
        form.addRow(restart)
        help_label = QLabel("The gauge's WiFi sleeps a minute after the last device leaves. While this app is "
                            "connected it stays awake. If it is asleep, open the menu on the gauge's screen or "
                            "switch the ignition off and on.")
        help_label.setWordWrap(True)
        help_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt")
        form.addRow(help_label)
        return box

    def _logging_box(self) -> QGroupBox:
        box = QGroupBox("Logging")
        form = QFormLayout(box)
        self.mode_box = QComboBox()
        self.mode_box.addItem("Auto (gauge recorder on WiFi)", "auto")
        self.mode_box.addItem("Gauge recorder (exact timing)", "gauge")
        self.mode_box.addItem("Live values (PC timing)", "live")
        self.mode_box.setToolTip("Gauge recorder: the gauge records and the PC copies it, so a WiFi dropout loses "
                                 "nothing. Live values: the PC asks for the values itself (works over USB).")
        form.addRow("Record with", self.mode_box)

        self.channels_gauge = QRadioButton("The gauge's own Log tab channels")
        self.channels_pick = QRadioButton("Picked here")
        pick_row = QHBoxLayout()
        pick_row.addWidget(self.channels_pick)
        self.choose_button = QPushButton("Choose...")
        self.choose_button.clicked.connect(self._choose_channels)
        pick_row.addWidget(self.choose_button)
        pick_row.addStretch(1)
        self.channels_summary = QLabel()
        self.channels_summary.setWordWrap(True)
        self.channels_summary.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt")
        form.addRow("Values", self.channels_gauge)
        form.addRow("", pick_row)
        form.addRow("", self.channels_summary)
        self.channels_gauge.toggled.connect(self._show_channels)

        self.rate_box = QComboBox()
        for rate in LOG_RATES:
            self.rate_box.addItem(f"{rate} a second", rate)
        form.addRow("Rate", self.rate_box)

        folder = QHBoxLayout()
        self.folder_edit = QLineEdit()
        browse = QPushButton("...")
        browse.setMaximumWidth(36)
        browse.clicked.connect(self._browse_folder)
        folder.addWidget(self.folder_edit, 1)
        folder.addWidget(browse)
        form.addRow("Save to", folder)

        self.start_on_connect_box = QCheckBox("Start logging as soon as a gauge is found")
        self.keep_searching_box = QCheckBox("Keep looking after losing the gauge (same file)")
        self.stop_gauge_box = QCheckBox("Stop also stops the gauge's recorder")
        self.restart_running_box = QCheckBox("Gauge already recording: start a new recording")
        self.restart_running_box.setToolTip("Unticked, the app copies the recording the gauge already has, from its "
                                            "start")
        self.search_startup_box = QCheckBox("Look for the gauge when the app opens")
        for widget in (self.start_on_connect_box, self.keep_searching_box, self.stop_gauge_box,
                       self.restart_running_box, self.search_startup_box):
            form.addRow(widget)
        return box

    # ----- the form and the engine's settings -----
    def _load_into_form(self) -> None:
        config = self.config
        self.connection_box.setCurrentIndex(max(0, self.connection_box.findData(config.connection)))
        self.hosts_edit.setText(", ".join(config.hosts))
        self.join_wifi_box.setChecked(config.join_wifi)
        self.ssid_edit.setText(config.wifi_ssid)
        self.restart_usb_box.setChecked(config.restart_usb_if_silent)
        self.mode_box.setCurrentIndex(max(0, self.mode_box.findData(config.mode)))
        self.picked = list(config.channels or self.window_settings.get("picked") or [])
        (self.channels_pick if config.channels else self.channels_gauge).setChecked(True)
        self.rate_box.setCurrentIndex(max(0, self.rate_box.findData(config.rate_hz)))
        self.folder_edit.setText(config.output_dir)
        self.start_on_connect_box.setChecked(config.start_on_connect)
        self.keep_searching_box.setChecked(config.keep_searching)
        self.stop_gauge_box.setChecked(config.stop_gauge_on_stop)
        self.restart_running_box.setChecked(config.restart_if_running)
        self.search_startup_box.setChecked(bool(self.window_settings.get("searchAtStartup")))
        self._show_channels()

    def _form_config(self) -> EngineConfig:
        hosts = [h.strip() for h in self.hosts_edit.text().split(",") if h.strip()] or list(discovery.DEFAULT_HOSTS)
        return EngineConfig(
            connection=self.connection_box.currentData(),
            hosts=hosts,
            serial_port=self.port_box.currentData() or "auto",
            join_wifi=self.join_wifi_box.isChecked(),
            wifi_ssid=self.ssid_edit.text().strip(),
            wifi_password=self.password_edit.text(),
            restart_usb_if_silent=self.restart_usb_box.isChecked(),
            mode=self.mode_box.currentData(),
            channels=list(self.picked) if self.channels_pick.isChecked() and self.picked else None,
            rate_hz=int(self.rate_box.currentData()),
            output_dir=self.folder_edit.text().strip() or EngineConfig().output_dir,
            start_on_connect=self.start_on_connect_box.isChecked(),
            keep_searching=self.keep_searching_box.isChecked(),
            stop_gauge_on_stop=self.stop_gauge_box.isChecked(),
            restart_if_running=self.restart_running_box.isChecked(),
        )

    def _save_settings(self) -> None:
        self.config = self._form_config()
        self.window_settings.update({"size": [self.width(), self.height()], "picked": self.picked,
                                     "graphMode": self.live_graph.mode_box.currentIndex(),
                                     "searchAtStartup": self.search_startup_box.isChecked()})
        try:
            appconfig.save(self.config, self.window_settings, self.config_file)
        except OSError as error:
            self._log(f"Couldn't save the settings: {error}", "warn")

    def _refresh_ports(self) -> None:
        current = self.port_box.currentData() or self.config.serial_port
        self.port_box.clear()
        self.port_box.addItem("Auto (any gauge on USB)", "auto")
        for candidate in discovery.serial_candidates():
            label = candidate.device + ("  - can2gauge / ESP32-S3" if candidate.is_espressif else
                                        f"  - {candidate.description}")
            self.port_box.addItem(label, candidate.device)
        if current and current != "auto" and self.port_box.findData(current) < 0:
            self.port_box.addItem(current, current)
        self.port_box.setCurrentIndex(max(0, self.port_box.findData(current)))

    def _show_channels(self) -> None:
        picking = self.channels_pick.isChecked()
        self.choose_button.setEnabled(picking)
        if not picking:
            self.channels_summary.setText("Whatever the gauge's Log tab is set to: its gauge pages' values, or the "
                                          "ones picked there.")
        elif not self.picked:
            self.channels_summary.setText("None picked yet - press Choose (connect first to list the gauge's values).")
        else:
            names = {s["key"]: s.get("name", s["key"]) for s in self.catalogue}
            names.update({k: v[1] for k, v in self.live_values.items()})
            self.channels_summary.setText(f"{len(self.picked)}: " + ", ".join(names.get(k, k) for k in self.picked))

    def _choose_channels(self) -> None:
        if not self.catalogue and self.engine.transport is not None:
            self._wanting_picker = True
            self.engine.request_catalogue()
            self._log("Asking the gauge for its value list...")
            return
        catalogue = self.catalogue or [{"key": k, "name": v[1], "unit": v[2]} for k, v in self.live_values.items()]
        if not catalogue and not self.picked:
            QMessageBox.information(self, "Values to Log", "Connect to a gauge first, so its values can be listed.")
            return
        limit = None if self.mode_box.currentData() == "live" else GAUGE_LIMIT
        dialog = ChannelDialog(catalogue, set(self.live_values), self.picked, limit, self)
        if dialog.exec():
            self.picked = dialog.chosen()
            self._show_channels()
            self._save_settings()

    # ----- actions -----
    def _find(self) -> None:
        self._save_settings()
        self.engine.connect(self.config)

    def _start(self) -> None:
        self._save_settings()
        if self.channels_pick.isChecked() and not self.picked:
            QMessageBox.information(self, "Values to Log", "Pick the values to log first (Choose...), or use the "
                                                           "gauge's own Log tab channels.")
            return
        self.engine.start_logging(self.config)

    def _restart_usb(self) -> None:
        port = self.port_box.currentData()
        if not port or port == "auto":
            espressif = [c.device for c in discovery.serial_candidates() if c.is_espressif]
            if not espressif:
                QMessageBox.information(self, "Restart over USB", "No gauge is on a USB port. Plug it in and press "
                                                                  "\u21bb.")
                return
            port = espressif[0]
        answer = QMessageBox.question(self, "Restart Gauge over USB",
                                      f"Restart the gauge on {port}? Its screen goes off for a few seconds, and it "
                                      "starts again with its USB console on.")
        if answer == QMessageBox.StandardButton.Yes:
            self.engine.restart_usb(port)

    def _browse_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Save Logs To", self.folder_edit.text())
        if folder:
            self.folder_edit.setText(folder)
            self._save_settings()

    def _open_folder(self) -> None:
        folder = self.folder_edit.text().strip() or EngineConfig().output_dir
        os.makedirs(folder, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    def _open_log(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open Log", self.folder_edit.text(), "CSV logs (*.csv)")
        if path:
            self.open_log_file(path)

    def open_log_file(self, path: str) -> None:
        try:
            log = read_csv(path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Open Log", f"Couldn't read {path}:\n{error}")
            return
        graph = GraphView(live=False)
        graph.set_channels(log.channels)
        graph.set_data(log.times, log.values)
        index = self.tabs.insertTab(self.tabs.count() - 1, graph, os.path.basename(path))
        self.tabs.setTabToolTip(index, path)
        self.tabs.setCurrentIndex(index)
        self._log(f"Opened {path}: {len(log.times)} samples, {len(log.channels)} values")

    def _close_tab(self, index: int) -> None:
        widget = self.tabs.widget(index)
        if widget not in (self.live_graph, self.events):
            self.tabs.removeTab(index)
            widget.deleteLater()

    def _about(self) -> None:
        QMessageBox.about(self, APP_NAME,
                          f"<b>{APP_NAME} {__version__}</b><p>Logs a can2gauge to this PC over WiFi or USB, and "
                          "graphs the session live.</p><p>Forbes Automotive</p>")

    # ----- engine events -----
    def _engine_event(self, kind: str, payload: dict) -> None:
        if kind == "state":
            self._set_state(payload["state"], payload.get("text", ""))
        elif kind == "message":
            self._log(payload["text"], payload.get("level", "info"))
        elif kind == "gauge":
            if payload:
                via = "WiFi" if payload["via"] == "wifi" else "USB"
                self.gauge_label.setText(f"can2gauge {payload['version']}  \u2022  {via} {payload['address']}")
            else:
                self.gauge_label.setText("")
                self.catalogue = []
        elif kind == "session":
            self.session_path = payload["path"]
            self.live_graph.set_channels(payload["channels"])
            mode = "gauge recorder" if payload["mode"] == "gauge" else "live values"
            self.session_label.setText(f"Recording to {payload['path']}  ({mode})")
            self.tabs.setCurrentWidget(self.live_graph)
        elif kind == "samples":
            self.live_graph.append(payload["times"], payload["values"])
        elif kind == "progress":
            parts = [f"{payload['rows']:,} samples", _duration(payload["duration"])]
            if payload.get("rate"):
                parts.append(f"{payload['rate']}/s")
            if payload.get("lost"):
                parts.append(f"{payload['lost']} lost while away")
            if payload.get("gaugeMemory") is not None:
                parts.append(f"gauge memory {payload['gaugeMemory'] * 100:.0f}% full")
            if payload.get("paused"):
                parts.append("PAUSED (ignition off)")
            self.session_label.setText(f"Recording to {self.session_path}  \u2022  " + "  \u2022  ".join(parts))
        elif kind == "ended":
            self.session_label.setText(f"Saved {payload['rows']:,} samples to {payload['path']}")
        elif kind == "live":
            self.live_values = payload["values"]
        elif kind == "catalogue":
            self.catalogue = payload["signals"]
            if getattr(self, "_wanting_picker", False):
                self._wanting_picker = False
                self._choose_channels()

    def _set_state(self, state: str, text: str) -> None:
        self.state = state
        self.state_dot.setStyleSheet(f"color: {STATE_COLOURS.get(state, TEXT)}")
        self.state_label.setText(STATE_WORDS.get(state, state))
        self.state_label.setToolTip(text)
        connected = state in ("connected", "logging")
        self.find_button.setVisible(state == "idle")
        self.disconnect_button.setVisible(state != "idle")
        self.disconnect_button.setText("Cancel" if state in ("searching", "reconnecting") and state != "logging"
                                       else "Disconnect")
        self.start_button.setEnabled(state != "logging")
        self.start_button.setVisible(state != "logging")
        self.stop_button.setVisible(state == "logging" or (state == "reconnecting" and bool(self.session_path)))
        self.start_button.setToolTip("" if connected else "Looks for the gauge, then starts logging")

    def _log(self, text: str, level: str = "info") -> None:
        prefix = {"warn": "!", "error": "\u2716"}.get(level, " ")
        self.events.appendPlainText(f"{datetime.now():%H:%M:%S} {prefix} {text}")
        if level != "info":
            self.statusBar().showMessage(text, 8000)

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.state in ("logging", "reconnecting") and self.engine.writer is not None:
            answer = QMessageBox.question(self, APP_NAME, "A session is recording. Stop it and close?")
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        self._save_settings()
        self.engine.shutdown()
        event.accept()

