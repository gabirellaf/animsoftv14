#!/usr/bin/env python3
"""
Test the simple PyOpenGL-based grid widget.
"""

import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QSurfaceFormat
from viewport.simple_grid_widget import SimpleGridWidget

if __name__ == "__main__":
    # Set up OpenGL format - use 2.1 for compatibility
    fmt = QSurfaceFormat()
    fmt.setVersion(2, 1)
    fmt.setDepthBufferSize(24)
    QSurfaceFormat.setDefaultFormat(fmt)

    app = QApplication(sys.argv)

    widget = SimpleGridWidget()
    widget.setWindowTitle("Simple Grid Test - PyOpenGL")
    widget.resize(1024, 768)
    widget.show()

    print("=" * 60)
    print("SIMPLE GRID TEST (PyOpenGL)")
    print("=" * 60)
    print("Controls:")
    print("  Arrow Keys - Rotate camera")
    print("  Q/E - Zoom out/in")
    print("  R - Reset camera")
    print("=" * 60)

    sys.exit(app.exec_())
