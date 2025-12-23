from PyQt5.QtWidgets import QWidget, QVBoxLayout, QCheckBox
from PyQt5.QtCore import Qt
from .simple_grid_widget import SimpleGridWidget
from ui.coordinate_display import CoordinateDisplay
from .camera_controls_overlay import CameraControlsOverlay

class ModelingViewport(QWidget):
    def __init__(self, event_bus, state_manager, input_router):
        super().__init__()

        self.event_bus = event_bus
        self.state_manager = state_manager
        self.input_router = input_router
        self.coord_display_enabled = False  # Track if coordinate display toggle is on

        layout = QVBoxLayout()
        layout.setContentsMargins(0,0,0,0)

        self.grid = SimpleGridWidget(state_manager=state_manager)
        layout.addWidget(self.grid)

        # Add coordinate display overlay at bottom-right
        self.coord_display = CoordinateDisplay(self.grid)
        self.coord_display.transform_changed.connect(self._on_transform_changed)

        # Add gizmo toggle in bottom-left
        self.gizmo_toggle = QCheckBox("Gizmo", self.grid)
        self.gizmo_toggle.setChecked(True)
        self.gizmo_toggle.setStyleSheet("""
            QCheckBox {
                background-color: rgba(30, 30, 30, 180);
                color: white;
                padding: 5px 10px;
                border-radius: 4px;
                font-size: 12px;
                spacing: 8px;
            }
            QCheckBox:hover {
                background-color: rgba(40, 40, 40, 200);
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #555;
                background-color: #2a2a2a;
            }
            QCheckBox::indicator:checked {
                background-color: #5a9fd4;
                border: 1px solid #5a9fd4;
            }
        """)
        self.gizmo_toggle.stateChanged.connect(self._on_gizmo_toggle)
        self.gizmo_toggle.move(10, self.grid.height() - 150)  # Above camera controls
        self.gizmo_toggle.show()

        # Add camera controls overlay at bottom-left
        self.camera_controls = CameraControlsOverlay(
            self.grid,
            objects_ref=self.grid.objects,
            state_manager=state_manager,
            main_grid=self.grid  # Pass main grid for direct object list sharing
        )
        self.camera_controls.camera_view_changed.connect(self.set_camera_view)
        self.camera_controls.move(10, self.grid.height() - 120)  # Bottom-left
        self.camera_controls.show()

        self.setLayout(layout)

        # Subscribe to selection changes to update coordinate display
        if event_bus:
            event_bus.subscribe("selection_changed", self._on_selection_changed)

    def _on_selection_changed(self, selected_ids):
        """Update coordinate display when selection changes."""
        # Always update and show coordinates when something is selected
        if selected_ids and len(selected_ids) > 0:
            # Get the first selected object
            obj_id = list(selected_ids)[0] if isinstance(selected_ids, set) else selected_ids[0]
            # Find the object in grid
            for obj in self.grid.objects:
                if obj.id == obj_id:
                    # Update coordinates and show the display
                    self.coord_display.set_transform(
                        obj.position,
                        obj.rotation,
                        obj.scale
                    )
                    # Ensure it's visible
                    self.coord_display.show()
                    return
        # Clear and hide coordinates if nothing is selected
        self.coord_display.clear()

        # Update mini viewports when selection changes (indicates scene change)
        self._update_mini_viewports()

    def _on_transform_changed(self, transform):
        """Update object transform when manually changed."""
        # Get currently selected object
        selected_id = self.grid.selection_manager.get_selected()
        if selected_id:
            for obj in self.grid.objects:
                if obj.id == selected_id:
                    obj.position[0] = transform['position'][0]
                    obj.position[1] = transform['position'][1]
                    obj.position[2] = transform['position'][2]

                    obj.rotation[0] = transform['rotation'][0]
                    obj.rotation[1] = transform['rotation'][1]
                    obj.rotation[2] = transform['rotation'][2]

                    obj.scale[0] = transform['scale'][0]
                    obj.scale[1] = transform['scale'][1]
                    obj.scale[2] = transform['scale'][2]

                    self.grid.update()
                    break

    def resizeEvent(self, event):
        """Position the coordinate display at bottom-right and overlays at bottom-left."""
        super().resizeEvent(event)
        if hasattr(self, 'coord_display'):
            coord_width = self.coord_display.sizeHint().width()
            coord_height = self.coord_display.sizeHint().height()
            x = self.grid.width() - coord_width - 10
            y = self.grid.height() - coord_height - 10
            self.coord_display.move(x, y)
            self.coord_display.raise_()

        if hasattr(self, 'camera_controls'):
            # Position camera controls at bottom-left
            self.camera_controls.move(10, self.grid.height() - 120)
            self.camera_controls.raise_()

        if hasattr(self, 'gizmo_toggle'):
            # Position gizmo toggle above camera controls (120px for camera + 10px gap + 20px extra)
            self.gizmo_toggle.move(10, self.grid.height() - 150)
            self.gizmo_toggle.raise_()

    def set_input_router(self, router):
        """Allows CharacterWindow to assign the input router after init."""
        self.input_router = router

    def toggle_coordinate_display(self, show):
        """Toggle visibility of coordinate display."""
        self.coord_display_enabled = show

        if show:
            # Check if there's a selected object
            selected_id = self.grid.selection_manager.get_selected()
            if selected_id:
                for obj in self.grid.objects:
                    if obj.id == selected_id:
                        self.coord_display.set_transform(
                            obj.position,
                            obj.rotation,
                            obj.scale
                        )
                        return
            # If no selection, don't show coordinates
            self.coord_display.hide()
        else:
            self.coord_display.hide()

    def set_camera_view(self, view_name):
        """Set camera to a predefined view (front, left, right, top)."""
        print(f"[ModelingViewport] Setting camera view to: {view_name}")
        self.grid.set_camera_view(view_name)

    def _on_gizmo_toggle(self, state):
        """Handle gizmo toggle checkbox."""
        self.grid.gizmo_enabled = (state == Qt.Checked)
        self.grid.update()

    def _update_mini_viewports(self):
        """Update mini viewports with current objects."""
        if hasattr(self, 'camera_controls'):
            self.camera_controls.update_objects(self.grid.objects)
