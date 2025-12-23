from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import Qt

class TopToolbar(QWidget):
    """
    The thin, sleek toolbar that lives at the top of the Character Window.
    Responsible for switching modes (Model, Sculpt, Rigging, Expressions, Animate, Closet).
    
    Each button publishes a ModeChanged event to the EventBus through ModeManager.
    """

    def __init__(self, event_bus, mode_manager):
        super().__init__()

        self.event_bus = event_bus
        self.mode_manager = mode_manager
        self.left_panel = None  # Will be set later

        self.setFixedHeight(70)
        self.setStyleSheet("""
            QWidget {
                background-color: #2a2a2a;
                border-bottom: 1px solid #3a3a3a;
            }
            QPushButton {
                background-color: #3a3a3a;
                border: none;
                color: white;
                font-size: 15px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton:pressed {
                background-color: #606060;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignJustify)

        # ---------------- MODE BUTTONS ---------------- #

        self.buttons = {}

        mode_list = [
            ("Modeling", "model"),
            ("Sculpting", "sculpt"),
            ("Rigging", "rigging"),
            ("Expressions", "expressions"),
            ("Animate", "animate"),
            ("Closet", "closet")
        ]

        for i, (label, identifier) in enumerate(mode_list):
            btn = QPushButton("")  # No label for now
            btn.setToolTip(label)  # Show label on hover
            btn.clicked.connect(lambda _, m=identifier: self.switch_mode(m))
            btn.setSizePolicy(btn.sizePolicy().Expanding, btn.sizePolicy().Expanding)
            layout.addWidget(btn, stretch=1)
            self.buttons[identifier] = btn

        self.setLayout(layout)

    # ----------------------------------------------------
    def set_left_panel(self, left_panel):
        """Set the left panel reference."""
        self.left_panel = left_panel

    def switch_mode(self, mode_name):
        """
        Tells the ModeManager to switch modes and notifies the EventBus.
        Also shows the left panel when a mode button is clicked.
        """
        self.mode_manager.set_mode(mode_name)
        # Show left panel when mode button clicked
        if self.left_panel:
            self.left_panel.show()

