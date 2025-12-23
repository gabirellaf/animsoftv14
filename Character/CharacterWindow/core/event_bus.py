class EventBus:
    """
    A simple, clean publish/subscribe event system.
    
    Components (panels, viewport, tools, managers) can:
        - subscribe(event_name, callback)
        - publish(event_name, payload)

    This keeps AnimSoft fully modular and avoids spaghetti dependencies.
    """

    def __init__(self):
        # event_name : list of callbacks
        self.subscribers = {}

    # ----------------------------------------------------------------------

    def subscribe(self, event_name, callback):
        """Register a function to listen for a specific event."""
        if event_name not in self.subscribers:
            self.subscribers[event_name] = []
        self.subscribers[event_name].append(callback)

    # ----------------------------------------------------------------------

    def unsubscribe(self, event_name, callback):
        """Remove a function from the subscriber list."""
        if event_name in self.subscribers:
            if callback in self.subscribers[event_name]:
                self.subscribers[event_name].remove(callback)

    # ----------------------------------------------------------------------

    def publish(self, event_name, data=None):
        """
        Broadcast an event to all subscribed listeners.
        Safe: ignores missing events or empty subscriber lists.
        """
        if event_name not in self.subscribers:
            return

        for callback in self.subscribers[event_name]:
            try:
                callback(data)
            except Exception as e:
                print(f"[EventBus] Error delivering '{event_name}': {e}")

