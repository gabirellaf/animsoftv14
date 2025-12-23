"""
AnimSoft v14 – Scene Building
Layout Manager

Purpose:
- Centralizes window composition
- Owns how panels and viewport are arranged
- Keeps SceneBuildingWindow clean and declarative
"""

from __future__ import annotations

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
)


class SceneBuildingLayoutManager:
    """
    Composes the main Scene Building window layout.

    Structure:
    - Vertical stack:
        - Mini toolbar
        - Main toolbar
        - Body
    - Body:
        - Left panel
        - Viewport
        - (Right panel later)
    """

    def __init__(
        self,
        root: QWidget,
        mini_toolbar: QWidget,
        main_toolbar: QWidget,
        left_panel: QWidget,
        viewport: QWidget,
    ) -> None:
        self.root = root
        self.mini_toolbar = mini_toolbar
        self.main_toolbar = main_toolbar
        self.left_panel = left_panel
        self.viewport = viewport

    # --------------------------------------------------
    # Build
    # --------------------------------------------------

    def build(self) -> None:
        root_layout = QVBoxLayout(self.root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top toolbars
        root_layout.addWidget(self.mini_toolbar)
        root_layout.addWidget(self.main_toolbar)

        # Body
        body = QWidget(self.root)
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        body_layout.addWidget(self.left_panel)
        body_layout.addWidget(self.viewport)

        root_layout.addWidget(body)

