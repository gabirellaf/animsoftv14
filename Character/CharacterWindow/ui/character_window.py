import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QSplitter, QApplication
)
from PyQt5.QtCore import Qt

# --- Internal Imports (Each of these files will be created later) ---
# UI
from ui.file_toolbar import FileToolbar
from ui.top_toolbar import TopToolbar
from ui.secondary_toolbar import SecondaryToolbar
from ui.left_panel import LeftPanel
from ui.right_panel import RightPanel

# Viewport
from viewport.modeling_viewport import ModelingViewport

# Core Systems
from core.mode_manager import ModeManager
from core.state_manager import StateManager
from core.event_bus import EventBus

# Input
from input.input_router import InputRouter

# Debug
from debug.input_reporter import InputReporter


class CharacterWindow(QMainWindow):
    """
    The main Character Window for AnimSoft.
    This is the full modeling/sculpting/rigging environment.

    Architecture:
    -------------------------------------------------------------------
    |                        Top Toolbar                              |
    -------------------------------------------------------------------
    | Left Panel |               Viewport               | Right Panel |
    -------------------------------------------------------------------

    Everything that happens in Character Mode lives inside this class.
    """

    def __init__(self):
        super().__init__()

        # -------------------- BASE PATH DETECTION ---------------------
        # Detect the Character/CharacterWindow directory for loading resources
        # This allows the window to work correctly when launched from Main Window
        self.base_path = Path(__file__).parent.parent.resolve()
        print(f"[CharacterWindow] Base path set to: {self.base_path}")

        # -------------------- CORE SYSTEMS ----------------------------
        self.event_bus = EventBus()
        self.state_manager = StateManager(self.event_bus)
        self.mode_manager = ModeManager(self.event_bus, self.state_manager)

        # Initialize camera state - start from above looking down
        self.state_manager.set_value("camera_state", {
            "rot_x": 60.0,  # Look down at the grid from above
            "rot_y": 45.0,
            "pan_x": 0.0,
            "pan_y": 0.0,
            "distance": 12.0  # Pull back a bit to see more of the grid
        })

        # Input router handles all user input (keys, mouse, drag, etc.)
        self.input_router = InputRouter(
            event_bus=self.event_bus,
            state_manager=self.state_manager,
            mode_manager=self.mode_manager
        )

        # -------------------- DEBUG INPUT REPORTER ---------------------
        # Tracks ALL user interactions for debugging
        self.input_reporter = InputReporter(enabled=True)
        print("\n" + "="*70)
        print("INPUT REPORTER ACTIVE - All interactions will be logged")
        print("This helps debug event handling issues")
        print("="*70 + "\n")

        # -------------------- UI INITIALIZATION ------------------------
        self.setWindowTitle("AnimSoft — Character Modeling")
        self.setMinimumSize(1500, 900)

        # Neutral theme (gray/black/white)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #202020;
            }
        """)

        # Create the root layout container
        central_widget = QWidget()
        central_layout = QVBoxLayout()
        central_widget.setLayout(central_layout)
        central_widget.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(central_widget)

        # -------------------- FILE TOOLBAR ------------------------------
        self.file_toolbar = FileToolbar(self.event_bus, self.state_manager)
        central_layout.addWidget(self.file_toolbar)

        # -------------------- TOP TOOLBAR ------------------------------
        self.toolbar = TopToolbar(self.event_bus, self.mode_manager)
        central_layout.addWidget(self.toolbar)

        # -------------------- SECONDARY TOOLBAR ------------------------
        self.secondary_toolbar = SecondaryToolbar(self.event_bus, self.state_manager)
        central_layout.addWidget(self.secondary_toolbar)

        # Connect coordinate toggle to viewport (will be set after viewport is created)
        self.coord_toggle_connection = None

        # -------------------- MAIN SPLITTER (PANELS + VIEWPORT) -------
        main_splitter = QSplitter(Qt.Horizontal)
        main_splitter.setHandleWidth(0)
        main_splitter.setStyleSheet("QSplitter::handle { background-color: transparent; }")

        # Viewport (ModernGL) - create first so we can pass grid to panels
        self.viewport = ModelingViewport(
            event_bus=self.event_bus,
            state_manager=self.state_manager,
            input_router=self.input_router
        )

        # Left Panel (Tools)
        self.left_panel = LeftPanel(
            event_bus=self.event_bus,
            state_manager=self.state_manager,
            mode_manager=self.mode_manager,
            grid_widget=self.viewport.grid
        )
        main_splitter.addWidget(self.left_panel)
        main_splitter.setStretchFactor(0, 0)  # don't over-expand

        main_splitter.addWidget(self.viewport)
        main_splitter.setStretchFactor(1, 10)  # main focus

        # Right Panel (Presets / Properties / etc.)
        self.right_panel = RightPanel(
            event_bus=self.event_bus,
            state_manager=self.state_manager,
            mode_manager=self.mode_manager,
            grid_widget=self.viewport.grid,
            left_panel=self.left_panel,
            base_path=self.base_path
        )
        main_splitter.addWidget(self.right_panel)
        main_splitter.setStretchFactor(2, 0)

        # Set initial widths for side panels (can be resized)
        # Right panel expanded for better preset viewing
        main_splitter.setSizes([200, 700, 400])

        central_layout.addWidget(main_splitter)

        # -------------------- INPUT CONNECTIONS ------------------------
        # Allows the viewport to forward all mouse + key events to InputRouter
        self.viewport.set_input_router(self.input_router)

        # Connect coordinate toggle
        self.secondary_toolbar.coordinate_toggle_changed.connect(self.viewport.toggle_coordinate_display)

        # Camera view controls now in viewport overlay (directly connected)

        # Connect toolbar to left panel
        self.toolbar.set_left_panel(self.left_panel)

        # -------------------- INSTALL INPUT REPORTER -------------------
        # Install event filter on the main window and all child widgets
        self._install_input_reporter()

        # -------------------- SHOW WINDOW ------------------------------
        self.show()

    def _install_input_reporter(self):
        """Install the input reporter on all widgets for comprehensive tracking."""
        # Install on main window
        self.installEventFilter(self.input_reporter)

        # Install on all major components
        widgets_to_track = [
            self.file_toolbar,
            self.toolbar,
            self.secondary_toolbar,
            self.left_panel,
            self.right_panel,
            self.viewport,
            self.viewport.grid,
        ]

        for widget in widgets_to_track:
            if widget:
                widget.installEventFilter(self.input_reporter)

        print("[InputReporter] Event filters installed on all major widgets")


