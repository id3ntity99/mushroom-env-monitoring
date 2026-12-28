class State:
    def __init__(self, display):
        self._entrance_time = 0
        self._static_data = None
        self._display = display

    def enter(self, static_data=None):
        """
        Returns: State object
        """
        pass

    def on_event(self, event):
        pass

    def update(self, now):
        pass

    def draw(self, data):
        pass
