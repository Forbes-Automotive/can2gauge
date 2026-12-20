"""The graph: any number of the session's values over time, with a crosshair that reads every value at one moment.

Three views, all on one y-axis per plot (never two scales on one plot):
  Overlay, scaled to fit  every value drawn against its own range (0-100 % of min..max in view), so a 0-7000 rpm
                          trace and a 0-1.5 bar trace share the plot; the table shows the real values at the cursor
  Overlay, real units     every value on one real-unit axis (for values with the same unit: EGTs, wheel speeds ...)
  Stacked                 one plot per value, the time axes linked
"""

from __future__ import annotations

import math

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDoubleSpinBox, QHBoxLayout, QHeaderView,
                               QLabel, QPushButton, QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ..protocol import Channel

SURFACE = "#191919"
TEXT = "#efefef"
TEXT_SECONDARY = "#9c9c9c"
GRID_ALPHA = 0.15
# the validated categorical slots for a dark surface, in fixed order; channels 9-16 take the same hues dashed
SERIES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]

MODES = ["Overlay, scaled to fit", "Overlay, real units", "Stacked"]


class Buffer:
    """A float column that grows: appends are cheap, and a view handed to the plot stays valid while it grows."""

    def __init__(self, data=None):
        values = np.asarray(data if data is not None else [], dtype=np.float64)
        self.data = np.empty(max(1024, len(values) * 2))
        self.data[: len(values)] = values
        self.size = len(values)

    def extend(self, values) -> None:
        values = np.asarray(values, dtype=np.float64)
        needed = self.size + len(values)
        if needed > len(self.data):
            grown = np.empty(max(needed, len(self.data) * 2))
            grown[: self.size] = self.data[: self.size]
            self.data = grown
        self.data[self.size: needed] = values
        self.size = needed

    def view(self) -> np.ndarray:
        return self.data[: self.size]

    def __len__(self) -> int:
        return self.size

    def __getitem__(self, index: int) -> float:
        return float(self.data[index]) if 0 <= index < self.size else math.nan


def series_pen(index: int) -> QPen:
    pen = pg.mkPen(SERIES[index % len(SERIES)], width=2)
    if index >= len(SERIES):
        pen.setStyle(Qt.PenStyle.DashLine)
    pen.setCosmetic(True)
    return pen


def format_value(value: float) -> str:
    if value is None or math.isnan(value):
        return "--"
    magnitude = abs(value)
    if magnitude >= 1000:
        return f"{value:.0f}"
    if magnitude >= 100:
        return f"{value:.1f}"
    if magnitude >= 10:
        return f"{value:.2f}"
    return f"{value:.3f}"


