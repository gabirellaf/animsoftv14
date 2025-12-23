"""
AnimSoft v14 – Scene Building
Viewport Placeholder

Purpose:
- Dedicated viewport widget for Scene Building
- Placeholder only (no rendering engine yet)
- Establishes a clean handoff point for future 2D/3D rendering
"""

from __future__ import annotations

from PyQt5.QtWidgets import QFrame, QSizePolicy


class ViewportPlaceholder(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.setStyleSheet(
            """
            QFrame {
                background-color: #cfe9ff;  /* soft sky blue */
            }
            """
        )

