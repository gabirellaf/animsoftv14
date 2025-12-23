class SelectionManager:
    """
    Handles selection state for objects in the Character Window.

    Responsibilities:
        - Track which object(s) are selected (supports multi-selection)
        - Update selection
        - Clear selection
        - Notify other systems via EventBus
    """

    def __init__(self, event_bus):
        self.event_bus = event_bus
        self.selected_ids = set()  # Support multiple selections

    # ------------------------------------------------------------------
    def select(self, obj_id, add_to_selection=False):
        """
        Select an object by its ID.

        Args:
            obj_id: The object ID to select
            add_to_selection: If True, add to existing selection (Shift+click behavior)
                            If False, replace existing selection
        """
        if add_to_selection:
            # Toggle selection for this object
            if obj_id in self.selected_ids:
                self.selected_ids.discard(obj_id)
                print(f"[Selection] Deselected object: {obj_id}")
            else:
                self.selected_ids.add(obj_id)
                print(f"[Selection] Added to selection: {obj_id}")
        else:
            # Replace selection
            if obj_id in self.selected_ids and len(self.selected_ids) == 1:
                return  # Already the only selected object

            old_ids = self.selected_ids.copy()
            self.selected_ids = {obj_id}
            print(f"[Selection] Selected object: {obj_id}")

        # Fire events
        if self.event_bus:
            self.event_bus.publish("selection_changed", {
                "selected_ids": self.selected_ids.copy()
            })

    # ------------------------------------------------------------------
    def clear(self):
        """Clear the current selection."""
        if not self.selected_ids:
            return

        old_ids = self.selected_ids.copy()
        self.selected_ids = set()

        print(f"[Selection] Cleared selection")

        if self.event_bus:
            self.event_bus.publish("selection_changed", {
                "selected_ids": set()
            })

    # ------------------------------------------------------------------
    def get_selected(self):
        """
        Return ID of currently selected object.
        For backwards compatibility, returns single ID or None.
        """
        if self.selected_ids:
            return next(iter(self.selected_ids))
        return None

    # ------------------------------------------------------------------
    def get_all_selected(self):
        """Return set of all selected object IDs."""
        return self.selected_ids.copy()

    # ------------------------------------------------------------------
    def is_selected(self, obj_id):
        """Check if a specific object is selected."""
        return obj_id in self.selected_ids

    # ------------------------------------------------------------------
    def delete_selection(self):
        """
        Delete all selected objects.
        Returns the set of deleted IDs for processing by ObjectManager.
        """
        if not self.selected_ids:
            print("[Selection] No selection to delete.")
            return set()

        deleted_ids = self.selected_ids.copy()
        self.selected_ids = set()

        # Notify everything
        if self.event_bus:
            self.event_bus.publish("selection_deleted", deleted_ids)
            self.event_bus.publish("selection_changed", {
                "selected_ids": set()
            })

        print(f"[Selection] Deleted selection: {deleted_ids}")
        return deleted_ids

    # ------------------------------------------------------------------
    def select_all(self, all_ids):
        """Select all objects given a list/set of IDs."""
        self.selected_ids = set(all_ids)

        if self.event_bus:
            self.event_bus.publish("selection_changed", {
                "selected_ids": self.selected_ids.copy()
            })

        print(f"[Selection] Selected all: {len(self.selected_ids)} objects")
