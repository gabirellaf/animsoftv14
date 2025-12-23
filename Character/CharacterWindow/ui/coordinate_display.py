# CharacterWindow/ui/coordinate_display.py

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QDoubleValidator


class CoordinateDisplay(QWidget):
    """
    A widget that displays and allows editing of position, rotation, and scale.
    Shows at the bottom-right of the viewport.
    """

    transform_changed = pyqtSignal(dict)  # {'position': [x,y,z], 'rotation': [x,y,z], 'scale': [x,y,z]}

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setStyleSheet("""
            QWidget {
                background-color: rgba(30, 30, 30, 200);
                border-radius: 4px;
            }
            QLabel {
                color: #aaaaaa;
                font-size: 10px;
                padding: 1px 3px;
            }
            QLineEdit {
                background-color: #252525;
                color: white;
                border: 1px solid #3a3a3a;
                border-radius: 3px;
                padding: 2px 4px;
                font-size: 10px;
                min-width: 40px;
                max-width: 55px;
            }
            QLineEdit:focus {
                border: 1px solid #5a9fd4;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(6, 4, 6, 4)
        main_layout.setSpacing(2)
        self.setLayout(main_layout)

        # Position row
        pos_layout = QHBoxLayout()
        pos_layout.setSpacing(4)
        pos_layout.addWidget(QLabel("Pos"))

        self.pos_x = QLineEdit("0.00")
        self.pos_x.setValidator(QDoubleValidator())
        self.pos_x.editingFinished.connect(self._on_transform_edited)
        pos_layout.addWidget(QLabel("X:"))
        pos_layout.addWidget(self.pos_x)

        self.pos_y = QLineEdit("0.00")
        self.pos_y.setValidator(QDoubleValidator())
        self.pos_y.editingFinished.connect(self._on_transform_edited)
        pos_layout.addWidget(QLabel("Y:"))
        pos_layout.addWidget(self.pos_y)

        self.pos_z = QLineEdit("0.00")
        self.pos_z.setValidator(QDoubleValidator())
        self.pos_z.editingFinished.connect(self._on_transform_edited)
        pos_layout.addWidget(QLabel("Z:"))
        pos_layout.addWidget(self.pos_z)

        main_layout.addLayout(pos_layout)

        # Rotation row
        rot_layout = QHBoxLayout()
        rot_layout.setSpacing(4)
        rot_layout.addWidget(QLabel("Rot"))

        self.rot_x = QLineEdit("0.00")
        self.rot_x.setValidator(QDoubleValidator())
        self.rot_x.editingFinished.connect(self._on_transform_edited)
        rot_layout.addWidget(QLabel("X:"))
        rot_layout.addWidget(self.rot_x)

        self.rot_y = QLineEdit("0.00")
        self.rot_y.setValidator(QDoubleValidator())
        self.rot_y.editingFinished.connect(self._on_transform_edited)
        rot_layout.addWidget(QLabel("Y:"))
        rot_layout.addWidget(self.rot_y)

        self.rot_z = QLineEdit("0.00")
        self.rot_z.setValidator(QDoubleValidator())
        self.rot_z.editingFinished.connect(self._on_transform_edited)
        rot_layout.addWidget(QLabel("Z:"))
        rot_layout.addWidget(self.rot_z)

        main_layout.addLayout(rot_layout)

        # Scale row
        scale_layout = QHBoxLayout()
        scale_layout.setSpacing(4)
        scale_layout.addWidget(QLabel("Scl"))

        self.scale_x = QLineEdit("1.00")
        self.scale_x.setValidator(QDoubleValidator())
        self.scale_x.editingFinished.connect(self._on_transform_edited)
        scale_layout.addWidget(QLabel("X:"))
        scale_layout.addWidget(self.scale_x)

        self.scale_y = QLineEdit("1.00")
        self.scale_y.setValidator(QDoubleValidator())
        self.scale_y.editingFinished.connect(self._on_transform_edited)
        scale_layout.addWidget(QLabel("Y:"))
        scale_layout.addWidget(self.scale_y)

        self.scale_z = QLineEdit("1.00")
        self.scale_z.setValidator(QDoubleValidator())
        self.scale_z.editingFinished.connect(self._on_transform_edited)
        scale_layout.addWidget(QLabel("Z:"))
        scale_layout.addWidget(self.scale_z)

        main_layout.addLayout(scale_layout)

        # Start hidden - only show when object is selected
        self.hide()

    def set_transform(self, position, rotation, scale):
        """Update the displayed transform values."""
        self.pos_x.setText(f"{position[0]:.2f}")
        self.pos_y.setText(f"{position[1]:.2f}")
        self.pos_z.setText(f"{position[2]:.2f}")

        self.rot_x.setText(f"{rotation[0]:.2f}")
        self.rot_y.setText(f"{rotation[1]:.2f}")
        self.rot_z.setText(f"{rotation[2]:.2f}")

        self.scale_x.setText(f"{scale[0]:.2f}")
        self.scale_y.setText(f"{scale[1]:.2f}")
        self.scale_z.setText(f"{scale[2]:.2f}")

        self.show()

    def clear(self):
        """Clear transform and hide widget."""
        self.pos_x.setText("0.00")
        self.pos_y.setText("0.00")
        self.pos_z.setText("0.00")
        self.rot_x.setText("0.00")
        self.rot_y.setText("0.00")
        self.rot_z.setText("0.00")
        self.scale_x.setText("1.00")
        self.scale_y.setText("1.00")
        self.scale_z.setText("1.00")
        self.hide()

    def _on_transform_edited(self):
        """Called when user manually edits transform values."""
        try:
            transform = {
                'position': [
                    float(self.pos_x.text()),
                    float(self.pos_y.text()),
                    float(self.pos_z.text())
                ],
                'rotation': [
                    float(self.rot_x.text()),
                    float(self.rot_y.text()),
                    float(self.rot_z.text())
                ],
                'scale': [
                    float(self.scale_x.text()),
                    float(self.scale_y.text()),
                    float(self.scale_z.text())
                ]
            }
            self.transform_changed.emit(transform)
        except ValueError:
            pass  # Invalid input, ignore
