# grid_widget_context_hooks.py
# Connects right-click behavior in GridWidget to the Object Actions Menu
# and handles save/add/delete actions for mesh objects.

from PyQt5.QtCore import QPoint
from PyQt5.QtWidgets import QApplication

from ui.context_menus.object_context_menu import ObjectContextMenu
from preset_saving.preset_saver import PresetSaver


class GridWidgetContextHooks:
    """
    Injected into GridWidget to handle:
        - Right-click context menu
        - Save Part...
        - Add to Preset Creator
        - Delete object

    This class keeps GridWidget clean and modular.
    """

    def __init__(self, grid_widget, preset_creator_panel=None):
        self.grid = grid_widget
        self.preset_creator = preset_creator_panel
        self.preset_saver = PresetSaver()

    # ----------------------------------------------------------------------
    # RIGHT CLICK HOOK
    # ----------------------------------------------------------------------

    def handle_right_click(self, event):
        """
        Called by GridWidget when a right-click occurs.
        Determines which object is selected and opens the context menu.
        """

        # Determine object under cursor
        obj_id = self.grid.raycaster.pick(event.x(), event.y(), self.grid.object_manager.objects)
        if obj_id is None:
            return  # Right-clicked empty space

        obj = self.grid.object_manager.get(obj_id)

        # Build context menu
        menu = ObjectContextMenu(obj=obj)
        menu.save_part_requested.connect(lambda data: self._save_part(data))
        menu.delete_requested.connect(lambda: self._delete_object(obj_id))

        # Show at cursor position
        global_pos = self.grid.mapToGlobal(QPoint(event.x(), event.y()))
        menu.exec_(global_pos)

    # ----------------------------------------------------------------------
    # SAVE PART
    # ----------------------------------------------------------------------

    def _save_part(self, data):
        """
        Saves a standalone .mesh file with all transform data baked in.
        Data contains: mesh, default_position, default_rotation, default_scale, color, part_name
        """

        try:
            result = self.preset_saver.save_standalone_part(part_data=data)
            print(f"[ContextHooks] Saved standalone part: {data['part_name']}")
            print(f"[ContextHooks]   Mesh: {result['mesh_file']}")
            print(f"[ContextHooks]   Thumbnail: {result['thumbnail_file']}")
        except Exception as e:
            print(f"[ContextHooks] Error saving part: {e}")
            import traceback
            traceback.print_exc()

    # ----------------------------------------------------------------------
    # DELETE OBJECT
    # ----------------------------------------------------------------------

    def _delete_object(self, obj_id):
        """Delete object from the viewport."""
        self.grid.object_manager.delete_objects([obj_id])
        self.grid.selection_manager.clear()
        self.grid.update()
        print(f"[ContextHooks] Deleted object {obj_id}")

