"""Picking the values to log: every value the gauge knows (GET /api/signals), the ones with a reading now marked."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QPushButton, QHBoxLayout, QVBoxLayout)

from ..protocol import LOG_CHANNELS


class ChannelDialog(QDialog):
    def __init__(self, catalogue: list[dict], live_keys: set[str], chosen: list[str], limit: int | None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Values to Log")
        self.resize(460, 600)
        self.limit = limit
        self.order: list[str] = [k for k in chosen]  # keeps the order values were ticked in (the CSV's column order)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Find (name or key)")
        self.live_only = QPushButton("Reading Now Only")
        self.live_only.setCheckable(True)
        self.live_only.setChecked(bool(live_keys))
        self.list = QListWidget()
        self.count = QLabel()

        known = set()
        for signal in catalogue:
            key = str(signal.get("key"))
            known.add(key)
            self._add(key, str(signal.get("name", key)), str(signal.get("unit", "")), key in live_keys)
        for key in chosen:  # picked earlier, not in this gauge's list (another gauge, older firmware)
            if key not in known:
                self._add(key, key, "", False)

        top = QHBoxLayout()
        top.addWidget(self.search, 1)
        top.addWidget(self.live_only)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        clear = buttons.addButton("Clear", QDialogButtonBox.ButtonRole.ResetRole)
        clear.clicked.connect(self._clear)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        note = "Ticked values are logged in the order you tick them."
        if limit:
            note += f" The gauge's recorder takes up to {limit}."
        help_label = QLabel(note)
        help_label.setWordWrap(True)
        layout.addWidget(help_label)
        layout.addLayout(top)
        layout.addWidget(self.list, 1)
        layout.addWidget(self.count)
        layout.addWidget(buttons)

        self.search.textChanged.connect(self._filter)
        self.live_only.toggled.connect(self._filter)
        self.list.itemChanged.connect(self._changed)
        self._filter()
        self._show_count()

    def _add(self, key: str, name: str, unit: str, live: bool) -> None:
        text = name + (f" ({unit})" if unit else "") + ("" if live else "   - no reading now")
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, key)
        item.setData(Qt.ItemDataRole.UserRole + 1, live)
        item.setToolTip(key)
        item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
        item.setCheckState(Qt.CheckState.Checked if key in self.order else Qt.CheckState.Unchecked)
        self.list.addItem(item)

    def _filter(self) -> None:
        text = self.search.text().strip().lower()
        live_only = self.live_only.isChecked()
        for row in range(self.list.count()):
            item = self.list.item(row)
            key = item.data(Qt.ItemDataRole.UserRole)
            matches = not text or text in item.text().lower() or text in key.lower()
            if live_only and not item.data(Qt.ItemDataRole.UserRole + 1) and key not in self.order:
                matches = False
            item.setHidden(not matches)

    def _changed(self, item: QListWidgetItem) -> None:
        key = item.data(Qt.ItemDataRole.UserRole)
        if item.checkState() == Qt.CheckState.Checked:
            if self.limit and len(self.order) >= self.limit and key not in self.order:
                self.list.blockSignals(True)
                item.setCheckState(Qt.CheckState.Unchecked)
                self.list.blockSignals(False)
                self.count.setText(f"The gauge's recorder takes at most {self.limit} values")
                return
            if key not in self.order:
                self.order.append(key)
        elif key in self.order:
            self.order.remove(key)
        self._show_count()

    def _clear(self) -> None:
        self.order = []
        self.list.blockSignals(True)
        for row in range(self.list.count()):
            self.list.item(row).setCheckState(Qt.CheckState.Unchecked)
        self.list.blockSignals(False)
        self._show_count()

    def _show_count(self) -> None:
        self.count.setText(f"{len(self.order)} picked" + (f" of {self.limit} at most" if self.limit else ""))

    def chosen(self) -> list[str]:
        return list(self.order)


GAUGE_LIMIT = LOG_CHANNELS
