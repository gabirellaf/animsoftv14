# CharacterWindow/ui/presets/preset_creator_panel.py

import os
from pathlib import Path
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QScrollArea, QGridLayout, QFrame,
    QLineEdit, QFileDialog, QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QPixmap, QPainter, QColor, QIcon

from preset_saving.preset_saver import PresetSaver
from ui.presets.preset_thumbnail_generator import PresetThumbnailGenerator


class PresetCreatorPanel(QWidget):
    """
    The (+) Preset Creator Panel.
    Lives INSIDE the Presets tab when the user clicks the "+" category.

    Contains:
        - A shapes pop-out bar for dragging shapes into the preset layout
        - A central preset canvas (visual layout of parts)
        - A left-side part list with naming
        - A right-side preview
        - A save panel
    """

    # Emitted when the user requests a shape to spawn in viewport for molding
    shape_requested = pyqtSignal(str)

    # Emitted when preset save requested: (preset_name, is_universal)
    save_requested = pyqtSignal(str, bool)

    # Emitted when preset is successfully saved
    preset_saved_successfully = pyqtSignal(str)  # preset_name

    # Emitted when back button is clicked
    back_clicked = pyqtSignal()

    def __init__(self, state_manager=None):
        super().__init__()

        # Track if we're editing an existing preset
        self.current_edit_preset_name = None
        self.state_manager = state_manager

        main = QVBoxLayout()
        main.setContentsMargins(6, 6, 6, 6)
        main.setSpacing(6)
        self.setLayout(main)

        # ------------------------------------------------------------
        # TITLE BAR (with back button)
        # ------------------------------------------------------------
        title_bar = QHBoxLayout()
        title_bar.setSpacing(8)

        # Back button
        back_btn = QPushButton("←")
        back_btn.setFixedSize(32, 32)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        back_btn.clicked.connect(self.back_clicked.emit)
        title_bar.addWidget(back_btn)

        # Title
        title = QLabel("Create New Preset")
        title.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        title_bar.addWidget(title)

        title_bar.addStretch()

        main.addLayout(title_bar)

        # ------------------------------------------------------------
        # TOOLBAR (Toggle for showing names)
        # ------------------------------------------------------------
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)
        toolbar.setContentsMargins(0, 5, 0, 5)

        self.show_names_toggle = QCheckBox("Show Part Names")
        self.show_names_toggle.setChecked(True)
        self.show_names_toggle.setStyleSheet("""
            QCheckBox {
                color: #aaaaaa;
                font-size: 12px;
                padding: 3px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #555;
                background-color: #2a2a2a;
            }
            QCheckBox::indicator:checked {
                background-color: #5a9fd4;
                border: 1px solid #5a9fd4;
            }
        """)
        self.show_names_toggle.stateChanged.connect(self._on_show_names_toggled)
        toolbar.addWidget(self.show_names_toggle)
        toolbar.addStretch()

        main.addLayout(toolbar)

        # ------------------------------------------------------------
        # MAIN WORK AREA
        # ------------------------------------------------------------
        work_area = QHBoxLayout()
        work_area.setSpacing(10)
        main.addLayout(work_area, stretch=1)

        # ------------------------------------------------------------
        # CENTER: PRESET CANVAS (visual arrangement)
        # ------------------------------------------------------------
        self.canvas = PresetCanvas()
        canvas_frame = QFrame()
        canvas_frame.setStyleSheet("background-color: #1E1E1E; border-radius: 6px;")
        canvas_layout = QVBoxLayout()
        canvas_layout.setContentsMargins(0, 0, 0, 0)
        canvas_frame.setLayout(canvas_layout)
        canvas_layout.addWidget(self.canvas)
        work_area.addWidget(canvas_frame, stretch=1)

        # ------------------------------------------------------------
        # BOTTOM: SAVE PRESET BUTTON
        # ------------------------------------------------------------
        self.save_preset_btn = QPushButton("Save Preset")
        self.save_preset_btn.clicked.connect(self._open_save_dialog)
        self.save_preset_btn.setStyleSheet("""
            QPushButton {
                background-color: #505050;
                border-radius: 6px;
                color: white;
                padding: 10px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #606060;
            }
        """)
        main.addWidget(self.save_preset_btn)

    # --------------------------------------------------------------------
    # LOGIC
    # --------------------------------------------------------------------

    def _on_show_names_toggled(self, state):
        """Handle toggle for showing/hiding part names."""
        show_names = (state == Qt.Checked)
        self.canvas.toggle_names(show_names)

    def load_existing_preset(self, preset_name: str, preset_data: dict):
        """
        Load an existing preset into the creator panel for editing.

        Args:
            preset_name: Name of the preset to edit
            preset_data: Preset metadata containing parts list
        """
        print(f"[PresetCreator] Loading existing preset for editing: {preset_name}")

        # A) Clear existing tiles
        self.canvas.clear_tiles()

        # B) Store preset name for later saving (overwrite mode)
        self.current_edit_preset_name = preset_name

        # Set as active preset in state
        if self.state_manager:
            self.state_manager.set_value("active_preset", preset_name)
            print(f"[PresetCreator] Set active preset to: {preset_name}")

        # C-F) Load each part entry and create tiles
        parts = preset_data.get("parts", [])

        for part in parts:
            part_name = part.get("part_name", "Unknown")
            icon_file = part.get("icon_file", "")
            preset_file = part.get("preset_file", "")

            # Build icon path
            icon_path = str(Path("presets") / preset_name / icon_file) if icon_file else None

            # Create tile (marked as saved)
            tile = PresetPartTile(
                part_name=part_name,
                preset_name=preset_name,
                icon_path=icon_path,
                preset_file=preset_file,
                saved=True
            )

            # Add tile to canvas
            self.canvas.add_tile(tile)

        print(f"[PresetCreator] Loaded {len(parts)} parts for editing")

    def start_new_preset(self):
        """Clear editor and start creating a new preset from scratch."""
        print("[PresetCreator] Starting new preset")
        self.canvas.clear_tiles()
        self.current_edit_preset_name = None

        # Set temporary preset name for immediate part saving
        temp_preset_name = "UnsavedPreset"
        if self.state_manager:
            self.state_manager.set_value("active_preset", temp_preset_name)
            print(f"[PresetCreator] Set temporary active preset: {temp_preset_name}")

    def _open_save_dialog(self):
        """Open the Save Preset modal dialog with directory selection."""
        from ui.presets.save_preset_dialog import SavePresetDialog

        # If editing existing preset, save directly without dialog
        if self.current_edit_preset_name:
            print(f"[PresetCreator] Overwriting existing preset: {self.current_edit_preset_name}")
            self.save_entire_preset(self.current_edit_preset_name)
            self.save_requested.emit(self.current_edit_preset_name, True)
            return

        # Otherwise, show dialog for new preset
        dialog = SavePresetDialog(parent=self)
        if dialog.exec_():
            preset_name, is_universal, save_path = dialog.get_values()

            # If user selected custom path, use it; otherwise use default
            if save_path:
                print(f"[PresetCreator] Saving preset to custom location: {save_path}")
                # TODO: Update save logic to use custom path
            else:
                print(f"[PresetCreator] Saving preset to default Character presets folder")

            # Call save_entire_preset with the preset name
            self.save_entire_preset(preset_name, save_path)
            # Also emit signal for any listeners
            self.save_requested.emit(preset_name, is_universal)
            # After creating new preset, set it as the current edit target
            self.current_edit_preset_name = preset_name

            # Set as active preset in state
            if self.state_manager:
                self.state_manager.set_value("active_preset", preset_name)
                print(f"[PresetCreator] Set active preset to: {preset_name}")

    # ===============================================================
    # RECEIVE A SAVED PART
    # ===============================================================

    def notify_part_saved(self, part_name: str, preset_name: str,
                          icon_file: str, preset_file: str):
        """
        Called when the context menu triggers `Save Part`.
        This adds a finalized tile into the Preset Creator Panel.

        A 'saved part' means:
            - The mesh is stored on disk (preset + mesh file)
            - The icon exists (placeholder for now)
            - Metadata is stable
        """
        tile = PresetPartTile(
            part_name=part_name,
            preset_name=preset_name,
            icon_path=icon_file,
            preset_file=preset_file,
            saved=True
        )

        self.canvas.add_tile(tile)

        print(f"[PresetCreator] Added SAVED part '{part_name}' to canvas.")

    # ===============================================================
    # RECEIVE AN UNSAVED PART (from drag or Add to Preset)
    # ===============================================================

    def add_unsaved_part(self, mesh_obj):
        """
        Called when user selects 'Add to Preset' (without saving).
        Creates a placeholder tile with no metadata until saved.
        """
        tile = PresetPartTile(
            part_name="unsaved_part",
            preset_name="",
            icon_path=None,
            preset_file=None,
            saved=False,
            mesh_object=mesh_obj
        )

        self.canvas.add_tile(tile)

        print("[PresetCreator] Added UNSAVED part to canvas (no preset data yet).")

    # ===============================================================
    # FINAL PRESET SAVE
    # ===============================================================

    def collect_preset_parts(self):
        """
        Called when the user presses the SAVE PRESET button.
        Collects all tiles and prepares metadata list for preset_io.
        """
        parts = []

        for tile in self.canvas.tiles:
            entry = {
                "part_name": tile.part_name,
                "preset_name": tile.preset_name,
                "preset_file": tile.preset_file,
                "icon_file": tile.icon_path,
                "tile_position": (tile.x(), tile.y())
            }
            parts.append(entry)

        return parts

    # ===============================================================
    # SAVE ENTIRE PRESET
    # ===============================================================

    def save_entire_preset(self, preset_name: str, custom_path=None):
        """
        Called when user clicks:
            - Save as Universal Preset
            - Save to Project Folder (later project logic)

        Collects:
            - part metadata
            - tile positions
            - preset thumbnail
        Then asks PresetSaver to write the .preset file.
        """
        # Collect metadata from tiles
        parts = self.collect_preset_parts()

        if not parts:
            print("[PresetCreator] Cannot save preset — no parts added.")
            return

        # Build preset folder
        saver = PresetSaver()

        # Save the full preset using PresetSaver
        saved_path = saver.save_full_preset(
            preset_name=preset_name,
            parts=parts,
            custom_base_path=custom_path
        )

        print(f"[PresetCreator] Full preset saved: {saved_path}")

        # Save a thumbnail icon
        self.save_preset_thumbnail(preset_name, custom_path)

        # Notify UI
        self.preset_saved_successfully.emit(preset_name)

        print("\n[PresetCreator] === PRESET SAVED SUCCESSFULLY ===\n")

    # ===============================================================
    # PRESET THUMBNAIL
    # ===============================================================

    def save_preset_thumbnail(self, preset_name: str, custom_path=None):
        """
        Generates a composite thumbnail from all preset parts
        and saves it to presets/<preset_name>/<preset_name>.png
        """
        # Collect preset data
        parts = self.collect_preset_parts()

        preset_data = {
            "preset_name": preset_name,
            "parts": parts
        }

        # Determine preset folder
        if custom_path:
            preset_folder = Path(custom_path) / preset_name
        else:
            preset_folder = Path("presets") / "custom" / preset_name

        # Generate composite thumbnail
        generator = PresetThumbnailGenerator()

        if parts:
            thumbnail_path = generator.generate_thumbnail(preset_folder, preset_data)
        else:
            thumbnail_path = generator.generate_placeholder_thumbnail(preset_folder, preset_name)

        print(f"[PresetCreator] Saved thumbnail: {thumbnail_path}")


