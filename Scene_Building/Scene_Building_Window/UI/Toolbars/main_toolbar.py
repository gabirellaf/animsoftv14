"""
AnimSoft v14 – Scene Building
Main Toolbar

Purpose:
- Primary navigation toolbar
- 8 evenly spaced buttons
- No labels or actions yet (layout only)
"""

from __future__ import annotations

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
)


class MainToolbar(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setFixedHeight(64)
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
        layout.setContentsMargins(24, 8, 24, 8)
        layout.setSpacing(12)

        self.buttons: list[QPushButton] = []

        for _ in range(8):
            btn = QPushButton("")
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            btn.setFocusPolicy(Qt.NoFocus)

            btn.setStyleSheet(
                """
                QPushButton {
                    background-color: #eef2f8;
                    border: none;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background-color: #e2e8f3;
                }
                QPushButton:pressed {
                    background-color: #d6deea;
                }
                """
            )

            layout.addWidget(btn)
            self.buttons.append(btn)

