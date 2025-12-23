# CharacterWindow/ui/context_menus/object_context_menu.py

from PyQt5.QtWidgets import (
    QMenu, QAction, QDialog, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QHBoxLayout, QComboBox
)
from PyQt5.QtCore import Qt, pyqtSignal

from preset_saving.preset_saver import PresetSaver


# ============================================================================
# SAVE PART DIALOG
# ============================================================================

class SavePartDialog(QDialog):
    """
    Simple dialog asking for Part Name only.
    Saves a standalone .mesh file to presets/custom/

    Returns a dict with:
        { "part_name": ... }
    """

    part_saved = pyqtSignal(dict)  # Emitted when save confirmed

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Save Part to Preset")
        self.setModal(True)
        self.setFixedSize(350, 150)

        # Dark theme styling
        self.setStyleSheet("""
            QDialog {
                background-color: #2a2a2a;
            }
            QLabel {
                color: white;
                font-size: 13px;
            }
            QLineEdit {
                background-color: #3a3a3a;
                border: 1px solid #4a4a4a;
                border-radius: 4px;
                color: white;
                padding: 6px;
                font-size: 13px;
            }
            QPushButton {
                background-color: #505050;
                border-radius: 6px;
                color: white;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #606060;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        # Part name input
        name_label = QLabel("Part Name:")
        layout.addWidget(name_label)

        self.part_input = QLineEdit()
        self.part_input.setPlaceholderText("e.g., head, arm_left, torso...")
        layout.addWidget(self.part_input)

        layout.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9fd4;
                border-radius: 6px;
                color: white;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #6aafde;
            }
        """)
        save_btn.clicked.connect(self._save_clicked)
        btn_row.addWidget(save_btn)

        layout.addLayout(btn_row)

    def _save_clicked(self):
        part_name = self.part_input.text().strip()

        if not part_name:
            return

        info = {"part_name": part_name}
        self.part_saved.emit(info)
        self.accept()


# ============================================================================
# OBJECT CONTEXT MENU
# ============================================================================

class ObjectContextMenu(QMenu):
    """
    Right-click context menu for objects in the viewport.

    Options:
        - Save to Preset...
        - Delete Object
    """

    save_part_requested = pyqtSignal(dict)  # dict will contain mesh + transforms + part info
    delete_requested = pyqtSignal()

    def __init__(self, obj, parent=None):
        super().__init__(parent)

        self.obj = obj  # reference to object (with vertices, indices, transforms)

        # -------------------------------
        # Menu Options
        # -------------------------------

        save_action = QAction("Save to Preset...", self)
        save_action.triggered.connect(self._save_clicked)
        self.addAction(save_action)

        self.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.delete_requested.emit())
        self.addAction(delete_action)

    # ----------------------------------------------------------------------

    def _save_clicked(self):
        """
        Opens SavePartDialog. When confirmed, emits save_part_requested
        with the mesh data, transforms, and naming info.
        """

        dialog = SavePartDialog(parent=self.parentWidget())
        dialog.part_saved.connect(lambda info: self._emit_save(info))
        dialog.exec_()

    def _emit_save(self, info: dict):
        """
        Emits a dictionary containing:
            - mesh data (vertices, indices, normals)
            - transforms (position, rotation, scale)
            - part_name
            - color
        """

        export_data = {
            "mesh": {
                "vertices": getattr(self.obj, "vertices", []).tolist() if hasattr(self.obj.vertices, "tolist") else list(self.obj.vertices),
                "indices": getattr(self.obj, "indices", []).tolist() if hasattr(self.obj.indices, "tolist") else list(self.obj.indices),
                "normals": getattr(self.obj, "normals", []).tolist() if hasattr(getattr(self.obj, "normals", []), "tolist") else list(getattr(self.obj, "normals", []))
            },
            "default_position": getattr(self.obj, "position", [0, 0, 0]).tolist() if hasattr(self.obj.position, "tolist") else list(self.obj.position),
            "default_rotation": getattr(self.obj, "rotation", [0, 0, 0]).tolist() if hasattr(self.obj.rotation, "tolist") else list(self.obj.rotation),
            "default_scale": getattr(self.obj, "scale", [1, 1, 1]).tolist() if hasattr(self.obj.scale, "tolist") else list(self.obj.scale),
            "color": getattr(self.obj, "color", [0.7, 0.7, 0.7, 1.0]),
            "part_name": info["part_name"]
        }

        self.save_part_requested.emit(export_data)

