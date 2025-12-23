class ModeManager:
    """
    Handles all high-level mode changes in the Character Window.
    
    Available modes (so far):
        - model
        - sculpt
        - rigging
        - expressions
        - animate
        - closet  (opens separate window)
    
    Responsibilities:
        - Store current mode
        - Publish mode change events
        - Provide helpers for sub-modes (future)
    """

    def __init__(self, event_bus, state_manager):
        self.event_bus = event_bus
        self.state_manager = state_manager

        # Default mode
        self.current_mode = "model"

    # -------------------------------------------------------------------

    def set_mode(self, mode_name):
        """
        Change the current mode and notify the entire Character Window.
        """
        if mode_name == self.current_mode:
            return  # no change

        # Store the new mode
        self.current_mode = mode_name
        self.state_manager.set_value("active_mode", mode_name)

        # Tell the whole system a mode change occurred
        self.event_bus.publish("mode_changed", mode_name)

    # -------------------------------------------------------------------

    def get_mode(self):
        """Returns the current mode name."""
        return self.current_mode

