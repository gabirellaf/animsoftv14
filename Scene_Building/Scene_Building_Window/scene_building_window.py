"""
AnimSoft v14 – Scene Building Window
Fully wired, modular layout (Phase 1 complete)

Layout:
- Mini toolbar (top strip)
- Main toolbar (primary row)
- Body:
    - Left collapsible, tabbed panel
    - Central viewport placeholder
"""

from __future__ import annotations

from PyQt5.QtWidgets import QMainWindow, QWidget

from animsoftv14.Scene_Building.Scene_Building_Window.UI.Toolbars.mini_toolbar import MiniToolbar
from animsoftv14.Scene_Building.Scene_Building_Window.UI.Toolbars.main_toolbar import MainToolbar
from animsoftv14.Scene_Building.Scene_Building_Window.UI.Panels.LeftPanel.left_panel import LeftPanel
from animsoftv14.Scene_Building.Scene_Building_Window.Viewport_Engine.viewport_placeholder import ViewportPlaceholder
from animsoftv14.Scene_Building.Scene_Building_Window.UI.Layout.layout_manager import SceneBuildingLayoutManager


class SceneBuildingWindow(QMainWindow):
    """
    Main window for the Scene Building system.
    """

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("AnimSoft v14 – Scene Building")
        self.resize(1400, 900)

        # -------------------------------------------------
        # Root widget
        # -------------------------------------------------
        self.root = QWidget(self)
        self.setCentralWidget(self.root)

        # -------------------------------------------------
        # Core UI components
        # -------------------------------------------------
        self.mini_toolbar = MiniToolbar(self)
        self.main_toolbar = MainToolbar(self)
        self.left_panel = LeftPanel(self)
        self.viewport = ViewportPlaceholder(self)

        # -------------------------------------------------
        # Layout composition
        # -------------------------------------------------
        self.layout_manager = SceneBuildingLayoutManager(
            root=self.root,
            mini_toolbar=self.mini_toolbar,
            main_toolbar=self.main_toolbar,
            left_panel=self.left_panel,
            viewport=self.viewport,
        )
        self.layout_manager.build()

