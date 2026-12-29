"""
Mushroom Environment Monitor v0.1 (MicroPython)
ESP32 + DHT22 + SSD1306 OLED Display + 2 LEDs

이후 확장 계획:
    v0.3 Wi-Fi + MQTT로 JSON 발행
    v0.4 LED를 가습기/팬 출력으로 바꾸고 히스테리시스 제어
"""

from encoder_observer import RotaryEncoderObserver, Subscriber
from diagnostics import SensorDiagnoser, C_MODE_FAILSAFE, MODE_STR_DICT
from dashboard_state import UIDashboardState
import initializer

from micropython import const
import time
import math
import json


class Context(Subscriber):
    PIN_DHT = const(4)  # GPIO constants
    PIN_SDA = const(21)
    PIN_SCL = const(22)
    PIN_LED_GREEN = const(26)
    PIN_LED_RED = const(27)
    PIN_ROTARY_CLK = const(32)
    PIN_ROTARY_DT = const(33)
    PIN_ROTARY_SW = const(13)

    READ_INTERVAL_MS = const(2000)  # Minimal measurement interval, 2-sec
    BLINK_INTERVAL_MS = const(300)  # LED blink interval

    OPT_ENV = {  # Optimal environment conditoin for fruiting
        "name": "STAT",
        "t_min": 19.0,  # min temp
        "t_max": 22.0,  # max temp
        "h_min": 85.0,  # min humidity
        "h_max": 95.0,  # max humidity
    }

    OK, WARN, ERROR = "OK", "WARN", "ERROR"  # Status

    def __init__(
        self,
        display,
        sensor,
        led_g,
        led_r,
        initial_state,
        default_cmode=C_MODE_FAILSAFE,
    ):
        self._display = display
        self._sensor = sensor
        self._led_g = led_g
        self._led_r = led_r
        self._ctx_control_mode = default_cmode
        self._ctx_gui_state = initial_state.enter()
        self._diagnoser = SensorDiagnoser()
        self._recent_stat = {
            "t": None,
            "rh": None,
            "dp": None,
            "status": None,
            "mode": None,
        }
        return

    def _calculate_dew_point(self, t, rh):
        """
        Calculates dew point from the temperature and relative humidity that are measured by the DHT22 sensor.

        Gamma(t, rh) = (a * t) / (b + rh) + ln(rh / 100)
        dew point temperature = (b * gamma) / (a - gamma)

        Args:
            t: Air temperature that just has been measured by sensor.
            rh: Relative humidity that just has been measured by sensor.

        Return:
            Dew point temperature in Celcius.
        """
        a, b = 17.625, 243.04
        gamma = (a * t) / (b + t) + math.log(rh / 100)
        return (b * gamma) / (a - gamma)

    def _evaluate(self, t, rh):
        """
        Evaluate the final status for current environment, using optimal growth environment condition for fruiting.

        Args:
            t: Air temperature that just has been measured by sensor.
            rh: Relative humidity that just has been measured by sensor.

        Returns:
            OK if the condition met, WARN if not.
        """
        t_ok = self.OPT_ENV["t_min"] <= t <= self.OPT_ENV["t_max"]
        h_ok = self.OPT_ENV["h_min"] <= rh <= self.OPT_ENV["h_max"]
        return self.OK if (t_ok and h_ok) else self.WARN

    def _read_sensor(self):
        """
        Read from DHT22 sensor to acquire temperature, relative-humidity from the current environment.
        This function updates self._recent_stat.
        """
        try:
            self._sensor.measure()
            t = self._sensor.temperature()
            rh = self._sensor.humidity()
            self._ctx_control_mode = self._diagnoser.diagnose_read(t, rh)
            self._recent_stat["t"] = t
            self._recent_stat["rh"] = rh
            self._recent_stat["dp"] = self._calculate_dew_point(t, rh)
            self._recent_stat["status"] = self._evaluate(t, rh)
            self._recent_stat["mode"] = MODE_STR_DICT[self._ctx_control_mode]
        except OSError as e:
            print(f"[ERROR] [Sensor] Read failed: {e}.")
            self._ctx_control_mode = self._diagnoser.diagnose_read_failure()
            fail_count = self._diagnoser.get_read_fail_count()
            if fail_count >= self._diagnoser.MAX_READ_FAIL_COUNT:
                self._recent_stat["status"] = self.ERROR
                self._recent_stat["mode"] = MODE_STR_DICT[self._ctx_control_mode]

        # TODO Check current state type? PROF_SEL doesn't require rendering for every seconds.
        """ 
        Perhaps, move this draw() function call to somewhere out of main loop?
        e.g DASHBOARD -> move calling draw() into read_sensor(), PROFSEL -> move calling draw() to somewhere elses.
        """
        display_data = {"opt_env": self.OPT_ENV, "stat": self._recent_stat}
        if isinstance(self._ctx_gui_state, UIDashboardState):
            self._ctx_gui_state.draw(display_data)

    def _print_json(self):
        msg = {
            "t": self._recent_stat["t"],
            "rh": self._recent_stat["rh"],
            "dp": self._recent_stat["dp"],
            "status": self._recent_stat["status"],
            "cmode": self._recent_stat["mode"],
            "opt_env": self.OPT_ENV,
            "uptime": time.ticks_ms() // 1000,
        }
        print(f"[DEBUG] {json.dumps(msg)}")

    def _update_led(self, now):
        """
        Update LED according to the status.

        Args:
            now: Current time in ms.
        """
        status = self._recent_stat["status"]
        self._led_g.value(status == self.OK)
        if status == self.ERROR:
            self._led_r.value((now // self.BLINK_INTERVAL_MS) % 2)
        else:
            self._led_r.value(status == self.WARN)
        return

    def consume(self, event):
        next_state = self._ctx_gui_state.on_event(event)
        if next_state is not None:  # Then transition to next state
            print(f"[DEBUG] Switching state to {next_state.__class__.__name__}")
            self._ctx_gui_state = next_state.enter()

    def run(self):
        # ==== Main loop ====
        # last_read = current ticks - 2-sec. This will trigger measurement immediately
        last_read = time.ticks_add(time.ticks_ms(), -self.READ_INTERVAL_MS)
        while True:
            now = time.ticks_ms()
            if time.ticks_diff(now, last_read) >= self.READ_INTERVAL_MS:
                last_read = now
                self._read_sensor()
                self._print_json()
            self._update_led(now)
            time.sleep_ms(10)


display = initializer.init_display()
sensor = initializer.init_dht()
leds = initializer.init_leds()
encoder = initializer.init_rotary_encoder()

encoder_clk = encoder["clk"]
encoder_dt = encoder["dt"]
encoder_sw = encoder["sw"]
observer = RotaryEncoderObserver(encoder_clk, encoder_dt)
initializer.configure_irq(
    encoder_clk,
    encoder_dt,
    encoder_sw,
    observer.process_rotate,
    observer.process_button_pushed,
)

initial_gui_state = UIDashboardState(display)
ctx = Context(display, sensor, leds["led_g"], leds["led_r"], initial_gui_state)
observer.subscribe(ctx)

ctx.run()
