"""
AnimSoft v14 – Scene Building
Mini Toolbar (top strip)

Purpose:
- Thin utility toolbar
- Holds save / undo / redo / import / export later
- No logic yet, layout only
"""

from __future__ import annotations

from PyQt5.QtWidgets import QFrame, QHBoxLayout, QSizePolicy


class MiniToolbar(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setFixedHeight(36)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.setStyleSheet(
            """
            QFrame {
                background-color: #f3f6fb;
                border-bottom: 1px solid #d6dde8;
            }
            """
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(8)

        # Left side (empty for now)
        layout.addStretch()

        # Right side (empty placeholders for future icons)
        layout.addStretch()

