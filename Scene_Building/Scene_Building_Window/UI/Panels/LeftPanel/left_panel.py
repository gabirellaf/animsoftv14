"""
AnimSoft v14 – Scene Building
Left Panel (Collapsible, Tabbed)

Purpose:
- Left-side panel with:
  - header (collapse arrow)
  - tab strip
  - content area (placeholder for now)
- Uses the shared CollapsiblePanel behavior
"""

from __future__ import annotations

from PyQt5.QtWidgets import QFrame, QVBoxLayout, QSizePolicy

from animsoftv14.Scene_Building.Scene_Building_Window.UI.Panels.Common.collapsible_panel import CollapsiblePanel
from animsoftv14.Scene_Building.Scene_Building_Window.UI.Panels.LeftPanel.left_panel_header import LeftPanelHeader
from animsoftv14.Scene_Building.Scene_Building_Window.UI.Panels.LeftPanel.left_panel_tabs import LeftPanelTabs


class LeftPanel(CollapsiblePanel):
    EXPANDED_WIDTH = 300
    COLLAPSED_WIDTH = 40

    def __init__(self, parent=None) -> None:
        super().__init__(
            expanded_width=self.EXPANDED_WIDTH,
            collapsed_width=self.COLLAPSED_WIDTH,
            parent=parent,
        )

        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.setStyleSheet(
            """
            QFrame {
                background-color: #ffffff;
                border-right: 1px solid #d6dde8;
            }
            """
        )

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # Header (collapse arrow)
        self.header = LeftPanelHeader(self)
        self.header.collapse_toggled.connect(self._on_header_toggle)
        self.layout.addWidget(self.header)

        # Tabs (placeholder tabs, no labels yet)
        self.tabs = LeftPanelTabs(tab_count=5, parent=self)
        self.layout.addWidget(self.tabs)

        # Content placeholder (we'll replace this with real tab content later)
        self.content = QFrame(self)
        self.content.setStyleSheet("QFrame { background-color: #ffffff; }")
        self.layout.addWidget(self.content)

    def _on_header_toggle(self, collapsed: bool) -> None:
        if collapsed:
            self.collapse()
        else:
            self.expand()

        # Optional: hide tabs/content when collapsed to keep it ultra-clean.
        # You can comment these out if you prefer them still visible.
        self.tabs.setVisible(not collapsed)
        self.content.setVisible(not collapsed)

