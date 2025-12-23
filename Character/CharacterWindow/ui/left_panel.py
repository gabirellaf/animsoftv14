from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QScrollArea,
    QFrame, QStackedWidget, QHBoxLayout
)
from PyQt5.QtCore import Qt

from .primitives_panel import PrimitivesPanel
from .sculpt_panel import SculptPanel


class LeftPanel(QWidget):
    """
    The left-side tool panel for the Character Window.
    This panel will dynamically change based on the current Mode.
    
    - Modeling mode will show modeling tools
    - Sculpting mode will show sculpt brushes
    - Rigging mode will show rig controls
    - Expressions mode will show expression tools
    - Animate mode will show walk/talk/breath tools
    - Closet mode is a separate window, so this panel will stay minimal

    For now, this is just a clean, scrollable container.
    Each mode will populate its own tool widget (in its own file).
    """

    def __init__(self, event_bus, state_manager, mode_manager, grid_widget=None):
        super().__init__()

        self.event_bus = event_bus
        self.state_manager = state_manager
        self.mode_manager = mode_manager
        self.grid = grid_widget

        self.setMinimumWidth(180)
        self.setMaximumWidth(400)

        self.setStyleSheet("""
            QWidget {
                background-color: #252525;
                color: white;
            }
            QLabel {
                color: #d0d0d0;
                font-size: 14px;
                padding: 6px;
            }
            QFrame {
                background-color: #2e2e2e;
                border: none;
                border-radius: 4px;
            }
            QPushButton {
                background-color: #3a3a3a;
                border: none;
                color: white;
                padding: 8px;
                margin: 4px 8px;
                font-size: 13px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        # Stacked widget to switch between placeholder and tabbed views
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Create placeholder view (default tools)
        self.placeholder_view = self._create_placeholder_view()
        self.stack.addWidget(self.placeholder_view)

        # Create tabbed view (Primitives/Sculpt)
        self.tabbed_view = self._create_tabbed_view()
        self.stack.addWidget(self.tabbed_view)

        # Subscribe to Mode Change events
        self.event_bus.subscribe("mode_changed", self.on_mode_changed)

        # Start hidden - will show when user clicks modes/shapes
        self.hide()

        # Initialize default mode
        self.populate_for_mode(self.mode_manager.current_mode)

    # -----------------------------------------------------------------------

    def _create_placeholder_view(self):
        """Create the default placeholder tools view."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background-color: #252525; border: none;")

        self.container = QWidget()
        self.container_layout = QVBoxLayout()
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.setSpacing(10)
        self.container.setLayout(self.container_layout)

        scroll.setWidget(self.container)
        return scroll

    def _create_tabbed_view(self):
        """Create the tabbed Primitives/Sculpt view."""
        container = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Tab buttons (Google Chrome style)
        tab_bar = QHBoxLayout()
        tab_bar.setSpacing(0)
        tab_bar.setContentsMargins(0, 0, 0, 0)

        self.primitives_tab_btn = QPushButton("Primitives")
        self.sculpt_tab_btn = QPushButton("Sculpt")

        # Make tabs checkable for visual state
        self.primitives_tab_btn.setCheckable(True)
        self.sculpt_tab_btn.setCheckable(True)

        # Google Chrome-style tabs without borders (like real Chrome tabs)
        tab_style = """
            QPushButton {
                background-color: #1e1e1e;
                border: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                color: #888888;
                padding: 10px 20px;
                font-size: 13px;
                text-align: center;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
                color: #aaaaaa;
            }
            QPushButton:checked {
                background-color: #252525;
                color: white;
            }
        """

        self.primitives_tab_btn.setStyleSheet(tab_style)
        self.sculpt_tab_btn.setStyleSheet(tab_style)

        self.primitives_tab_btn.clicked.connect(lambda: self._switch_left_tab(0))
        self.sculpt_tab_btn.clicked.connect(lambda: self._switch_left_tab(1))

        tab_bar.addWidget(self.primitives_tab_btn)
        tab_bar.addWidget(self.sculpt_tab_btn)

        layout.addLayout(tab_bar)

        # Stacked widget for tab content
        self.tabbed_stack = QStackedWidget()

        self.primitives_panel = PrimitivesPanel()
        self.primitives_panel.shape_clicked.connect(self._handle_primitive_clicked)
        self.sculpt_panel = SculptPanel()

        self.tabbed_stack.addWidget(self.primitives_panel)
        self.tabbed_stack.addWidget(self.sculpt_panel)

        layout.addWidget(self.tabbed_stack)

        container.setLayout(layout)
        return container

    def _switch_left_tab(self, index):
        """Switch tabs and update button states."""
        self.tabbed_stack.setCurrentIndex(index)

        # Update tab button states
        self.primitives_tab_btn.setChecked(index == 0)
        self.sculpt_tab_btn.setChecked(index == 1)

    def show_placeholder_view(self):
        """Switch to placeholder tools view and hide panel."""
        self.stack.setCurrentWidget(self.placeholder_view)
        self.hide()

    def show_tabbed_view(self):
        """Switch to Primitives/Sculpt tabbed view and show panel."""
        self.stack.setCurrentWidget(self.tabbed_view)
        self.show()

    def _handle_primitive_clicked(self, shape_name):
        """Handle when a primitive is clicked in the Primitives panel."""
        if self.grid:
            self.grid.spawn_shape(shape_name)

    # -----------------------------------------------------------------------

    def clear(self):
        """Remove all widgets from the placeholder container."""
        for i in reversed(range(self.container_layout.count())):
            widget = self.container_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

    # -----------------------------------------------------------------------

    def on_mode_changed(self, mode_name):
        """Called when the mode changes anywhere in the app."""
        self.populate_for_mode(mode_name)

    # -----------------------------------------------------------------------

    def populate_for_mode(self, mode_name):
        """
        This function populates the panel based on the active mode.
        For now, we just display placeholders.
        Later, each mode will load a full tool list from its own file.
        """
        self.clear()

        header = QLabel(f"Tools — {mode_name.capitalize()}")
        self.container_layout.addWidget(header)

        # Placeholder tools (real ones will be added mode-by-mode)
        placeholder = self.create_placeholder(mode_name)
        self.container_layout.addWidget(placeholder)

        self.container_layout.addStretch()

    # -----------------------------------------------------------------------

    def create_placeholder(self, text):
        """
        Small visual placeholder frame until real tools are added.
        """
        frame = QFrame()
        layout = QVBoxLayout()
        label = QLabel(f"[ {text.capitalize()} tools will appear here ]")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)
        frame.setLayout(layout)
        return frame

