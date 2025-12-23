# Main_Window/UI/Toolbars/main_toolbar.py

from PyQt5.QtWidgets import QToolBar

def create_main_toolbar(parent, add_object_callback):
    """Creates the main toolbar with common actions."""
    toolbar = QToolBar("Main Toolbar")
    toolbar.setMovable(False)
    toolbar.addAction("Import")
    toolbar.addAction("Export")
    toolbar.addAction("Undo")
    toolbar.addAction("Redo")
    toolbar.addAction("Save")
    toolbar.addAction("Add Object").triggered.connect(add_object_callback)
    return toolbar
