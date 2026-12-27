from state import State


class UIProfileSelectionState(State):
    def __init__(self):
        self._entrance_time = 0

    def enter(self, entrance_time):
        self._entrance_time = entrance_time
        print(
            f"[DEBUG] Entered UIProfileSelectionState. Entrance time = {entrance_time}"
        )

    def on_event(self, event):
        print(
            f"{type(self).__module__}.{type(self).__qualname__} [DEBUG] Incoming event: {hex(event)}"
        )
        return super().on_event(event)

    def update(self, now):
        return super().update(now)

    def draw(self, display, data):
        if display is None:
            return

        display.fill(0)
        display.text("UIPorfileSelectionState", 0, 0)
        display.text("Entered", 0, 16)
        display.show()
