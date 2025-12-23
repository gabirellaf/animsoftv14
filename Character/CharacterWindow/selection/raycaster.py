import numpy as np

class Raycaster:
    """
    Converts mouse coordinates → world ray
    and checks ray intersections with bounding boxes.

    This is a minimal version for early selection.
    """

    def __init__(self, viewport):
        self.viewport = viewport  # GridWidget for size + matrices

    # ------------------------------------------------------------------
    def get_ray(self, mouse_x, mouse_y):
        """Convert screen position → normalized device coordinates → world ray."""

        w = self.viewport.width()
        h = self.viewport.height()

        # Convert pixel coords → NDC
        ndc_x = (2.0 * mouse_x) / w - 1.0
        ndc_y = 1.0 - (2.0 * mouse_y) / h  # invert Y

        # Ray direction in view space
        inv_proj = np.linalg.inv(self.viewport._projection_matrix())
        inv_view = np.linalg.inv(self.viewport._view_matrix())

        near_point = np.array([ndc_x, ndc_y, -1, 1], dtype=np.float32)
        far_point  = np.array([ndc_x, ndc_y,  1, 1], dtype=np.float32)

        # Unproject to world space
        near_world = inv_view @ inv_proj @ near_point
        far_world  = inv_view @ inv_proj @ far_point

        near_world /= near_world[3]
        far_world  /= far_world[3]

        ray_origin = near_world[:3]
        ray_dir = far_world[:3] - near_world[:3]
        ray_dir /= np.linalg.norm(ray_dir)

        return ray_origin, ray_dir

    # ------------------------------------------------------------------
    def ray_intersects_aabb(self, origin, direction, min_corner, max_corner):
        """Ray vs AABB intersection. Returns t (distance) or None."""
        t1 = (min_corner - origin) / direction
        t2 = (max_corner - origin) / direction

        tmin = np.maximum(np.minimum(t1, t2), 0).max()
        tmax = np.minimum(np.maximum(t1, t2), np.inf).min()

        if tmax >= tmin:
            return tmin
        return None

    # ------------------------------------------------------------------
    def pick(self, mouse_x, mouse_y, objects):
        """
        Returns ID of closest object under the cursor.
        Uses expanded bounding boxes for easier selection.
        """

        ray_origin, ray_dir = self.get_ray(mouse_x, mouse_y)

        closest_id = None
        closest_t = float("inf")

        for obj_id, obj in objects.items():
            # Expanded bounding box for easier selection
            # Scale factor of 1.5 makes objects easier to click
            # Account for object's actual scale if available
            if hasattr(obj, 'scale'):
                # Use object's scale to determine bounding box size
                half_size = np.array(obj.scale, dtype=np.float32) * 0.75
            else:
                # Default expanded size for easier clicking
                half_size = np.array([0.75, 0.75, 0.75], dtype=np.float32)

            min_corner = obj.position - half_size
            max_corner = obj.position + half_size

            t = self.ray_intersects_aabb(ray_origin, ray_dir, min_corner, max_corner)
            if t is not None and t < closest_t:
                closest_t = t
                closest_id = obj_id

        return closest_id
