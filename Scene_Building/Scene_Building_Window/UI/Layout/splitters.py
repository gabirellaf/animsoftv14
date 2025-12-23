"""
AnimSoft v14 – Scene Building
Splitters (Layout)

Purpose:
- Standardized splitter behavior for resizable panels
- Ensures consistent look and feel across AnimSoft
- No assumptions about orientation or usage
"""

from __future__ import annotations

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QSplitter


class AnimSoftSplitter(QSplitter):
    """
    Standard splitter used across AnimSoft.

    This centralizes:
    - handle width
    - styling
    - interaction feel

    Orientation is provided by the caller.
    """

    def __init__(self, orientation: Qt.Orientation, parent=None) -> None:
        super().__init__(orientation, parent)

        self.setHandleWidth(6)
        self.setChildrenCollapsible(False)

        self.setStyleSheet(
            """
            QSplitter::handle {
                background-color: #e6ebf2;
            }

            QSplitter::handle:hover {
                background-color: #cfd8e6;
            }
            """
        )

