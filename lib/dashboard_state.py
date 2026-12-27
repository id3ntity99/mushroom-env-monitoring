from state import State
from prof_selection_state import UIProfileSelectionState


class UIDashboardState(State):
    def __init__(self):
        self._entrance_time = 0
        return

    def enter(self, entrance_time):
        self._entrance_time = entrance_time

    def on_event(self, event):
        print(f"[DEBUG] Incoming event: {hex(event)}")
        return UIProfileSelectionState()

        return None

    def update(self, now):
        return super().update(now)

    def draw(self, display, data: dict):
        if display is None:  # When display init has failed
            return  # Do nothing

        display.fill(0)
        display.text(
            "{}: [{}]".format(data["opt_env"]["name"], data["stat"]["status"]),
            0,
            0,
        )

        display.text(
            (
                "Temp: {:.1f} C".format(data["stat"]["t"])
                if data["stat"]["t"] is not None
                else "--.-"
            ),
            0,
            16,
        )
        display.text(
            (
                "R-humid: {:.1f} %".format(data["stat"]["rh"])
                if data["stat"]["rh"] is not None
                else "--.-"
            ),
            0,
            28,
        )
        display.text(
            (
                "Dew-p: {:.1f} C".format(data["stat"]["dp"])
                if data["stat"]["dp"] is not None
                else "--.-"
            ),
            0,
            40,
        )
        display.show()
