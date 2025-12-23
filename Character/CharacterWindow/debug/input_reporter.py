# debug/input_reporter.py
# Comprehensive input reporter for debugging user interactions

from datetime import datetime
from PyQt5.QtCore import QObject, QEvent, Qt
from PyQt5.QtGui import QMouseEvent, QKeyEvent, QWheelEvent


class InputReporter(QObject):
    """
    Monitors and reports ALL user interactions in the application.
    Useful for debugging event handling issues.

    Tracks:
        - Mouse clicks (left, right, middle)
        - Mouse movements
        - Key presses
        - Wheel scrolls
        - Widget focus changes
        - Context menu requests
    """

    def __init__(self, enabled=True):
        super().__init__()
        self.enabled = enabled
        self.report_mouse_move = False  # Too verbose by default

    def log(self, message: str, event_type: str = "INFO"):
        """Log an event with timestamp."""
        if not self.enabled:
            return
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] [{event_type}] {message}")

    def eventFilter(self, obj, event):
        """Filter and report events."""
        if not self.enabled:
            return super().eventFilter(obj, event)

        event_type = event.type()

        # Mouse Press Events
        if event_type == QEvent.MouseButtonPress:
            mouse_event = event
            button_name = self._get_button_name(mouse_event.button())
            pos = mouse_event.pos()
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE PRESS: {button_name} on {widget_name} at ({pos.x()}, {pos.y()})",
                "MOUSE"
            )

        # Mouse Release Events
        elif event_type == QEvent.MouseButtonRelease:
            mouse_event = event
            button_name = self._get_button_name(mouse_event.button())
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE RELEASE: {button_name} on {widget_name}",
                "MOUSE"
            )

        # Mouse Double Click
        elif event_type == QEvent.MouseButtonDblClick:
            mouse_event = event
            button_name = self._get_button_name(mouse_event.button())
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE DOUBLE CLICK: {button_name} on {widget_name}",
                "MOUSE"
            )

        # Mouse Move (if enabled)
        elif event_type == QEvent.MouseMove and self.report_mouse_move:
            mouse_event = event
            pos = mouse_event.pos()
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE MOVE: on {widget_name} at ({pos.x()}, {pos.y()})",
                "MOUSE"
            )

        # Wheel Events
        elif event_type == QEvent.Wheel:
            wheel_event = event
            delta = wheel_event.angleDelta().y()
            direction = "UP" if delta > 0 else "DOWN"
            widget_name = obj.__class__.__name__
            self.log(
                f"WHEEL SCROLL: {direction} (delta={delta}) on {widget_name}",
                "WHEEL"
            )

        # Key Press Events
        elif event_type == QEvent.KeyPress:
            key_event = event
            key_name = self._get_key_name(key_event.key())
            modifiers = self._get_modifiers(key_event.modifiers())
            widget_name = obj.__class__.__name__
            mod_str = f"+{modifiers}" if modifiers else ""
            self.log(
                f"KEY PRESS: {key_name}{mod_str} on {widget_name}",
                "KEY"
            )

        # Key Release Events
        elif event_type == QEvent.KeyRelease:
            key_event = event
            key_name = self._get_key_name(key_event.key())
            widget_name = obj.__class__.__name__
            self.log(
                f"KEY RELEASE: {key_name} on {widget_name}",
                "KEY"
            )

        # Context Menu Events
        elif event_type == QEvent.ContextMenu:
            widget_name = obj.__class__.__name__
            self.log(
                f"CONTEXT MENU REQUEST on {widget_name}",
                "MENU"
            )

        # Focus Events
        elif event_type == QEvent.FocusIn:
            widget_name = obj.__class__.__name__
            self.log(
                f"FOCUS IN: {widget_name}",
                "FOCUS"
            )

        elif event_type == QEvent.FocusOut:
            widget_name = obj.__class__.__name__
            self.log(
                f"FOCUS OUT: {widget_name}",
                "FOCUS"
            )

        # Widget Enter/Leave (hover)
        elif event_type == QEvent.Enter:
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE ENTER: {widget_name}",
                "HOVER"
            )

        elif event_type == QEvent.Leave:
            widget_name = obj.__class__.__name__
            self.log(
                f"MOUSE LEAVE: {widget_name}",
                "HOVER"
            )

        # Drag and Drop Events
        elif event_type == QEvent.DragEnter:
            widget_name = obj.__class__.__name__
            self.log(
                f"DRAG ENTER: {widget_name}",
                "DRAG"
            )

        elif event_type == QEvent.Drop:
            widget_name = obj.__class__.__name__
            self.log(
                f"DROP: {widget_name}",
                "DRAG"
            )

        # Always pass the event through
        return super().eventFilter(obj, event)

    def _get_button_name(self, button):
        """Convert Qt button enum to readable name."""
        if button == Qt.LeftButton:
            return "LEFT"
        elif button == Qt.RightButton:
            return "RIGHT"
        elif button == Qt.MiddleButton:
            return "MIDDLE"
        else:
            return f"BUTTON_{button}"

    def _get_key_name(self, key):
        """Convert Qt key enum to readable name."""
        key_map = {
            Qt.Key_Escape: "ESC",
            Qt.Key_Tab: "TAB",
            Qt.Key_Return: "ENTER",
            Qt.Key_Enter: "ENTER",
            Qt.Key_Space: "SPACE",
            Qt.Key_Backspace: "BACKSPACE",
            Qt.Key_Delete: "DELETE",
            Qt.Key_Shift: "SHIFT",
            Qt.Key_Control: "CTRL",
            Qt.Key_Alt: "ALT",
            Qt.Key_Left: "LEFT",
            Qt.Key_Right: "RIGHT",
            Qt.Key_Up: "UP",
            Qt.Key_Down: "DOWN",
        }

        if key in key_map:
            return key_map[key]

        # Try to get character representation
        try:
            return chr(key)
        except:
            return f"KEY_{key}"

    def _get_modifiers(self, modifiers):
        """Convert Qt modifiers to readable string."""
        mods = []
        if modifiers & Qt.ShiftModifier:
            mods.append("SHIFT")
        if modifiers & Qt.ControlModifier:
            mods.append("CTRL")
        if modifiers & Qt.AltModifier:
            mods.append("ALT")
        if modifiers & Qt.MetaModifier:
            mods.append("META")

        return "+".join(mods)

    def enable(self):
        """Enable the reporter."""
        self.enabled = True
        self.log("Input Reporter ENABLED", "SYSTEM")

    def disable(self):
        """Disable the reporter."""
        self.log("Input Reporter DISABLED", "SYSTEM")
        self.enabled = False

    def toggle(self):
        """Toggle reporter on/off."""
        if self.enabled:
            self.disable()
        else:
            self.enable()

    def set_report_mouse_move(self, enabled: bool):
        """Enable/disable mouse move reporting (can be very verbose)."""
        self.report_mouse_move = enabled
        status = "ENABLED" if enabled else "DISABLED"
        self.log(f"Mouse move reporting {status}", "SYSTEM")
