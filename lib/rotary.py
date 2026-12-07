from micropython import const
from machine import Pin


class RotaryHandler:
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
        self._state = self.R_SYNC_POINT
        self._event = None
        self._counter = 0
        clk.irq(trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING, handler=self.process_rotate)
        dt.irq(trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING, handler=self.process_rotate)

    def process_rotate(self, pin):
        pinstate = (self._clk.value() << 1) | self._dt.value()
        self._state = self._state_table[self._state & self.STATE_MASK][pinstate]
        self._event = self._state & self.DIR_MASK

        if self._event == self.DIR_CW:
            self._counter += 1
        elif self._event == self.DIR_CCW:
            self._counter -= 1

    def get_counter(self):
        return self._counter
