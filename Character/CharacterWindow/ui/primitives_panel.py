# CharacterWindow/ui/primitives_panel.py
from .responsive_shape_grid import ResponsiveShapeGrid


class PrimitivesPanel(ResponsiveShapeGrid):
    """
    The Primitives Panel displays all available primitive shapes (25 total).
    This appears in the left panel when preset creator is active.
    """

    def __init__(self, parent=None):
        # All 25 primitives (10 from shapes + 15 new ones)
        shape_list = [
            # Original 10
            "cube",
            "sphere",
            "cylinder",
            "cone",
            "torus",
            "capsule",
            "pyramid",
            "half_sphere",
            "wedge",
            "mesh_plane",
            # New 15 geometric shapes
            "star",
            "heart",
            "diamond",
            "octahedron",
            "prism",
            "tube",
            "ring",
            "oval",
            "teardrop",
            "crescent",
            "disc",
            "hexagon",
            "octagon",
            "cross",
            "arrow",
            "gear",
        ]

        super().__init__(shape_list, parent)
