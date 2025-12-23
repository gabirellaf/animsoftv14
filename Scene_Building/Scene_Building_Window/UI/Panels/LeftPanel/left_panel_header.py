"""
AnimSoft v14 – Scene Building
Left Panel Header

Purpose:
- Top header bar for the left panel
- Hosts the collapse / expand arrow button
- Emits intent, does NOT control panel behavior directly
"""

from __future__ import annotations

from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QPushButton, QSizePolicy


class LeftPanelHeader(QFrame):
    """
    Header bar for the left panel.

    Emits:
        collapse_toggled(bool): True if collapsing, False if expanding
    """

    collapse_toggled = pyqtSignal(bool)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._collapsed = False

        self.setFixedHeight(40)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.setStyleSheet(
            """
            QFrame {
                background-color: #f7f9fc;
                border-bottom: 1px solid #d6dde8;
            }
            """
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(0)

        self.collapse_button = QPushButton("◀")
        self.collapse_button.setFixedSize(28, 28)
        self.collapse_button.setFocusPolicy(Qt.NoFocus)

        self.collapse_button.setStyleSheet(
            """
            QPushButton {
                border: none;
                background-color: transparent;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #e8edf5;
                border-radius: 6px;
            }
            """
        )

        self.collapse_button.clicked.connect(self._on_toggle_clicked)

        layout.addWidget(self.collapse_button)
        layout.addStretch()

    def _on_toggle_clicked(self) -> None:
        self._collapsed = not self._collapsed
        self.collapse_button.setText("▶" if self._collapsed else "◀")
        self.collapse_toggled.emit(self._collapsed)