class GraphView(QWidget):
    """set_channels(), then append() as samples arrive (or set_data() for a whole file)."""

    visibilityChanged = Signal()

    def __init__(self, live: bool = True, parent=None):
        super().__init__(parent)
        pg.setConfigOptions(antialias=True, background=SURFACE, foreground=TEXT_SECONDARY)
        self.live = live
        self.channels: list[Channel] = []
        self.times = Buffer()
        self.values: list[Buffer] = []
        self.visible: list[bool] = []
        self.dirty = False
        self.cursor_time: float | None = None
        self.plots: list[pg.PlotItem] = []
        self.curves: list[pg.PlotDataItem | None] = []
        self.cursor_lines: list[pg.InfiniteLine] = []

        # toolbar
        self.mode_box = QComboBox()
        self.mode_box.addItems(MODES)
        self.follow_box = QCheckBox("Follow live")
        self.follow_box.setChecked(live)
        self.follow_box.setVisible(live)
        self.window_box = QDoubleSpinBox()
        self.window_box.setRange(2, 3600)
        self.window_box.setValue(60)
        self.window_box.setSuffix(" s")
        self.window_box.setToolTip("How much of the session Follow Live shows")
        self.window_box.setVisible(live)
        self.fit_button = QPushButton("Show All")
        self.cursor_label = QLabel("")
        self.cursor_label.setStyleSheet(f"color: {TEXT_SECONDARY}")
        bar = QHBoxLayout()
        bar.addWidget(QLabel("View"))
        bar.addWidget(self.mode_box)
        bar.addSpacing(12)
        bar.addWidget(self.follow_box)
        bar.addWidget(self.window_box)
        bar.addWidget(self.fit_button)
        bar.addStretch(1)
        bar.addWidget(self.cursor_label)

        # the value table (legend, picker and readout in one)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Value", "At cursor", "Unit"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setMinimumWidth(250)
        self.table.itemChanged.connect(self._item_changed)

        self.canvas = pg.GraphicsLayoutWidget()
        self.canvas.scene().sigMouseMoved.connect(self._mouse_moved)

        splitter = QSplitter()
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(self.table)
        buttons = QHBoxLayout()
        for text, state in (("All", True), ("None", False)):
            button = QPushButton(text)
            button.clicked.connect(lambda _=False, s=state: self.set_all_visible(s))
            buttons.addWidget(button)
        left_layout.addLayout(buttons)
        splitter.addWidget(left)
        splitter.addWidget(self.canvas)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([280, 900])

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addLayout(bar)
        layout.addWidget(splitter, 1)

        self.mode_box.currentIndexChanged.connect(self._rebuild)
        self.follow_box.toggled.connect(self._follow_toggled)
        self.window_box.valueChanged.connect(lambda _: self._mark_dirty())
        self.fit_button.clicked.connect(self.show_all)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._redraw)
        self.timer.start(100)
        self._rebuild()

    # ----- data -----
    def set_channels(self, channels: list[Channel], visible: list[bool] | None = None) -> None:
        self.channels = list(channels)
        self.times = Buffer()
        self.values = [Buffer() for _ in channels]
        self.visible = list(visible) if visible and len(visible) == len(channels) else \
            [index < 8 for index in range(len(channels))]
        self.cursor_time = None
        with QSignalBlocker(self.table):
            self.table.setRowCount(len(channels))
            for row, channel in enumerate(channels):
                name = QTableWidgetItem(channel.name)
                name.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
                name.setCheckState(Qt.CheckState.Checked if self.visible[row] else Qt.CheckState.Unchecked)
                swatch = QColor(SERIES[row % len(SERIES)])
                name.setData(Qt.ItemDataRole.DecorationRole, swatch)
                name.setToolTip(channel.key + (" (dashed line)" if row >= len(SERIES) else ""))
                self.table.setItem(row, 0, name)
                value = QTableWidgetItem("--")
                value.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, 1, value)
                self.table.setItem(row, 2, QTableWidgetItem(channel.unit))
        self._rebuild()

    def append(self, times: list[float], values: list[list[float]]) -> None:
        if not times or not self.channels:
            return
        self.times.extend(times)
        for index, column in enumerate(self.values):
            source = values[index] if index < len(values) else []
            if len(source) == len(times):
                column.extend(source)
            else:
                column.extend(list(source[:len(times)]) + [math.nan] * (len(times) - len(source)))
        self._mark_dirty()

    def set_data(self, times: list[float], values: list[list[float]]) -> None:
        self.times = Buffer(times)
        self.values = [Buffer(column) for column in values]
        self._mark_dirty()
        self.show_all()

    def clear(self) -> None:
        self.set_channels([])

    def sample_count(self) -> int:
        return len(self.times)

    # ----- drawing -----
    def _mark_dirty(self) -> None:
        self.dirty = True

    def _np(self, index: int | None = None) -> np.ndarray:
        source = self.times if index is None else self.values[index]
        return source.view()[: len(self.times)]

    def _rebuild(self) -> None:
        self.canvas.clear()
        self.plots = []
        self.curves = [None] * len(self.channels)
        self.cursor_lines = []
        mode = self.mode_box.currentIndex()
        shown = [i for i, v in enumerate(self.visible) if v]
        if mode == 2:  # stacked
            first = None
            for position, index in enumerate(shown):
                plot = self.canvas.addPlot(row=position, col=0)
                self._style_plot(plot, last=position == len(shown) - 1)
                plot.setLabel("left", self.channels[index].label, color=TEXT_SECONDARY)
                plot.getAxis("left").setWidth(70)
                if first is None:
                    first = plot
                else:
                    plot.setXLink(first)
                self.curves[index] = self._make_curve(plot, index)
                self.plots.append(plot)
        else:
            plot = self.canvas.addPlot(row=0, col=0)
            self._style_plot(plot, last=True)
            if mode == 0:
                plot.setLabel("left", "% of each value's range in view", color=TEXT_SECONDARY)
                plot.setYRange(-3, 103, padding=0)
                plot.setMouseEnabled(x=True, y=False)
            else:
                units = sorted({self.channels[i].unit for i in shown})
                plot.setLabel("left", ", ".join(u for u in units if u) or "value", color=TEXT_SECONDARY)
                if len(units) > 1:
                    self.cursor_label.setText("Mixed units on one scale - Scaled to Fit or Stacked may read better")
            for index in shown:
                self.curves[index] = self._make_curve(plot, index)
            self.plots.append(plot)
        for plot in self.plots:
            line = pg.InfiniteLine(angle=90, movable=False, pen=pg.mkPen(TEXT_SECONDARY, width=1))
            line.setVisible(False)
            plot.addItem(line, ignoreBounds=True)
            self.cursor_lines.append(line)
            plot.sigXRangeChanged.connect(self._range_changed)
            plot.getViewBox().sigRangeChangedManually.connect(self._range_changed_by_hand)
        self.dirty = True
        self._redraw()

    def _style_plot(self, plot: pg.PlotItem, last: bool) -> None:
        plot.showGrid(x=True, y=True, alpha=GRID_ALPHA)
        plot.setClipToView(True)
        plot.setDownsampling(auto=True, mode="peak")
        plot.getAxis("bottom").setStyle(showValues=last)
        if last:
            plot.setLabel("bottom", "Time", units="s", color=TEXT_SECONDARY)
        plot.getViewBox().setMenuEnabled(False)

    def _make_curve(self, plot: pg.PlotItem, index: int) -> pg.PlotDataItem:
        curve = plot.plot([], [], pen=series_pen(index), connect="finite")
        curve.setZValue(10 + index)
        return curve

    def _visible_x_range(self) -> tuple[float, float] | None:
        times = self._np()
        if not len(times):
            return None
        if self.live and self.follow_box.isChecked():
            end = times[-1]
            return (max(times[0], end - self.window_box.value()), end)
        return None

    def _redraw(self) -> None:
        if not self.dirty or not self.plots:
            return
        self.dirty = False
        times = self._np()
        x_range = self._visible_x_range()
        if x_range is not None:
            self._setting_range = True
            for plot in self.plots[:1]:
                plot.setXRange(x_range[0], x_range[1] + 1e-6, padding=0.01)
            self._setting_range = False
        mode = self.mode_box.currentIndex()
        view = self.plots[0].getViewBox().viewRange()[0]
        for index, curve in enumerate(self.curves):
            if curve is None:
                continue
            values = self._np(index)
            if mode == 0:
                values = self._scaled(times, values, view)
            curve.setData(times, values)
        if mode != 0:
            for plot in self.plots:
                plot.enableAutoRange(axis="y")
                plot.setAutoVisible(y=True)
        self._update_readout()

    def _scaled(self, times: np.ndarray, values: np.ndarray, view: list[float]) -> np.ndarray:
        """0-100 % of the value's own min..max in the time range in view."""
        if not len(values):
            return values
        start, end = np.searchsorted(times, [view[0], view[1]])
        window = values[max(0, start - 1): min(len(values), end + 1)]
        finite = window[np.isfinite(window)] if len(window) else window
        if not len(finite):
            finite = values[np.isfinite(values)]
        if not len(finite):
            return values
        low, high = float(finite.min()), float(finite.max())
        if high - low < 1e-9:
            return np.where(np.isfinite(values), 50.0, np.nan)
        return (values - low) / (high - low) * 100.0

    def _range_changed(self, *_args) -> None:
        if self.mode_box.currentIndex() == 0 and not getattr(self, "_setting_range", False):
            self.dirty = True  # the scaling follows the time range in view

    def _range_changed_by_hand(self, *_args) -> None:
        # panning or zooming by hand stops Follow Live, so the view stays where it was put
        if self.live and self.follow_box.isChecked():
            with QSignalBlocker(self.follow_box):
                self.follow_box.setChecked(False)
        self.dirty = True

    def _follow_toggled(self, on: bool) -> None:
        self.dirty = True

    def show_all(self) -> None:
        times = self._np()
        if self.live:
            with QSignalBlocker(self.follow_box):
                self.follow_box.setChecked(False)
        if len(times) and self.plots:
            self._setting_range = True
            self.plots[0].setXRange(times[0], times[-1] + 1e-6, padding=0.01)
            self._setting_range = False
        self.dirty = True

    # ----- visibility -----
    def _item_changed(self, item: QTableWidgetItem) -> None:
        if item.column() != 0:
            return
        row = item.row()
        if row < len(self.visible):
            self.visible[row] = item.checkState() == Qt.CheckState.Checked
            self._rebuild()
            self.visibilityChanged.emit()

    def set_all_visible(self, state: bool) -> None:
        self.visible = [state] * len(self.channels)
        with QSignalBlocker(self.table):
            for row in range(self.table.rowCount()):
                self.table.item(row, 0).setCheckState(Qt.CheckState.Checked if state else Qt.CheckState.Unchecked)
        self._rebuild()
        self.visibilityChanged.emit()

    # ----- the crosshair -----
    def _mouse_moved(self, position) -> None:
        for plot, line in zip(self.plots, self.cursor_lines):
            if plot.sceneBoundingRect().contains(position):
                self.cursor_time = plot.getViewBox().mapSceneToView(position).x()
                break
        else:
            self.cursor_time = None
        self._update_readout()

    def _update_readout(self) -> None:
        times = self._np()
        at = self.cursor_time
        for line in self.cursor_lines:
            line.setVisible(at is not None)
            if at is not None:
                line.setValue(at)
        if not len(times):
            return
        if at is None:
            index = len(times) - 1
            if self.mode_box.currentIndex() != 1 or not self.cursor_label.text().startswith("Mixed"):
                self.cursor_label.setText(f"Latest: {times[-1]:.2f} s")
        else:
            index = int(np.clip(np.searchsorted(times, at), 0, len(times) - 1))
            if index > 0 and abs(times[index - 1] - at) < abs(times[index] - at):
                index -= 1
            self.cursor_label.setText(f"Cursor: {times[index]:.3f} s")
        with QSignalBlocker(self.table):
            for row in range(min(self.table.rowCount(), len(self.values))):
                column = self.values[row]
                value = column[index] if index < len(column) else math.nan
                item = self.table.item(row, 1)
                if item is not None:
                    item.setText(format_value(value))

