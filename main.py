"""
Mushroom Environment Monitor v0.1 (MicroPython)
ESP32 + DHT22 + SSD1306 OLED Display + 2 LEDs

이후 확장 계획:
    v0.3 Wi-Fi + MQTT로 JSON 발행
    v0.4 LED를 가습기/팬 출력으로 바꾸고 히스테리시스 제어
"""

from rotary import RotaryHandler
from machine import Pin, SoftI2C
from micropython import const
import dht
import time
import math
import json

try:
    import ssd1306
except ImportError:
    ssd1306 = None

# ====Constants====
PIN_DHT = const(4)
PIN_SDA = const(21)
PIN_SCL = const(22)

PIN_LED_GREEN = const(26)
PIN_LED_RED = const(27)

PIN_ROTARY_CLK = const(32)
PIN_ROTARY_DT = const(33)
PIN_ROTARY_SW = const(13)

# ==== Cycles ====
READ_INTERVAL_MS = const(2000)  # Minimal measurement interval, 2-sec
BLINK_INTERVAL_MS = const(300)

# ==== Optimal Growth Environment Profile ====
"""
t_min == Minimum temperature
t_max == Maximum temperature
h_min == Minimum humidity 
h_max == Maximum humidity 
"""
OPT_ENV = {  # Optimal environment conditoin for fruiting
    "name": "STAT",
    "t_min": 19.0,
    "t_max": 22.0,
    "h_min": 85.0,
    "h_max": 95.0,
}

# ==== Status ====
OK, WARN, ERROR = "OK", "WARN", "ERROR"
recent_stat = {"t": None, "rh": None, "dp": None, "status": ERROR}
fail_counts = 0
MAX_FAIL_COUNTS = 3

# ====Initialize hardwares====
sensor = dht.DHT22(Pin(PIN_DHT))  # Init DHT22 sensor
led_g = Pin(PIN_LED_GREEN, Pin.OUT)  # Init green LED
led_r = Pin(PIN_LED_RED, Pin.OUT)  # Init red LED

display = None  # Init ssd1306 dispalay
if ssd1306:
    try:
        i2c = SoftI2C(sda=Pin(PIN_SDA), scl=Pin(PIN_SCL))
        display = ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)
        print("\n[INFO] OLED init succeeded\n")
    except OSError:
        print("\n[INFO] OLED init failed\n")

# Init rotary encoder. Pull-up resistors are included in the encoder
rotary_clk = Pin(PIN_ROTARY_CLK, Pin.IN, Pin.PULL_UP)
rotary_dt = Pin(PIN_ROTARY_DT, Pin.IN, Pin.PULL_UP)
rotary_sw = Pin(PIN_ROTARY_SW, Pin.IN, Pin.PULL_UP)


# ==== Functions ====
def is_valid(t, rh):
    """
    Check if both temperature and relative humidity that were just measured are having valid values.
    That is, this function checks whether both values are in the valid range.

    Args:
        t: Air temperature that just has been measured by sensor.
        rh: Relative humidity that just has been measured by sensor.

    Return:
        True if both t and rh are valid, False on the other hand.
    """
    return -40 < t < 80 and 0 < rh <= 100


def calculate_dew_point(t, rh):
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
    gamma = (a * t) / (b + rh) + math.log(rh / 100)
    return (b * gamma) / (a - gamma)


def evaluate(t, rh):
    """
    Evaluate the final status for current environment, using optimal growth environment condition for fruiting.

    Args:
        t: Air temperature that just has been measured by sensor.
        rh: Relative humidity that just has been measured by sensor.

    Returns:
        OK if the condition met, WARN if not.
    """
    t_ok = OPT_ENV["t_min"] <= t <= OPT_ENV["t_max"]
    h_ok = OPT_ENV["h_min"] <= rh <= OPT_ENV["h_max"]
    return OK if (t_ok and h_ok) else WARN


def read_sensor():
    """
    Read from DHT22 sensor to acquire temperature, relative-humidity from the current environment.
    This function updates recent_stat.
    """
    global fail_counts
    try:
        sensor.measure()
        t = sensor.temperature()
        rh = sensor.humidity()

        if not is_valid(t, rh):
            raise ValueError(
                f"[ERROR] Out of range: Temperautre={t}, Relative Humidity={rh}"
            )
    except (OSError, ValueError) as e:
        fail_counts += 1
        print("[ERROR] Read failed:", e)
        if fail_counts >= MAX_FAIL_COUNTS:
            recent_stat["status"] = ERROR
        return

    fail_counts = 0
    recent_stat["t"] = t
    recent_stat["rh"] = rh
    recent_stat["dp"] = calculate_dew_point(t, rh)
    recent_stat["status"] = evaluate(t, rh)


def print_json():
    msg = {
        "t": recent_stat["t"],
        "rh": recent_stat["rh"],
        "dp": recent_stat["dp"],
        "status": recent_stat["status"],
        "opt_env": OPT_ENV,
        "uptime": time.ticks_ms() // 1000,
    }
    print(f"[DEBUG] {json.dumps(msg)}")


def draw_display():
    if display is None:
        return
    display.fill(0)
    display.text("{}: [{}]".format(OPT_ENV["name"], recent_stat["status"]), 0, 0)
    display.text("Temp: {:.1f} C".format(recent_stat["t"]), 0, 16)
    display.text("R-humid: {:.1f} %".format(recent_stat["rh"]), 0, 28)
    display.text("Dew-p: {:.1f} C".format(recent_stat["dp"]), 0, 40)
    display.show()


def update_led(now):
    """
    Update LED according to the status.

    Args:
        now: Current time in ms.
    """
    status = recent_stat["status"]
    led_g.value(status == OK)
    if status == ERROR:
        led_r.value((now // BLINK_INTERVAL_MS) % 2)
    else:
        led_r.value(status == WARN)
    return


# ==== Define IRQ for rotary encoder ====
rotary_handler = RotaryHandler(rotary_clk, rotary_dt)
counter = rotary_handler.get_counter()

# ==== Main loop ====
# last_read = current ticks - 2-sec. This will trigger measurement immediately
last_read = time.ticks_add(time.ticks_ms(), -READ_INTERVAL_MS)
while True:
    now = time.ticks_ms()
    if time.ticks_diff(now, last_read) >= READ_INTERVAL_MS:
        last_read = now
        read_sensor()
        print_json()
        draw_display()
    update_led(now)
    time.sleep_ms(10)
    if counter != rotary_handler.get_counter():
        counter = rotary_handler.get_counter()
        print(f"[DEBUG] Rotary encoder counter = {counter}")
