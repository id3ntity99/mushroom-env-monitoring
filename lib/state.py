class State:
    def __init__(self, display, initial_data=None):
        self._entrance_time = 0
        self._initial_data = initial_data
        self._display = display

    def enter(self):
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


class CircularState(State):
    def __init__(self, display, prev_state, initial_data=None):
        self._prev_state = prev_state
        super().__init__(display, initial_data)

    def enter(self):
        pass

    def on_event(self, event):
        pass

    def update(self, now):
        pass

    def draw(self, data):
        pass
