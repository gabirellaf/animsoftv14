# ui/presets/presets_panel.py
# Main orchestrator for preset browsing with shopping-site UX pattern

import json
from pathlib import Path

from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtCore import Qt

from ui.presets.preset_dropdown import PresetCategoryDropdown
from ui.presets.preset_previews.preset_preview_grid import PresetPreviewGrid
from ui.presets.preset_previews.custom_preview_grid import CustomPreviewGrid
from ui.presets.preset_cards.preset_card_panel import PresetCardPanel
from ui.presets.preset_creator_panel import PresetCreatorPanel


class PresetsPanel(QWidget):
    """
    RIGHT PANEL — Preset browser with shopping-site UX pattern.

    Workflow:
    1. Category dropdown at top (always visible)
    2. Preview grid shows thumbnails for selected category
    3. Clicking thumbnail → opens preset card (replaces grid)
    4. Back arrow on card → returns to preview grid
    5. "Custom (+)" category → shows preset creator panel instead

    Components:
    - PresetCategoryDropdown: modular dropdown
    - PresetPreviewGrid: thumbnail grid
    - PresetCardPanel: expanded card view
    - PresetCreatorPanel: for creating new presets
    """

    def __init__(self, parent=None, event_bus=None, spawn_callback=None, left_panel=None, state_manager=None, base_path=None):
        super().__init__(parent)

        self.event_bus = event_bus
        self.spawn_callback = spawn_callback
        self.left_panel = left_panel
        self.state_manager = state_manager
        self.base_path = base_path
        # Use absolute path if base_path is provided, otherwise use relative path
        self.presets_path = base_path / "presets" if base_path else Path("presets")
        print(f"[PresetsPanel] Using presets path: {self.presets_path}")

        # Track current view state
        self.current_category_identifier = "bipedal"  # Start with bipedal
        self.current_view = None  # PresetPreviewGrid, PresetCardPanel, or PresetCreatorPanel

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(8)
        self.setLayout(main_layout)

        # ===============================================================
        # CATEGORY DROPDOWN (always visible at top)
        # ===============================================================
        self.dropdown = PresetCategoryDropdown()
        self.dropdown.category_changed.connect(self._on_category_changed)
        main_layout.addWidget(self.dropdown)

        # ===============================================================
        # DYNAMIC CONTENT AREA (shows grid, card, or creator)
        # ===============================================================
        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addLayout(self.content_layout, stretch=1)

        # ===============================================================
        # PRESET CREATOR PANEL (for Custom (+) category)
        # ===============================================================
        self.creator_panel = PresetCreatorPanel(state_manager=state_manager)
        self.creator_panel.shape_requested.connect(self._spawn_shape_from_creator)
        self.creator_panel.save_requested.connect(self._save_preset_requested)
        self.creator_panel.preset_saved_successfully.connect(self._on_preset_saved)

        # Load initial category (bipedal)
        self._load_preview_grid("Biped", "bipedal")

    # ===============================================================
    # CATEGORY CHANGE HANDLER
    # ===============================================================

    def _on_category_changed(self, display_name: str, identifier: str):
        """
        Handle category dropdown selection.
        Shows preview grid for all categories (including Custom).
        """
        print(f"[PresetsPanel] Category changed: {display_name} ({identifier})")

        self.current_category_identifier = identifier

        # Clear current view
        self._clear_content()

        # Show preview grid for this category (Custom now has special grid with button)
        self._load_preview_grid(display_name, identifier)

    # ===============================================================
    # PREVIEW GRID (initial view for each category)
    # ===============================================================

    def _load_preview_grid(self, display_name: str, identifier: str):
        """Load and display the preview grid for a category."""
        print(f"[PresetsPanel] Loading preview grid for: {identifier}")
        category_folder = self.presets_path / identifier

        # Ensure folder exists
        if not category_folder.exists():
            category_folder.mkdir(parents=True, exist_ok=True)

        # Create appropriate preview grid
        if identifier == "custom":
            # Custom category uses special grid with "Create New Preset" button
            print(f"[PresetsPanel] Creating CustomPreviewGrid for custom category")
            grid = CustomPreviewGrid(
                category_name=identifier,
                category_folder=category_folder
            )
            # Connect both preview clicks and create new button
            print(f"[PresetsPanel] Connecting custom grid signals")
            grid.preview_clicked.connect(self._open_preset_card)
            grid.create_new_clicked.connect(self._open_creator_as_card)
            grid.rename_requested.connect(self._rename_preset)
            grid.resize_requested.connect(self._resize_preset)
        else:
            # Regular categories use standard preview grid
            print(f"[PresetsPanel] Creating PresetPreviewGrid for regular category")
            grid = PresetPreviewGrid(
                category_name=identifier,
                category_folder=category_folder
            )
            # Connect click signal
            print(f"[PresetsPanel] Connecting grid preview_clicked signal")
            grid.preview_clicked.connect(self._open_preset_card)
            grid.rename_requested.connect(self._rename_preset)
            grid.resize_requested.connect(self._resize_preset)

        # Show grid
        self.current_view = grid
        self.content_layout.addWidget(grid)
        print(f"[PresetsPanel] Preview grid added to content layout")

        # Update left panel (show placeholder for preset browsing)
        if self.left_panel:
            self.left_panel.show_placeholder_view()

    # ===============================================================
    # PRESET CARD (expanded view when thumbnail clicked)
    # ===============================================================

    def _open_preset_card(self, category_name: str, preset_name: str):
        """
        Replace preview grid with preset card (shopping-site pattern).
        """
        print(f"[PresetsPanel] Opening preset card: {preset_name} from {category_name}")

        # The folder name might include .preset extension (legacy)
        # The actual preset file is always <name>.preset

        # Get base name without extension
        if preset_name.endswith(".preset"):
            base_name = preset_name[:-7]  # Remove .preset
        else:
            base_name = preset_name

        # Load preset data - ensure we use absolute paths
        preset_folder = self.presets_path / category_name / preset_name
        preset_file = preset_folder / f"{base_name}.preset"

        # Resolve to absolute path to ensure it works regardless of CWD
        preset_file_abs = preset_file.resolve()

        print(f"[PresetsPanel] Looking for preset file: {preset_file_abs}")

        if not preset_file_abs.exists():
            print(f"[PresetsPanel] ERROR: Preset file not found: {preset_file_abs}")
            print(f"[PresetsPanel] This preset may not have been fully saved.")
            print(f"[PresetsPanel] presets_path: {self.presets_path}")
            print(f"[PresetsPanel] preset_folder: {preset_folder}")
            return

        try:
            with open(preset_file_abs, "r") as f:
                preset_data = json.load(f)
        except Exception as e:
            print(f"[PresetsPanel] ERROR: Failed to load preset: {e}")
            import traceback
            traceback.print_exc()
            return

        # Clear current view
        self._clear_content()

        # Create card panel with absolute preset folder path
        card = PresetCardPanel(
            category_name=category_name,
            preset_name=preset_name,
            preset_data=preset_data,
            preset_folder=preset_folder.resolve()
        )

        print(f"[PresetsPanel] Created preset card for: {preset_name}")

        # Connect signals
        card.back_clicked.connect(lambda: self._return_to_grid(category_name))
        card.part_clicked.connect(self._load_preset_part)
        card.add_preset_clicked.connect(self._load_full_preset)
        card.edit_clicked.connect(self._edit_preset)
        card.delete_clicked.connect(lambda preset_name: self._delete_preset(preset_name, category_name))

        # Show card
        self.current_view = card
        self.content_layout.addWidget(card)

    def _return_to_grid(self, category_name: str):
        """Return from card view to preview grid (back arrow)."""
        print(f"[PresetsPanel] Returning to grid for: {category_name}")

        # Restore the preview grid for current category
        self._clear_content()

        # Find the display name for this category
        display_name = category_name.capitalize()
        self._load_preview_grid(display_name, category_name)

    # ===============================================================
    # PRESET CREATOR PANEL (for Custom category)
    # ===============================================================

    def _open_creator_as_card(self):
        """
        Open the preset creator panel as a card view (like preset cards).
        User can create new presets and save them to Custom category.
        """
        print("[PresetsPanel] Opening preset creator as card")

        # Clear current view
        self._clear_content()

        # Show creator panel
        self.current_view = self.creator_panel
        self.content_layout.addWidget(self.creator_panel)

        # Start fresh (new preset mode, not editing)
        self.creator_panel.start_new_preset()

        # Connect back button to return to Custom category grid
        try:
            self.creator_panel.back_clicked.disconnect()
        except:
            pass  # No connections yet
        self.creator_panel.back_clicked.connect(lambda: self._return_to_grid("custom"))

        # Update left panel (show primitives/sculpt tabs)
        if self.left_panel:
            self.left_panel.show_tabbed_view()

    def _show_creator_panel(self):
        """Show the preset creator panel for Custom category (legacy method)."""
        print("[PresetsPanel] Showing preset creator panel")

        self.current_view = self.creator_panel
        self.content_layout.addWidget(self.creator_panel)

        # Update left panel (show primitives/sculpt tabs)
        if self.left_panel:
            self.left_panel.show_tabbed_view()

    # ===============================================================
    # PRESET LOADING (parts and full presets)
    # ===============================================================

    def _load_preset_part(self, preset_name: str, part_entry: dict):
        """Load a single part into viewport."""
        print(f"[PresetsPanel] Loading part: {part_entry.get('part_name')} from {preset_name}")

        if self.spawn_callback:
            # Spawn single part
            self.spawn_callback([part_entry])

    def _load_full_preset(self, preset_name: str, preset_data: dict):
        """Load all parts of a preset into viewport."""
        parts = preset_data.get("parts", [])
        print(f"[PresetsPanel] Loading full preset: {preset_name} ({len(parts)} parts)")

        if self.spawn_callback:
            # Spawn all parts
            self.spawn_callback(parts)

    def _edit_preset(self, preset_name: str, preset_data: dict):
        """Open preset in creator panel for editing."""
        print(f"[PresetsPanel] Edit preset: {preset_name}")

        # Clear current view
        self._clear_content()

        # Show creator panel
        self.current_view = self.creator_panel
        self.content_layout.addWidget(self.creator_panel)

        # Load existing preset into creator
        self.creator_panel.load_existing_preset(preset_name, preset_data)

        # Connect back button to return to custom category grid
        try:
            self.creator_panel.back_clicked.disconnect()
        except:
            pass
        self.creator_panel.back_clicked.connect(lambda: self._return_to_grid("custom"))

        # Update left panel (show primitives/sculpt tabs)
        if self.left_panel:
            self.left_panel.show_tabbed_view()

    # ===============================================================
    # PRESET CREATOR CALLBACKS
    # ===============================================================

    def _spawn_shape_from_creator(self, shape_name):
        """Route shape spawn request from creator panel to grid widget."""
        if callable(self.spawn_callback):
            print(f"[PresetsPanel] Spawning shape from creator: {shape_name}")
            # This needs to be routed differently - spawn_callback expects part data
            # For now, create a simple part entry
            self.spawn_callback([{"type": shape_name}])

    def _save_preset_requested(self, preset_name, is_universal):
        """Handle save request from creator panel."""
        print(f"[PresetsPanel] Save preset requested: {preset_name} (universal={is_universal})")
        # The creator panel already handles saving via save_entire_preset

    def _on_preset_saved(self, preset_name):
        """Handle successful preset save - return to custom grid."""
        print(f"[PresetsPanel] Preset saved successfully: {preset_name}")
        print("[PresetsPanel] Returning to custom presets grid")

        # Return to custom category grid to show the newly saved preset
        self._return_to_grid("custom")

    def _delete_preset(self, preset_name, category_name):
        """Delete a preset and its folder."""
        import shutil

        print(f"[PresetsPanel] Delete preset requested: {preset_name} from {category_name}")

        # Only allow deleting from custom category
        if category_name != "custom":
            print(f"[PresetsPanel] ERROR: Cannot delete preset from {category_name} category")
            return

        # Get preset folder path
        preset_folder = self.presets_path / category_name / preset_name

        if not preset_folder.exists():
            print(f"[PresetsPanel] ERROR: Preset folder not found: {preset_folder}")
            return

        try:
            # Delete the entire preset folder
            shutil.rmtree(preset_folder)
            print(f"[PresetsPanel] Deleted preset folder: {preset_folder}")

            # Return to custom category grid
            self._return_to_grid("custom")

        except Exception as e:
            print(f"[PresetsPanel] ERROR: Failed to delete preset: {e}")

    def _rename_preset(self, category_name: str, preset_name: str):
        """Rename a preset."""
        from PyQt5.QtWidgets import QInputDialog
        import shutil

        print(f"[PresetsPanel] Rename preset: {preset_name} from {category_name}")

        # Only allow renaming custom presets
        if category_name != "custom":
            print(f"[PresetsPanel] ERROR: Can only rename custom presets")
            return

        # Get preset folder path
        preset_folder = self.presets_path / category_name / preset_name

        if not preset_folder.exists():
            print(f"[PresetsPanel] ERROR: Preset folder not found: {preset_folder}")
            return

        # Get base name without extension
        if preset_name.endswith(".preset"):
            base_name = preset_name[:-7]
        else:
            base_name = preset_name

        # Show input dialog
        new_name, ok = QInputDialog.getText(
            self,
            "Rename Preset",
            "Enter new name:",
            text=base_name
        )

        if not ok or not new_name or new_name == base_name:
            print(f"[PresetsPanel] Rename cancelled")
            return

        # Create new folder name
        new_folder_name = f"{new_name}.preset"
        new_preset_folder = self.presets_path / category_name / new_folder_name

        if new_preset_folder.exists():
            print(f"[PresetsPanel] ERROR: Preset with that name already exists")
            return

        try:
            # Rename the folder
            shutil.move(str(preset_folder), str(new_preset_folder))
            print(f"[PresetsPanel] Renamed folder: {preset_folder} -> {new_preset_folder}")

            # Rename files inside the folder
            old_preset_file = new_preset_folder / f"{base_name}.preset"
            new_preset_file = new_preset_folder / f"{new_name}.preset"

            old_png_file = new_preset_folder / f"{base_name}.png"
            new_png_file = new_preset_folder / f"{new_name}.png"

            if old_preset_file.exists():
                shutil.move(str(old_preset_file), str(new_preset_file))
                print(f"[PresetsPanel] Renamed preset file: {old_preset_file} -> {new_preset_file}")

                # Update preset_name in the JSON file
                with open(new_preset_file, "r") as f:
                    preset_data = json.load(f)
                preset_data["preset_name"] = new_name
                with open(new_preset_file, "w") as f:
                    json.dump(preset_data, f, indent=2)
                print(f"[PresetsPanel] Updated preset_name in JSON")

            if old_png_file.exists():
                shutil.move(str(old_png_file), str(new_png_file))
                print(f"[PresetsPanel] Renamed thumbnail: {old_png_file} -> {new_png_file}")

            # Refresh the grid
            self._return_to_grid(category_name)

        except Exception as e:
            print(f"[PresetsPanel] ERROR: Failed to rename preset: {e}")

    def _resize_preset(self, category_name: str, preset_name: str):
        """Resize preset thumbnail (placeholder for now)."""
        from PyQt5.QtWidgets import QInputDialog

        print(f"[PresetsPanel] Resize preset: {preset_name} from {category_name}")

        # Show input dialog for new size
        size, ok = QInputDialog.getInt(
            self,
            "Resize Preset Thumbnail",
            "Enter new thumbnail size (pixels):",
            value=140,
            min=80,
            max=300,
            step=10
        )

        if not ok:
            print(f"[PresetsPanel] Resize cancelled")
            return

        print(f"[PresetsPanel] Resize to {size}x{size} - Feature coming soon!")
        # TODO: Implement actual resize functionality
        # This would involve:
        # 1. Loading the thumbnail image
        # 2. Resizing it to the new dimensions
        # 3. Saving it back
        # 4. Potentially updating the preview widget's size

    # ===============================================================
    # UTILITY
    # ===============================================================

    def _clear_content(self):
        """Remove current view from content area."""
        if self.current_view:
            self.content_layout.removeWidget(self.current_view)
            self.current_view.setParent(None)
            self.current_view = None
