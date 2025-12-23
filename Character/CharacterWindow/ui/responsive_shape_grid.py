# CharacterWindow/ui/responsive_shape_grid.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QPushButton, QLabel
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QPixmap, QIcon
import os


class ResponsiveShapeGrid(QWidget):
    """
    A responsive grid that displays shape buttons.
    Automatically adjusts the number of columns based on panel width.
    """

    shape_clicked = pyqtSignal(str)

    def __init__(self, shape_list, parent=None):
        super().__init__(parent)

        self.shape_list = shape_list
        self.buttons = []
        self.button_size = 70  # Base button size (smaller for better fit)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(6)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background-color: #2A2A2A;")

        # Content widget that will hold buttons
        self.content = QWidget()
        self.content.setStyleSheet("background-color: #2A2A2A;")
        scroll.setWidget(self.content)

        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

        # Create buttons
        self._create_buttons()

        # Timer for resize debouncing
        self.resize_timer = QTimer()
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self._relayout_buttons)

    def _create_buttons(self):
        """Create all shape buttons."""
        for shape_name in self.shape_list:
            btn = self._make_shape_button(shape_name)
            self.buttons.append(btn)
            btn.setParent(self.content)

        # Initial layout
        self._relayout_buttons()

    def _make_shape_button(self, shape_name: str) -> QPushButton:
        """Create a square clickable button representing one shape."""
        btn = QPushButton(self.content)
        btn.setFixedSize(self.button_size, self.button_size)

        # Load actual shape thumbnail
        img_path = f"ui/icons/primitives/{shape_name}.png"
        if os.path.exists(img_path):
            pix = QPixmap(img_path).scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        else:
            # Fallback placeholder if thumbnail doesn't exist
            pix = QPixmap(60, 60)
            pix.fill(Qt.lightGray)

        btn.setIcon(QIcon(pix))
        btn.setIconSize(pix.size())

        # Set tooltip with properly formatted name
        tooltip_name = shape_name.replace("_", " ").title()
        btn.setToolTip(tooltip_name)

        btn.setStyleSheet("""
            QPushButton {
                background-color: #3A3A3A;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #4A4A4A;
            }
            QPushButton:pressed {
                background-color: #555555;
            }
        """)

        btn.clicked.connect(lambda _, s=shape_name: self.shape_clicked.emit(s))
        return btn

    def _relayout_buttons(self):
        """Recalculate grid layout based on current width."""
        if not self.buttons:
            return

        # Calculate how many columns fit
        panel_width = self.content.width()
        spacing = 10
        margin = 12

        available_width = panel_width - (2 * margin)
        cols = max(1, available_width // (self.button_size + spacing))

        # Position each button
        row = 0
        col = 0

        for btn in self.buttons:
            x = margin + col * (self.button_size + spacing)
            y = margin + row * (self.button_size + spacing)

            btn.move(x, y)
            btn.show()

            col += 1
            if col >= cols:
                col = 0
                row += 1

        # Set minimum height for content
        total_rows = (len(self.buttons) + cols - 1) // cols
        min_height = margin + total_rows * (self.button_size + spacing) + margin
        self.content.setMinimumHeight(min_height)

    def resizeEvent(self, event):
        """Handle resize with debouncing."""
        super().resizeEvent(event)
        self.resize_timer.start(100)  # Debounce 100ms
