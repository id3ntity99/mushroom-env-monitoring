from state import State
from encoder_observer import RotaryEncoderObserver
from prof_detail_state import UIProfileDetailState

import time


class UIProfileSelectionState(State):
    PROFILES = [
        {
            "name": "INCUBATION",
            "temp_min": 20.0,
            "temp_max": 25.0,
            "rh_min": 60.0,
            "rh_max": 75.0,
        },
        {
            "name": "PINNING",
            "temp_min": 12.0,
            "temp_max": 18.0,
            "rh_min": 90.0,
            "rh_max": 95.0,
        },
        {
            "name": "FRUITTING",
            "temp_min": 15.0,
            "temp_max": 22.0,
            "rh_min": 85.0,
            "rh_max": 95.0,
        },
    ]
    MIN_CURSOR_IDX = 0
    MAX_CURSOR_IDX = len(PROFILES) - 1

    def __init__(self, display, initial_data=None):
        self._cursor_idx = 0
        super().__init__(display, initial_data)

    def _clean_name(self):
        for i, item in enumerate(self.PROFILES):
            item["name"] = item["name"].lstrip(">")

    def _set_cursor(self):
        for i, item in enumerate(self.PROFILES):
            name = item["name"]
            item["name"] = f">{name}" if i == self._cursor_idx else name

    def enter(self):
        print(f"[INFO] Entered UIProfileSelectionState.")
        self._entrance_time = time.ticks_ms()
        self._set_cursor()
        self.draw(self.PROFILES)
        return self

    def on_event(self, event):
        if event == RotaryEncoderObserver.DIR_CW:
            if (self._cursor_idx + 1) <= self.MAX_CURSOR_IDX:
                self._cursor_idx += 1
            else:
                self._cursor_idx = self.MIN_CURSOR_IDX
            self._set_cursor()
            self.draw(self.PROFILES)
        elif event == RotaryEncoderObserver.DIR_CCW:
            if (self._cursor_idx - 1) >= self.MIN_CURSOR_IDX:
                self._cursor_idx -= 1
            else:
                self._cursor_idx = self.MAX_CURSOR_IDX
            self._set_cursor()
            self.draw(self.PROFILES)
        elif (
            event & RotaryEncoderObserver.MSB_MASK
        ) != 0:  # If an MSB is signed(if button is pressed)
            print(f"[DEBUG] Button pressed event detected")
            duration_field = event & RotaryEncoderObserver.BUTTON_DURATION_MASK
            event_field = event & RotaryEncoderObserver.BUTTON_EVENT_MASK
            print(
                f"[DEBUG] Button pressed shortly. duration = {bin(duration_field)}, event = {bin(event_field)}"
            )
            if (
                duration_field == RotaryEncoderObserver.BUTTON_LONG
                and event_field == RotaryEncoderObserver.BUTTON_RELEASED
            ):
                pass
            elif (
                duration_field == RotaryEncoderObserver.BUTTON_SHORT
                and event_field == RotaryEncoderObserver.BUTTON_RELEASED
            ):
                self._clean_name()
                selected_prof = self.PROFILES[self._cursor_idx]
                return UIProfileDetailState(self._display, initial_data=selected_prof)
            self._cursor_idx = self.MIN_CURSOR_IDX

    def update(self, now):
        # TODO: Impl this update() method
        return super().update(now)

    def draw(self, data):
        if self._display is None:
            return

        self._display.fill(0)
        for row, item in enumerate(data):
            y = row * 12
            if y + 8 <= 64:
                prof_name = item.get("name", "")
                text = prof_name if prof_name.startswith(">") else f" {prof_name}"
                self._display.text(text, 0, y, 1)
        self._display.show()
