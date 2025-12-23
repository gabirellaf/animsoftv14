#!/usr/bin/env python3
"""
Generate thumbnail images for all primitive shapes.
Renders each primitive from the default camera angle and saves as PNG.
"""

import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QImage
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from viewport.simple_grid_widget import SimpleGridWidget


# All primitive shapes to generate thumbnails for
PRIMITIVES = [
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


class ThumbnailGenerator:
    """Generates thumbnail images for primitive shapes."""

    def __init__(self):
        self.app = QApplication(sys.argv)

        # Create output directory
        self.output_dir = Path("ui/icons/primitives")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create widget for rendering
        self.widget = SimpleGridWidget()
        self.widget.resize(400, 400)  # Square viewport for thumbnails

        # Disable grid and coordinate display for clean thumbnails
        self.widget.show_grid = False
        self.widget.show_coordinates = False

        # Zoom in closer for better visibility
        self.widget.camera_distance = 3.0  # Closer than default

        self.widget.show()

        # Current shape index
        self.current_index = 0
        self.shapes_to_generate = PRIMITIVES.copy()

        # Timer for processing shapes
        self.timer = QTimer()
        self.timer.timeout.connect(self.process_next_shape)

    def start(self):
        """Start generating thumbnails."""
        print(f"Generating thumbnails for {len(self.shapes_to_generate)} primitives...")
        print(f"Output directory: {self.output_dir.absolute()}")

        # Wait a bit for widget to initialize
        QTimer.singleShot(500, self.process_next_shape)

        return self.app.exec_()

    def process_next_shape(self):
        """Process the next shape in the list."""
        if self.current_index >= len(self.shapes_to_generate):
            print("All thumbnails generated successfully!")
            self.app.quit()
            return

        shape_name = self.shapes_to_generate[self.current_index]
        print(f"[{self.current_index + 1}/{len(self.shapes_to_generate)}] Generating: {shape_name}")

        # Clear existing objects
        self.widget.objects.clear()

        # Spawn the shape at origin
        obj_id = self.widget.spawn_shape(shape_name)

        # Force a render
        self.widget.update()
        self.widget.repaint()

        # Schedule screenshot capture after render
        QTimer.singleShot(100, lambda: self.capture_screenshot(shape_name))

    def capture_screenshot(self, shape_name):
        """Capture the current viewport as an image."""
        # Grab the framebuffer
        image = self.widget.grabFramebuffer()

        # Save as PNG
        output_path = self.output_dir / f"{shape_name}.png"
        success = image.save(str(output_path), "PNG")

        if success:
            print(f"  ✓ Saved: {output_path}")
        else:
            print(f"  ✗ Failed to save: {output_path}")

        # Move to next shape
        self.current_index += 1
        QTimer.singleShot(100, self.process_next_shape)


if __name__ == "__main__":
    generator = ThumbnailGenerator()
    sys.exit(generator.start())
