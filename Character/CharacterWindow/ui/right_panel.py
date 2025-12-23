from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QLabel, QScrollArea, QFrame
)
from PyQt5.QtCore import Qt

from ui.presets.presets_panel import PresetsPanel
from ui.shapes_panel import ShapesPanel


class RightPanel(QWidget):
    """
    The right-side multi-tab panel for the Character Window.
    Contains:
        - Presets (default)
        - Shapes

    Tabs are switchable and content is loaded into a QStackedWidget.
    Every tab's content will live in its own file for modularity.
    """

    def __init__(self, event_bus, state_manager, mode_manager, grid_widget=None, left_panel=None, base_path=None):
        super().__init__()

        self.event_bus = event_bus
        self.state_manager = state_manager
        self.mode_manager = mode_manager
        self.grid = grid_widget
        self.left_panel = left_panel
        self.base_path = base_path  # Base path for loading resources

        self.setMinimumWidth(200)
        self.setMaximumWidth(400)

        self.setStyleSheet("""
            QWidget {
                background-color: #252525;
                color: white;
            }
            QLabel {
                color: #d0d0d0;
            }
        """)

        # ----------------------- LAYOUT ---------------------------------

        # Main content layout (no collapse button)
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(6, 6, 6, 6)
        content_layout.setSpacing(6)
        self.setLayout(content_layout)

        # ----------------------- TAB BAR --------------------------------

        self.tab_buttons = {}
        tab_bar = QHBoxLayout()
        tab_bar.setSpacing(0)
        tab_bar.setContentsMargins(0, 0, 0, 0)

        tabs = [
            ("Presets", "presets"),
            ("Shapes", "shapes")
        ]

        for label, identifier in tabs:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, t=identifier: self.switch_tab(t))

            # Google Chrome-style tabs with rounded edges
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1e1e1e;
                    border: none;
                    border-top: 2px solid transparent;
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
                    border-top: 2px solid #5a9fd4;
                    color: white;
                }
            """)

            self.tab_buttons[identifier] = btn
            tab_bar.addWidget(btn)

        content_layout.addLayout(tab_bar)

        # ----------------------- STACKED CONTENT -------------------------

        self.stack = QStackedWidget()
        self.stack.setContentsMargins(0, 0, 0, 0)

        # Create content for each tab
        self.presets_widget = PresetsPanel(
            event_bus=self.event_bus,
            spawn_callback=self._spawn_preset_parts,
            left_panel=self.left_panel,
            state_manager=self.state_manager,
            base_path=self.base_path
        )
        self.shapes_widget = ShapesPanel()
        self.shapes_widget.shape_clicked.connect(self.handle_shape_clicked)

        # Connect preset creator panel to grid widget
        if self.grid:
            self.grid.preset_creator_panel = self.presets_widget.creator_panel
            print("[RightPanel] Connected preset creator panel to grid widget")

        self.stack.addWidget(self.presets_widget)
        self.stack.addWidget(self.shapes_widget)

        content_layout.addWidget(self.stack)

        # Default tab
        self.switch_tab("presets")

    # ----------------------------------------------------------------------

    def switch_tab(self, identifier):
        """Switch which panel content is shown."""
        # Uncheck all tabs first
        for tab_id, btn in self.tab_buttons.items():
            btn.setChecked(tab_id == identifier)

        if identifier == "presets":
            self.stack.setCurrentWidget(self.presets_widget)
            # Revert left panel to placeholder on Presets tab
            if self.left_panel:
                self.left_panel.show_placeholder_view()
        elif identifier == "shapes":
            self.stack.setCurrentWidget(self.shapes_widget)
            # Revert left panel to placeholder on Shapes tab
            if self.left_panel:
                self.left_panel.show_placeholder_view()

    # ----------------------------------------------------------------------

    def handle_shape_clicked(self, shape_name):
        """
        Handle when a shape is clicked in the ShapesPanel.
        Spawns the shape in the grid viewport and shows left panel.
        """
        if self.grid:
            self.grid.spawn_shape(shape_name)
        # Show left panel when shape is clicked
        if self.left_panel:
            self.left_panel.show()

    # ----------------------------------------------------------------------

    def _spawn_preset_parts(self, parts):
        """
        Spawn preset parts into the viewport.
        Parts is a list of part dictionaries with mesh_file, position, rotation, scale.
        """
        if not self.grid:
            print("[RightPanel] Error: No grid widget available")
            return

        from pathlib import Path
        import json

        print(f"[RightPanel] Spawning {len(parts)} preset parts")

        # Use base_path if available, otherwise use current directory
        presets_folder = self.base_path / "presets" if self.base_path else Path("presets")
        print(f"[RightPanel] Using presets folder: {presets_folder}")

        for part in parts:
            # Get the mesh file path
            mesh_file = part.get("mesh_file", "")
            if not mesh_file:
                print(f"[RightPanel] Warning: Part has no mesh_file: {part}")
                continue

            # Load mesh data from file using absolute path
            mesh_path = presets_folder / mesh_file
            if not mesh_path.exists():
                # Try finding it in the custom category
                for category in ["custom", "bipedal", "quadrupedal", "aerial", "aquatic", "serpentine", "mechanical", "simple"]:
                    alt_path = presets_folder / category / mesh_file
                    if alt_path.exists():
                        mesh_path = alt_path
                        break

            if not mesh_path.exists():
                print(f"[RightPanel] Error: Mesh file not found: {mesh_file}")
                continue

            try:
                # Load mesh JSON
                with open(mesh_path, "r") as f:
                    mesh_data = json.load(f)

                # Get transform data:
                # - First check if part entry has explicit transforms (old preset system)
                # - If not, use transforms from mesh file (new standalone system)
                position = part.get("position") or mesh_data.get("default_position", [0, 0, 0])
                rotation = part.get("rotation") or mesh_data.get("default_rotation", [0, 0, 0])
                scale = part.get("scale") or mesh_data.get("default_scale", [1, 1, 1])

                # Get part type (try to infer from filename or use "cube" as default)
                part_type = part.get("type", "cube")

                # Spawn the shape with mesh data
                print(f"[RightPanel] Spawning {part_type} from {mesh_path} at position {position}")
                obj_id = self.grid.spawn_shape_with_mesh(
                    shape_type=part_type,
                    mesh_data=mesh_data,
                    position=position,
                    rotation=rotation,
                    scale=scale
                )
                print(f"[RightPanel] Created object ID: {obj_id}")

            except Exception as e:
                print(f"[RightPanel] Error loading mesh {mesh_file}: {e}")
                import traceback
                traceback.print_exc()

    # ----------------------------------------------------------------------

    def build_placeholder(self, text):
        """
        A calm placeholder area until we build the real tab widgets.
        Scrollable to support large preset libraries.
        """
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background-color: #252525; border: none;")

        container = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(12)

        frame = QFrame()
        frame_layout = QVBoxLayout()
        frame_layout.setContentsMargins(12, 12, 12, 12)

        label = QLabel(text)
        label.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(label)
        frame.setLayout(frame_layout)

        layout.addWidget(frame)
        layout.addStretch()

        container.setLayout(layout)
        scroll.setWidget(container)

        return scroll

