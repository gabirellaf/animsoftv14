# CharacterWindow/ui/shapes_panel.py
from PyQt5.QtCore import pyqtSignal
from .responsive_shape_grid import ResponsiveShapeGrid


class ShapesPanel(ResponsiveShapeGrid):
    """
    The Shapes Panel displays a responsive grid of shape icons.
    Each square is a button that spawns the shape in the viewport.
    """

    def __init__(self, parent=None):
        shape_list = [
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
        ]

        super().__init__(shape_list, parent)

