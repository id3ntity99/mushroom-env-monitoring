from micropython import const
from machine import Pin

import time


class Subscriber:
    def consume(event: int):
        pass


class RotaryEncoderObserver:
    R_CW_BEGIN = const(0x1)
    R_CW_NEXT = const(0x0)
    R_CW_FINAL = const(0x2)
    R_SYNC_POINT = const(0x3)
    R_CCW_BEGIN = const(0x6)
    R_CCW_NEXT = const(0x4)
    R_CCW_FINAL = const(0x5)

    DIR_CW = const(0x10)
    DIR_CCW = const(0x20)
    DIR_MASK = 0x30

    BUTTON_PUSHED = const(0x0)
    BUTTON_RELEASED = const(0x1)
    BUTTON_SHORT = const(0x90)
    BUTTON_LONG = const(0xA0)

    BUTTON_BIT_WIDTH = const(8)
    BUTTON_DURATION_MASK = const(0xF0)
    BUTTON_EVENT_MASK = const(0x0F)
    MSB_MASK = 1 << (BUTTON_BIT_WIDTH - 1)

    STATE_MASK = 0xF

    _state_table = [
        [R_CW_NEXT, R_CW_BEGIN, R_CW_FINAL, R_SYNC_POINT],  # CW_NEXT
        [R_CW_NEXT, R_CW_BEGIN, R_SYNC_POINT, R_SYNC_POINT],  # CW_BEGIN
        [R_CW_NEXT, R_SYNC_POINT, R_CW_FINAL, R_SYNC_POINT | DIR_CW],  # CW_FINAL
        [R_SYNC_POINT, R_CW_BEGIN, R_CCW_BEGIN, R_SYNC_POINT],  # SYNC_POINT(Start)
        [R_CCW_NEXT, R_CCW_FINAL, R_CCW_BEGIN, R_SYNC_POINT],  # CCW_NEXT
        [R_CCW_NEXT, R_CCW_FINAL, R_SYNC_POINT, R_SYNC_POINT | DIR_CCW],  # CCW_FINAL
        [R_CCW_NEXT, R_SYNC_POINT, R_CCW_BEGIN, R_SYNC_POINT],  # CCW_BEGIN
    ]

    def __init__(self, clk, dt):
        self._clk = clk
        self._dt = dt
        self._state: int = self.R_SYNC_POINT
        self._subscriber = None
        self._pushed_ticks_ms = 0
        self._released_ticks_ms = 0

    def subscribe(self, subscriber):
        print(f"[INFO] {subscriber.__class__} subscribed.")
        self._subscriber = subscriber

    def _publish(self, event):
        print(
            f"[INFO] Publishing event to {self._subscriber.__class__}. Payload={hex(event)}"
        )
        self._subscriber.consume(event)

    def process_rotate(self, pin):
        pinstate = (self._clk.value() << 1) | self._dt.value()
        self._state = self._state_table[self._state & self.STATE_MASK][pinstate]
        event = self._state & self.DIR_MASK

        if (event == self.DIR_CW) or (event == self.DIR_CCW):
            self._publish(event)

    def _reset_ticks(self):
        self._released_ticks_ms = 0
        self._pushed_ticks_ms = 0

    def process_button_pushed(self, pin):
        event = pin.value()
        if event == self.BUTTON_PUSHED:
            self._pushed_ticks_ms = time.ticks_ms()
        elif event == self.BUTTON_RELEASED:
            self._released_ticks_ms = time.ticks_ms()
            duration_ms = self._released_ticks_ms - self._pushed_ticks_ms
            if duration_ms >= 1000:
                event = self.BUTTON_LONG | event
            elif duration_ms < 1000:
                event = self.BUTTON_SHORT | event
            print(
                f"{self.__class__}:[DEBUG] Generating button released event. event = {bin(event)}"
            )
            self._publish(event)
