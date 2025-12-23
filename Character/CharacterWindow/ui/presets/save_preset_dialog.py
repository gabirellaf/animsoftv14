# CharacterWindow/ui/presets/save_preset_dialog.py

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QRadioButton, QButtonGroup, QFileDialog
)
from PyQt5.QtCore import Qt


class SavePresetDialog(QDialog):
    """
    Modal dialog for saving a preset.

    Contains:
        - Radio buttons for Universal/Project preset
        - Text input for preset name
        - "Yes, Add" button to confirm
        - "Cancel" button to dismiss
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Save Preset")
        self.setModal(True)
        self.setFixedSize(400, 300)

        # Store custom save path
        self.custom_save_path = None

        # Apply dark theme styling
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
            QRadioButton {
                color: white;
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

        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(24, 24, 24, 24)
        self.setLayout(main_layout)

        # ------------------------------------------------------------
        # PRESET TYPE (Universal or Project)
        # ------------------------------------------------------------
        type_label = QLabel("Preset Type:")
        main_layout.addWidget(type_label)

        self.radio_group = QButtonGroup(self)

        self.universal_radio = QRadioButton("Universal (available in all projects)")
        self.project_radio = QRadioButton("Project (only in this project)")

        # Default to Universal
        self.universal_radio.setChecked(True)

        self.radio_group.addButton(self.universal_radio)
        self.radio_group.addButton(self.project_radio)

        main_layout.addWidget(self.universal_radio)
        main_layout.addWidget(self.project_radio)

        main_layout.addSpacing(10)

        # ------------------------------------------------------------
        # PRESET NAME INPUT
        # ------------------------------------------------------------
        name_label = QLabel("Preset Name:")
        main_layout.addWidget(name_label)

        # Name input with .preset extension label
        name_row = QHBoxLayout()
        name_row.setSpacing(4)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter preset name...")
        preset_extension = QLabel(".preset")
        preset_extension.setStyleSheet("color: #888; font-style: italic;")
        name_row.addWidget(self.name_input)
        name_row.addWidget(preset_extension)
        main_layout.addLayout(name_row)

        main_layout.addSpacing(10)

        # ------------------------------------------------------------
        # SAVE LOCATION SELECTOR
        # ------------------------------------------------------------
        location_label = QLabel("Save Location:")
        main_layout.addWidget(location_label)

        location_row = QHBoxLayout()
        self.path_label = QLabel("Default (presets/custom)")
        self.path_label.setStyleSheet("color: #aaa; font-size: 11px;")
        location_row.addWidget(self.path_label)

        self.browse_btn = QPushButton("Browse...")
        self.browse_btn.setMaximumWidth(100)
        self.browse_btn.clicked.connect(self._browse_location)
        location_row.addWidget(self.browse_btn)

        main_layout.addLayout(location_row)

        main_layout.addStretch()

        # ------------------------------------------------------------
        # ACTION BUTTONS
        # ------------------------------------------------------------
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)

        self.add_btn = QPushButton("Yes, Add")
        self.add_btn.clicked.connect(self._validate_and_accept)
        self.add_btn.setStyleSheet("""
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
        button_layout.addWidget(self.add_btn)

        main_layout.addLayout(button_layout)

    # ----------------------------------------------------------------
    # LOGIC
    # ----------------------------------------------------------------

    def _validate_and_accept(self):
        """Validate input before accepting."""
        name = self.name_input.text().strip()
        if not name:
            print("[SavePresetDialog] Preset name cannot be empty.")
            return
        self.accept()

    def _browse_location(self):
        """Open file dialog to select save location."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Preset Save Location",
            "",
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )

        if directory:
            self.custom_save_path = directory
            self.path_label.setText(f"Custom: {directory}")
            print(f"[SavePresetDialog] Custom save path selected: {directory}")

    def get_values(self):
        """
        Returns the user's choices as a tuple:
            (preset_name: str, is_universal: bool, save_path: str or None)
        """
        preset_name = self.name_input.text().strip()

        # Automatically append .preset extension if not already present
        if preset_name and not preset_name.endswith(".preset"):
            preset_name += ".preset"

        is_universal = self.universal_radio.isChecked()
        return preset_name, is_universal, self.custom_save_path
