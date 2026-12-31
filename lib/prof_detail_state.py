from state import CircularState
from encoder_observer import RotaryEncoderObserver

import time


class UIProfileDetailState(CircularState):
    def __init__(self, display, prev_state, initial_data=None):
        super().__init__(display, prev_state, initial_data)

    def enter(self):
        self._entrance_time = time.ticks_ms()
        if self._initial_data is not None:
            self.draw(self._initial_data)
        return self

    def on_event(self, event):
        if (event & RotaryEncoderObserver.MSB_MASK) != 0:
            duration_field = event & RotaryEncoderObserver.BUTTON_DURATION_MASK
            event_field = event & RotaryEncoderObserver.BUTTON_EVENT_MASK
            if (
                duration_field == RotaryEncoderObserver.BUTTON_SHORT
                and event_field == RotaryEncoderObserver.BUTTON_RELEASED
            ):
                return self._prev_state

    def update(self, now):
        # TODO: Impl this update() method
        return super().update(now)

    def draw(self, data):
        if self._display is None:
            return

        prof_name = data["name"]
        temp_min = data["temp_min"]
        temp_max = data["temp_max"]
        rh_min = data["rh_min"]
        rh_max = data["rh_max"]

        self._display.fill(0)
        self._display.text("[{}]".format(prof_name), 0, 0)
        self._display.text("t: {:.1f}C-{:.1f}C".format(temp_min, temp_max), 0, 16)
        self._display.text("rh: {:.1f}%-{:.1f}%".format(rh_min, rh_max), 0, 28)
        self._display.show()
