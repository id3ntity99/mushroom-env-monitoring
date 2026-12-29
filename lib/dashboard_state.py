from state import State
from prof_selection_state import UIProfileSelectionState
from encoder_observer import RotaryEncoderObserver

import time


class UIDashboardState(State):
    def __init__(self, display):
        super().__init__(display)

    def enter(self, static_data=None):
        self._entrance_time = time.ticks_ms()
        self._static_data = static_data
        return self

    def on_event(self, event):
        duration = event & RotaryEncoderObserver.BUTTON_DURATION_MASK
        btn_event = event & RotaryEncoderObserver.BUTTON_EVENT_MASK
        print(f"[DEBUG] duration = {bin(duration)}, event = {bin(btn_event)}")
        if (
            duration == RotaryEncoderObserver.BUTTON_LONG
            and btn_event == RotaryEncoderObserver.BUTTON_RELEASED
        ):
            return UIProfileSelectionState(self._display)
        else:
            return None

    def update(self, now):
        return super().update(now)

    def draw(self, data: dict):
        if self._display is None:  # When display init has failed
            return  # Do nothing

        self._display.fill(0)
        self._display.text(
            "{}: [{}]".format(data["opt_env"]["name"], data["stat"]["status"]),
            0,
            0,
        )

        self._display.text(
            (
                "Temp: {:.1f} C".format(data["stat"]["t"])
                if data["stat"]["t"] is not None
                else "--.-"
            ),
            0,
            16,
        )
        self._display.text(
            (
                "R-humid: {:.1f} %".format(data["stat"]["rh"])
                if data["stat"]["rh"] is not None
                else "--.-"
            ),
            0,
            28,
        )
        self._display.text(
            (
                "Dew-p: {:.1f} C".format(data["stat"]["dp"])
                if data["stat"]["dp"] is not None
                else "--.-"
            ),
            0,
            40,
        )
        self._display.show()
