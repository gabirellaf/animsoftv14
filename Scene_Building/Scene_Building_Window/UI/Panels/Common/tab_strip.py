"""
AnimSoft v14 – Scene Building
Common Tab Strip

Purpose:
- Reusable horizontal tab strip
- Manages active state
- Emits selection changes
- Does NOT manage tab content
"""

from __future__ import annotations

from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
)


class TabStrip(QFrame):
    """
    Generic tab strip widget.

    Emits:
        tab_changed(int): index of the newly selected tab
    """

    tab_changed = pyqtSignal(int)

    def __init__(self, tab_count: int, parent=None) -> None:
        super().__init__(parent)

        self._active_index = 0
        self._tabs: list[QPushButton] = []

        self.setFixedHeight(44)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.setStyleSheet(
            """
            QFrame {
                background-color: #ffffff;
                border-bottom: 1px solid #d6dde8;
            }
            """
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        for i in range(tab_count):
            tab = QPushButton("")
            tab.setCheckable(True)
            tab.setAutoExclusive(True)
            tab.setFocusPolicy(Qt.NoFocus)
            tab.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

            tab.setStyleSheet(
                """
                QPushButton {
                    background-color: #eef2f8;
                    border: none;
                    border-radius: 8px;
                }
                QPushButton:hover {
                    background-color: #e2e8f3;
                }
                QPushButton:checked {
                    background-color: #d6deea;
                }
                """
            )

            tab.clicked.connect(lambda _, idx=i: self._on_tab_clicked(idx))

            layout.addWidget(tab)
            self._tabs.append(tab)

        if self._tabs:
            self._tabs[0].setChecked(True)

    # --------------------------------------------------
    # Internal
    # --------------------------------------------------

    def _on_tab_clicked(self, index: int) -> None:
        if index == self._active_index:
            return
        self._active_index = index
        self.tab_changed.emit(index)

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def active_index(self) -> int:
        return self._active_index

    def set_active(self, index: int) -> None:
        if 0 <= index < len(self._tabs):
            self._tabs[index].setChecked(True)
            self._active_index = index
            self.tab_changed.emit(index)

