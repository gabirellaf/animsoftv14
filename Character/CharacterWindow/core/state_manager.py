class StateManager:
    """
    Stores global state for the Character Window.

    This allows:
        - The viewport
        - Panels
        - InputRouter
        - ModeManager
        - Tools
        - Future subsystems

    ...to access and update shared values without referencing each other.

    All changes publish events so the UI updates instantly.
    """

    def __init__(self, event_bus):
        self.event_bus = event_bus

        # Dictionary of state values
        self.state = {
            "active_mode": "model",      # current mode
            "selected_object": None,     # currently selected mesh/object
            "active_axis": None,         # 'x', 'y', 'z' when axis handle is selected
            "hover_axis": None,          # for visual highlighting
            "camera_state": {},          # reserved for future use
            "active_brush": None,        # sculpt/modeling brush
            "active_tool": None,         # modeling/sculpting tool
            "mouse_down": False,         # input state
            "interaction_lock": False,   # locks viewport during certain operations
            "active_preset": None,       # currently active preset being edited
        }

    # ----------------------------------------------------------------------

    def set_value(self, key, value):
        """
        Safely update a state value and notify listeners.
        """
        if key not in self.state:
            print(f"[StateManager] Warning: Unknown state key '{key}'")
            return

        self.state[key] = value

        # Notify anyone who cares about this state
        self.event_bus.publish(f"state_changed:{key}", value)

    # ----------------------------------------------------------------------

    def get_value(self, key):
        """Return a value from the state dict."""
        return self.state.get(key, None)

    # ----------------------------------------------------------------------

    def clear_value(self, key):
        """Reset a state value and notify listeners."""
        if key not in self.state:
            print(f"[StateManager] Warning: Unknown state key '{key}'")
            return

        self.state[key] = None
        self.event_bus.publish(f"state_changed:{key}", None)

    # ----------------------------------------------------------------------

    def debug_print(self):
        """Useful for debugging — prints all stored state."""
        print("\n---------------- STATE MANAGER ----------------")
        for key, val in self.state.items():
            print(f"{key}: {val}")
        print("------------------------------------------------\n")

