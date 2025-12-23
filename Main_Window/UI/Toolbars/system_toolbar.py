# Main_Window/UI/Toolbars/system_toolbar.py

import sys
import os
from PyQt5.QtWidgets import QToolBar, QPushButton, QWidget, QHBoxLayout, QSizePolicy
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QSurfaceFormat
from colors import SLEEK_BLUE, SLEEK_BLUE_HOVER

def create_system_toolbar(parent):
    """Creates the system navigation toolbar with buttons for each subsystem."""
    toolbar = QToolBar("System Navigation")
    toolbar.setMovable(False)
    toolbar.setFixedHeight(70)

    container = QWidget()
    layout = QHBoxLayout()
    layout.setContentsMargins(30, 10, 30, 10)
    layout.setSpacing(30)

    parent.system_windows = []

    # System names for launching windows
    system_names = [
        "Character",
        "Object",
        "Scene_Building",
        "Movement_Pathing",
        "Audio_Music",
        "Lighting",
        "Effects",
        "Stylization",
        "Camera",
    ]

    for system_name in system_names:
        button = QPushButton("")
        button.setFixedHeight(40)
        button.setMinimumWidth(100)
        button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {SLEEK_BLUE};
                border-radius: 6px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {SLEEK_BLUE_HOVER};
            }}
        """)

        def create_launcher(name, btn):
            return lambda checked: launch_system_window(parent, name, btn)

        button.clicked.connect(create_launcher(system_name, button))
        layout.addWidget(button)

    container.setLayout(layout)
    toolbar.addWidget(container)

    return toolbar


def launch_system_window(parent, system_name, button):
    """Launches the appropriate system window based on the system name."""

    if system_name == "Character":
        # Import and launch the actual Character window
        try:
            # Add Character/CharacterWindow to path temporarily to import ui module
            character_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'Character', 'CharacterWindow'))
            if character_path not in sys.path:
                sys.path.insert(0, character_path)

            # IMPORTANT: Change working directory so icons load correctly
            original_cwd = os.getcwd()
            os.chdir(character_path)

            # Import the CharacterWindow class
            from ui.character_window import CharacterWindow

            # Set up OpenGL format for the character window
            fmt = QSurfaceFormat()
            fmt.setVersion(2, 1)
            fmt.setDepthBufferSize(24)
            QSurfaceFormat.setDefaultFormat(fmt)

            win = CharacterWindow()
            win.show()  # Simple direct show - no animations

            parent.system_windows.append(win)

            # Restore original working directory
            os.chdir(original_cwd)
        except ImportError as e:
            print(f"Error launching Character window: {e}")
            import traceback
            traceback.print_exc()
    else:
        # Launch placeholder windows for other systems
        launch_placeholder_window(parent, system_name, button)


def launch_placeholder_window(parent, system_name, button):
    """Launches a placeholder window for systems that don't have windows yet."""
    try:
        # Convert system name to module path (e.g., "Scene_Building" -> "Scene_Building.scene_building_main")
        module_name = f"{system_name}.{system_name.lower()}_main"

        # Import the module dynamically
        module = __import__(module_name, fromlist=[''])

        # Get the window class and instantiate it
        # Assuming each placeholder has a class named [SystemName]Window
        class_name = f"{system_name.replace('_', '')}Window"
        if hasattr(module, class_name):
            window_class = getattr(module, class_name)
            win = window_class()
            win.show()  # Simple direct show - no animations

            parent.system_windows.append(win)
        else:
            print(f"Window class {class_name} not found in {module_name}")
    except Exception as e:
        print(f"Error launching {system_name} window: {e}")