# ------------------------------------------------------------------------------
# PRESET PART TILE (2D representation of a part)
# ------------------------------------------------------------------------------

class PresetPartTile(QWidget):
    """
    Visual representation of a preset part placed on the canvas.
    Can be dragged and resized.
    """

    def __init__(self, part_name, preset_name, icon_path,
                 preset_file, saved=True, mesh_object=None):
        super().__init__()

        self.part_name = part_name
        self.preset_name = preset_name
        self.icon_path = icon_path
        self.preset_file = preset_file
        self.saved = saved
        self.mesh_object = mesh_object  # Only used for unsaved parts
        self.show_name = True  # Toggle for name visibility

        # Start with default size (no longer fixed)
        self.resize(140, 140)
        self.setMinimumSize(60, 60)  # Prevent tiles from becoming too small

        self.setStyleSheet("""
            background-color: #303030;
            border-radius: 6px;
        """)

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(4, 4, 4, 4)
        self.setLayout(self.layout)

        # Load icon
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignCenter)
        self._update_icon()

        self.layout.addWidget(self.icon_label)

        # Name label (can be toggled)
        self.name_label = QLabel(part_name if saved else "Unsaved Part")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setStyleSheet("color: #cccccc; font-size: 11px;")
        self.layout.addWidget(self.name_label)

    def _update_icon(self):
        """Update icon to fit current tile size."""
        icon_size = min(self.width() - 20, self.height() - 30)  # Leave room for name
        icon_size = max(40, icon_size)  # Minimum icon size

        if self.icon_path:
            pix = QPixmap(self.icon_path)
            self.icon_label.setPixmap(pix.scaled(icon_size, icon_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            # Placeholder
            placeholder = QPixmap(icon_size, icon_size)
            placeholder.fill(QColor(80, 80, 80))
            self.icon_label.setPixmap(placeholder)

    def resizeEvent(self, event):
        """Update icon when tile is resized."""
        super().resizeEvent(event)
        self._update_icon()

    def set_name_visible(self, visible):
        """Toggle name label visibility."""
        self.show_name = visible
        self.name_label.setVisible(visible)


# ------------------------------------------------------------------------------
# PRESET CANVAS (CENTER PANEL)
# ------------------------------------------------------------------------------

class PresetCanvas(QWidget):
    """
    The central preset canvas where users place representations of parts.
    Features Canva-style snapping grid with visual guides.
    Allows drag-and-drop part placement with auto-snap to grid lines.
    """

    def __init__(self):
        super().__init__()
        self.setMinimumSize(350, 350)
        self.parts = []  # will store visual placeholder positions
        self.tiles = []  # will store PresetPartTile widgets

        # Snapping settings
        self.grid_spacing = 20  # pixels between grid lines
        self.snap_threshold = 10  # pixels to trigger snap
        self.show_guides = True

        # Active dragging state
        self.dragging_tile = None
        self.drag_start_pos = None
        self.snap_guides = []  # Active snap guide lines

        # Resize state
        self.resizing_tile = None
        self.resize_start_pos = None
        self.resize_start_size = None
        self.resize_handle_size = 10  # Size of corner resize handles

        # Selected tile for deletion
        self.selected_tile = None

        # Name visibility toggle
        self.show_names = True

        # Enable keyboard events
        self.setFocusPolicy(Qt.StrongFocus)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(25, 25, 25))

        w, h = self.width(), self.height()

        # Draw grid (subtle)
        if self.show_guides:
            painter.setPen(QColor(40, 40, 40))
            # Vertical lines
            for x in range(0, w, self.grid_spacing):
                painter.drawLine(x, 0, x, h)
            # Horizontal lines
            for y in range(0, h, self.grid_spacing):
                painter.drawLine(0, y, w, y)

        # Draw center alignment cross (more prominent)
        painter.setPen(QColor(70, 70, 70))
        painter.drawLine(w // 2, 0, w // 2, h)
        painter.drawLine(0, h // 2, w, h // 2)

        # Draw active snap guides (bright when dragging)
        if self.snap_guides:
            painter.setPen(QColor(100, 150, 255))  # Blue guides
            for guide in self.snap_guides:
                if guide['type'] == 'vertical':
                    painter.drawLine(guide['pos'], 0, guide['pos'], h)
                elif guide['type'] == 'horizontal':
                    painter.drawLine(0, guide['pos'], w, guide['pos'])

    def add_tile(self, tile):
        """Places a tile in the center of the canvas with snap."""
        tile.setParent(self)

        # Center position
        center_x = self.width() // 2 - tile.width() // 2
        center_y = self.height() // 2 - tile.height() // 2

        # Snap to nearest grid
        snapped_x = self._snap_to_grid(center_x)
        snapped_y = self._snap_to_grid(center_y)

        tile.move(snapped_x, snapped_y)
        tile.show()
        self.tiles.append(tile)

        # Enable mouse tracking for dragging
        tile.setMouseTracking(True)
        tile.installEventFilter(self)

    def clear_tiles(self):
        """Remove all tiles from the canvas."""
        for tile in self.tiles:
            tile.setParent(None)
            tile.deleteLater()
        self.tiles.clear()
        self.update()

    def _snap_to_grid(self, value):
        """Snap a coordinate to the nearest grid line."""
        return round(value / self.grid_spacing) * self.grid_spacing

    def _is_near_resize_corner(self, tile, pos):
        """Check if position is near bottom-right corner for resizing."""
        tile_rect = tile.geometry()
        # Check if near bottom-right corner
        br_x = tile_rect.right()
        br_y = tile_rect.bottom()

        dist_x = abs(pos.x() - br_x)
        dist_y = abs(pos.y() - br_y)

        return dist_x < self.resize_handle_size and dist_y < self.resize_handle_size

    def toggle_names(self, show):
        """Toggle visibility of all tile names."""
        self.show_names = show
        for tile in self.tiles:
            tile.set_name_visible(show)

    def delete_selected_tile(self):
        """Delete the currently selected tile."""
        if self.selected_tile and self.selected_tile in self.tiles:
            self.tiles.remove(self.selected_tile)
            self.selected_tile.setParent(None)
            self.selected_tile.deleteLater()
            self.selected_tile = None
            self.update()
            print("[PresetCanvas] Deleted selected tile")

    def keyPressEvent(self, event):
        """Handle keyboard events."""
        if event.key() in (Qt.Key_Delete, Qt.Key_Backspace):
            self.delete_selected_tile()
        else:
            super().keyPressEvent(event)

    def _check_snap_guides(self, tile, pos):
        """Check if tile is near snap lines and show visual guides."""
        self.snap_guides = []

        w, h = self.width(), self.height()
        tile_center_x = pos.x() + tile.width() // 2
        tile_center_y = pos.y() + tile.height() // 2

        # Check snap to center vertical
        if abs(tile_center_x - w // 2) < self.snap_threshold:
            self.snap_guides.append({'type': 'vertical', 'pos': w // 2})

        # Check snap to center horizontal
        if abs(tile_center_y - h // 2) < self.snap_threshold:
            self.snap_guides.append({'type': 'horizontal', 'pos': h // 2})

        self.update()

    def eventFilter(self, obj, event):
        """Handle dragging and resizing of tiles."""
        if obj in self.tiles:
            if event.type() == event.MouseButtonPress:
                if event.button() == Qt.LeftButton:
                    # Select tile
                    self.selected_tile = obj

                    # Check if clicking on resize handle (bottom-right corner)
                    global_pos = obj.mapToParent(event.pos())
                    if self._is_near_resize_corner(obj, global_pos):
                        # Start resizing
                        self.resizing_tile = obj
                        self.resize_start_pos = global_pos
                        self.resize_start_size = obj.size()
                        print("[PresetCanvas] Started resizing tile")
                        return True
                    else:
                        # Start dragging
                        self.dragging_tile = obj
                        self.drag_start_pos = event.pos()
                        return True

            elif event.type() == event.MouseMove:
                # Handle resizing
                if self.resizing_tile == obj and self.resize_start_pos:
                    current_pos = obj.mapToParent(event.pos())
                    delta = current_pos - self.resize_start_pos

                    # Calculate new size
                    new_width = max(60, self.resize_start_size.width() + delta.x())
                    new_height = max(60, self.resize_start_size.height() + delta.y())

                    obj.resize(int(new_width), int(new_height))
                    return True

                # Handle dragging
                elif self.dragging_tile == obj and self.drag_start_pos:
                    # Calculate new position
                    delta = event.pos() - self.drag_start_pos
                    new_pos = obj.pos() + delta

                    # Check for snap guides
                    self._check_snap_guides(obj, new_pos)

                    # Apply snap if near guides
                    if self.snap_guides:
                        for guide in self.snap_guides:
                            if guide['type'] == 'vertical':
                                new_pos.setX(guide['pos'] - obj.width() // 2)
                            elif guide['type'] == 'horizontal':
                                new_pos.setY(guide['pos'] - obj.height() // 2)

                    obj.move(new_pos)
                    return True

            elif event.type() == event.MouseButtonRelease:
                if event.button() == Qt.LeftButton:
                    # Finish resizing
                    if self.resizing_tile == obj:
                        self.resizing_tile = None
                        self.resize_start_pos = None
                        self.resize_start_size = None
                        print("[PresetCanvas] Finished resizing tile")
                        return True

                    # Finish dragging
                    elif self.dragging_tile == obj:
                        # Final snap to grid
                        snapped_x = self._snap_to_grid(obj.x())
                        snapped_y = self._snap_to_grid(obj.y())
                        obj.move(snapped_x, snapped_y)

                        self.dragging_tile = None
                        self.drag_start_pos = None
                        self.snap_guides = []
                        self.update()
                        return True

        return super().eventFilter(obj, event)

