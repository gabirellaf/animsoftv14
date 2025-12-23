#!/usr/bin/env python3
"""
Standalone test for SimpleGridWidget to isolate rendering issues.
This creates a minimal window with ONLY the SimpleGridWidget.
"""

import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QSurfaceFormat
from viewport.simple_grid_widget import SimpleGridWidget

if __name__ == "__main__":
    # Set up OpenGL format BEFORE creating QApplication
    fmt = QSurfaceFormat()
    fmt.setVersion(3, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    fmt.setDepthBufferSize(24)
    fmt.setStencilBufferSize(8)
    fmt.setSwapBehavior(QSurfaceFormat.DoubleBuffer)
    QSurfaceFormat.setDefaultFormat(fmt)

    app = QApplication(sys.argv)

    # Create standalone SimpleGridWidget
    widget = SimpleGridWidget()
    widget.setWindowTitle("SimpleGridWidget Standalone Test")
    widget.resize(1024, 768)
    widget.show()

    print("=" * 60)
    print("SIMPLEGRIDWIDGET STANDALONE TEST")
    print("=" * 60)
    print("Controls:")
    print("  Arrow Keys - Rotate camera")
    print("  WASD - Pan camera")
    print("  Q/E - Zoom out/in")
    print("  R - Reset camera")
    print("=" * 60)

    sys.exit(app.exec_())
