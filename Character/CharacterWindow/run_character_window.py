import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QSurfaceFormat
from ui.character_window import CharacterWindow

if __name__ == "__main__":
    # Ensure working directory is set to Character/CharacterWindow
    # This allows resources to load correctly
    script_dir = Path(__file__).parent.resolve()
    os.chdir(script_dir)
    print(f"[RunCharacterWindow] Working directory set to: {os.getcwd()}")

    fmt = QSurfaceFormat()
    fmt.setVersion(2, 1)  # OpenGL 2.1 for compatibility
    fmt.setDepthBufferSize(24)
    QSurfaceFormat.setDefaultFormat(fmt)

    app = QApplication(sys.argv)
    window = CharacterWindow()
    sys.exit(app.exec_())

