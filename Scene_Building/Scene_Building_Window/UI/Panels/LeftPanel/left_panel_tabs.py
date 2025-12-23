"""
AnimSoft v14 – Scene Building
Left Panel Tabs

Purpose:
- Horizontal tab strip for the left panel
- Manages selection state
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


class LeftPanelTabs(QFrame):
    """
    Tab strip for the left panel.

    Emits:
        tab_changed(int): index of the selected tab
    """

    tab_changed = pyqtSignal(int)

    def __init__(self, tab_count: int = 5, parent=None) -> None:
        super().__init__(parent)

        self._active_index = 0
        self._buttons: list[QPushButton] = []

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
            btn = QPushButton("")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setFocusPolicy(Qt.NoFocus)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

            btn.setStyleSheet(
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

            btn.clicked.connect(lambda _, idx=i: self._on_tab_clicked(idx))

            layout.addWidget(btn)
            self._buttons.append(btn)

        # Activate first tab by default
        if self._buttons:
            self._buttons[0].setChecked(True)

    def _on_tab_clicked(self, index: int) -> None:
        if index == self._active_index:
            return

        self._active_index = index
        self.tab_changed.emit(index)

    def active_index(self) -> int:
        return self._active_index

