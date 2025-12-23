# CharacterWindow/gizmo/axis_hitboxes.py

import numpy as np
from .constants import (
    AXIS_LINE_LENGTH,
    ARROW_HEAD_LENGTH,
    ARROW_HEAD_RADIUS,
)


class AxisHitTester:
    """
    Handles ray → gizmo hit detection.
    Determines whether the user is hovering or clicking an axis handle.
    """

    def __init__(self, widget, handles):
        """
        widget  = GridWidget (camera + raycaster)
        handles = {"x": AxisHandle, ...}
        """
        self.widget = widget
        self.handles = handles

    # --------------------------------------------------------------
    #  PUBLIC ENTRY POINT
    # --------------------------------------------------------------

    def pick_handle(self, mouse_x, mouse_y, gizmo_world_pos):
        """
        Returns:
            (axis, transform_type) tuple where:
                axis = "x" | "y" | "z"
                transform_type = "translate" | "rotate" | "scale"
            or None if nothing was hit.

        Determines which specific handle was clicked by testing:
        - Arrows (translate)
        - Circles (rotate)
        - Cubes (scale)
        """
        ray_origin, ray_dir = self._get_ray(mouse_x, mouse_y)

        closest_result = None
        closest_t = float("inf")

        for axis_name, handle in self.handles.items():
            # Test each type of handle on this axis

            # 1. Test rotation circle (larger hitbox, test first)
            t_circle = self._intersect_rotation_circle(handle, ray_origin, ray_dir)
            if t_circle is not None and t_circle < closest_t:
                closest_t = t_circle
                closest_result = (axis_name, "rotate")

            # 2. Test scale cube (at the end)
            t_cube = self._intersect_scale_cube(handle, ray_origin, ray_dir)
            if t_cube is not None and t_cube < closest_t:
                closest_t = t_cube
                closest_result = (axis_name, "scale")

            # 3. Test translation arrow (cone + capsule)
            t_arrow = self._intersect_axis(handle, ray_origin, ray_dir)
            if t_arrow is not None and t_arrow < closest_t:
                closest_t = t_arrow
                closest_result = (axis_name, "translate")

        return closest_result

    def pick_axis(self, mouse_x, mouse_y):
        """
        Legacy method - returns just the axis.
        Returns:
            "x" | "y" | "z" | None
        """
        result = self.pick_handle(mouse_x, mouse_y, np.array([0, 0, 0]))
        if result:
            return result[0]  # Return just axis
        return None

    # --------------------------------------------------------------
    #  RAY FROM CAMERA
    # --------------------------------------------------------------

    def _get_ray(self, mx, my):
        """Uses GridWidget's Raycaster to get world-space ray."""
        ray_origin, ray_dir = self.widget.raycaster.get_ray(mx, my)
        return ray_origin, ray_dir

    # --------------------------------------------------------------
    #  AXIS INTERSECTION LOGIC
    # --------------------------------------------------------------

    def _intersect_axis(self, handle, ray_origin, ray_dir):
        """
        Test intersection with:
            1. Axis line (as a capsule)
            2. Arrow head (as a cone)
        Returns t (distance) or None.
        """

        axis_dir = handle.direction_vector()
        origin = handle.world_pos

        # Scale-adjusted length
        length = AXIS_LINE_LENGTH * handle.scale

        # ----------------------------------------------------------
        # Capsule intersection for the axis shaft
        # ----------------------------------------------------------

        capsule_radius = AXIS_LINE_LENGTH * 0.03 * handle.scale
        t_line = self._intersect_capsule(
            ray_origin,
            ray_dir,
            origin,
            origin + axis_dir * length,
            capsule_radius,
        )

        # ----------------------------------------------------------
        # Cone intersection for the arrowhead
        # ----------------------------------------------------------

        cone_tip = origin + axis_dir * (length + ARROW_HEAD_LENGTH * handle.scale)
        cone_base_center = origin + axis_dir * length

        t_cone = self._intersect_cone(
            ray_origin,
            ray_dir,
            cone_tip,
            cone_base_center,
            ARROW_HEAD_RADIUS * handle.scale,
        )

        if t_line is None and t_cone is None:
            return None
        if t_line is None:
            return t_cone
        if t_cone is None:
            return t_line

        return min(t_line, t_cone)

    # --------------------------------------------------------------
    #  Capsule Intersection (axis shaft)
    # --------------------------------------------------------------

    def _intersect_capsule(self, ray_o, ray_d, p0, p1, radius):
        """
        Ray → capsule intersection.
        Capsule = cylinder with hemispherical ends.
        Uses approximate cylinder test for speed.
        """
        # Vector from p0 to p1
        axis_vec = p1 - p0
        axis_len = np.linalg.norm(axis_vec)
        if axis_len < 1e-6:
            return None

        axis_dir = axis_vec / axis_len

        # Vector from p0 to ray origin
        w0 = ray_o - p0

        # Project onto axis
        a = np.dot(ray_d, axis_dir)
        b = np.dot(w0, axis_dir)
        d = ray_d - a * axis_dir
        e = w0 - b * axis_dir

        A = np.dot(d, d)
        B = 2.0 * np.dot(d, e)
        C = np.dot(e, e) - radius * radius

        # Quadratic
        disc = B * B - 4 * A * C
        if disc < 0:
            return None

        t0 = (-B - np.sqrt(disc)) / (2 * A)
        t1 = (-B + np.sqrt(disc)) / (2 * A)

        if t1 < 0:
            return None

        t_hit = t0 if t0 >= 0 else t1

        # Ensure hit is within segment
        hit_point = ray_o + ray_d * t_hit
        proj_len = np.dot(hit_point - p0, axis_dir)
        if 0 <= proj_len <= axis_len:
            return t_hit

        return None

    # --------------------------------------------------------------
    #  Cone Intersection (arrow head)
    # --------------------------------------------------------------

    def _intersect_cone(self, ray_o, ray_d, tip, base_center, base_radius):
        """
        Ray → cone intersection (approx hollow cone for hitbox).
        """
        # Cone axis
        axis = base_center - tip
        height = np.linalg.norm(axis)
        if height < 1e-6:
            return None
        axis_n = axis / height

        # Ray to tip vector
        v = ray_o - tip

        # Project ray_d, v onto cone axis
        dv = np.dot(ray_d, axis_n)
        vv = np.dot(v, axis_n)

        # Cone angle
        k = base_radius / height
        cos2 = 1 / (1 + k * k)

        A = dv * dv - cos2 * np.dot(ray_d, ray_d)
        B = dv * vv - cos2 * np.dot(ray_d, v)
        C = vv * vv - cos2 * np.dot(v, v)

        disc = B * B - A * C
        if disc < 0:
            return None

        t0 = (-B - np.sqrt(disc)) / A
        t1 = (-B + np.sqrt(disc)) / A

        if t1 < 0:
            return None

        t_hit = t0 if t0 >= 0 else t1

        hit_point = ray_o + t_hit * ray_d
        # Ensure we hit between base and tip
        proj_len = np.dot(hit_point - tip, axis_n)
        if 0 <= proj_len <= height:
            return t_hit

        return None

    # --------------------------------------------------------------
    #  Rotation Circle Intersection
    # --------------------------------------------------------------

    def _intersect_rotation_circle(self, handle, ray_origin, ray_dir):
        """
        Test intersection with rotation circle (torus approximation).
        Circle is perpendicular to the axis.
        """
        axis_dir = handle.direction_vector()
        origin = handle.world_pos
        radius = AXIS_LINE_LENGTH * handle.scale * 0.8
        thickness = 0.05 * handle.scale

        # Plane intersection first (circle lies in plane perpendicular to axis)
        denom = np.dot(ray_dir, axis_dir)
        if abs(denom) < 1e-6:
            return None  # Ray parallel to plane

        t = np.dot(origin - ray_origin, axis_dir) / denom
        if t < 0:
            return None

        # Hit point on plane
        hit_point = ray_origin + t * ray_dir

        # Distance from axis
        to_hit = hit_point - origin
        dist_on_plane = np.linalg.norm(to_hit - np.dot(to_hit, axis_dir) * axis_dir)

        # Check if hit is near the circle
        if abs(dist_on_plane - radius) < thickness:
            return t

        return None

    # --------------------------------------------------------------
    #  Scale Cube Intersection
    # --------------------------------------------------------------

    def _intersect_scale_cube(self, handle, ray_origin, ray_dir):
        """
        Test intersection with scale cube at end of axis.
        Simple bounding sphere test.
        """
        axis_dir = handle.direction_vector()
        origin = handle.world_pos

        # Cube center position (past the arrow tip to avoid overlap)
        cube_offset = (AXIS_LINE_LENGTH + ARROW_HEAD_LENGTH + 0.15) * handle.scale
        cube_pos = origin + axis_dir * cube_offset
        cube_radius = ARROW_HEAD_RADIUS * handle.scale * 2

        # Sphere intersection
        to_cube = cube_pos - ray_origin
        b = np.dot(to_cube, ray_dir)
        c = np.dot(to_cube, to_cube) - cube_radius * cube_radius

        disc = b * b - c
        if disc < 0:
            return None

        t = b - np.sqrt(disc)
        if t < 0:
            t = b + np.sqrt(disc)
        if t < 0:
            return None

        return t

