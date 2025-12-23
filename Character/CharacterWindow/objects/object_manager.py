import traceback

class ObjectManager:
    """
    Stores and manages all MeshObject instances in the scene.
    Responsible for:
        - add_object()
        - remove_object()
        - draw_all()
        - initialize GL resources for each object
        - tracking objects by ID
        - future: selection, ray picking, grouping, etc.
    """

    def __init__(self):
        # id → MeshObject
        self.objects = {}

        print("[ObjectManager] Initialized (empty).")

    # ----------------------------------------------------------------------
    def add_object(self, obj, ctx=None):
        """
        Add a MeshObject to the scene.
        Automatically initializes GL resources if ctx is provided.
        """
        try:
            if obj.id in self.objects:
                print(f"[ObjectManager:WARN] Object {obj.id} already exists.")
                return

            self.objects[obj.id] = obj

            print(f"[ObjectManager] Added '{obj.name}' (id={obj.id}).")

            # Initialize OpenGL buffers if possible
            if ctx is not None:
                obj.initialize_gl(ctx)

        except Exception as e:
            print(f"[ObjectManager:ERROR] Failed to add object {obj}: {e}")
            traceback.print_exc()

    # ----------------------------------------------------------------------
    def remove_object(self, obj_id):
        """Remove a MeshObject by its ID."""
        try:
            if obj_id not in self.objects:
                print(f"[ObjectManager:WARN] Tried to remove missing object id={obj_id}")
                return

            removed = self.objects.pop(obj_id)
            print(f"[ObjectManager] Removed '{removed.name}' (id={obj_id}).")

        except Exception as e:
            print(f"[ObjectManager:ERROR] Failed to remove object: {e}")
            traceback.print_exc()

    # ----------------------------------------------------------------------
    def get(self, obj_id):
        """Return object by id or None if missing."""
        return self.objects.get(obj_id, None)

    # ----------------------------------------------------------------------
    def draw_all(self, proj, view):
        """Draw all mesh objects in the scene."""
        try:
            for obj_id, obj in self.objects.items():
                obj.draw(proj, view)

        except Exception as e:
            print(f"[ObjectManager:ERROR] draw_all failed: {e}")
            traceback.print_exc()

    # ----------------------------------------------------------------------
    def delete_object(self, obj_id):
        """
        Delete an object by its ID.
        Returns True if deleted, False if not found.
        """
        if obj_id not in self.objects:
            print(f"[ObjectManager] Cannot delete object {obj_id} — not found.")
            return False

        removed = self.objects.pop(obj_id)
        print(f"[ObjectManager] Deleted: {removed.name} (id={obj_id})")
        return True

    # ----------------------------------------------------------------------
    def delete_objects(self, obj_ids):
        """
        Delete multiple objects by their IDs.
        Returns list of successfully deleted IDs.
        """
        deleted = []
        for obj_id in obj_ids:
            if self.delete_object(obj_id):
                deleted.append(obj_id)
        return deleted

    # ----------------------------------------------------------------------
    def get_all_ids(self):
        """Return a list of all object IDs."""
        return list(self.objects.keys())

    # ----------------------------------------------------------------------
    def debug_list_objects(self):
        """Prints all objects currently in the manager."""
        print("\n-------- ObjectManager: Current Objects --------")
        if not self.objects:
            print("(none)")
        else:
            for obj_id, obj in self.objects.items():
                print(f" - {obj.name} (id={obj_id})")
        print("------------------------------------------------\n")

