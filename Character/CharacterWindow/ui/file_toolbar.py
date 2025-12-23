# CharacterWindow/ui/file_toolbar.py

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt


class FileToolbar(QWidget):
    """
    Small toolbar for file operations: import, export, save, etc.
    Lives above the main mode toolbar.
    """

    def __init__(self, event_bus=None, state_manager=None):
        super().__init__()

        self.event_bus = event_bus
        self.state_manager = state_manager

        self.setFixedHeight(32)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                border-bottom: 1px solid #3a3a3a;
            }
            QPushButton {
                background-color: #2a2a2a;
                border: none;
                color: #888888;
                padding: 4px 10px;
                font-size: 11px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
                color: #aaaaaa;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)
        self.setLayout(layout)

        # File operation buttons (placeholders for now)
        file_ops = ["New", "Open", "Save", "Import", "Export"]

        for op in file_ops:
            btn = QPushButton(op)
            btn.clicked.connect(lambda _, o=op: self._file_operation(o))
            layout.addWidget(btn)

        layout.addStretch()

    def _file_operation(self, operation):
        """Handle file operation (placeholder)."""
        print(f"[FileToolbar] {operation} clicked")
        # TODO: Implement actual file operations
