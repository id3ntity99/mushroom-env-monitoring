from machine import Pin, SoftI2C
import time
import dht

PIN_DHT = const(4)  # GPIO constants
PIN_SDA = const(21)
PIN_SCL = const(22)
PIN_LED_GREEN = const(26)
PIN_LED_RED = const(27)
PIN_ROTARY_CLK = const(32)
PIN_ROTARY_DT = const(33)
PIN_ROTARY_SW = const(13)


def init_dht():
    sensor = dht.DHT22(Pin(PIN_DHT))  # Init DHT22 sensor
    time.sleep(2)
    return sensor


def init_leds():
    led_g = Pin(PIN_LED_GREEN, Pin.OUT)  # Init green LED
    led_r = Pin(PIN_LED_RED, Pin.OUT)  # Init red LED
    return {"led_g": led_g, "led_r": led_r}


def init_rotary_encoder():
    # Init rotary encoder. Pull-up resistors are included in the encoder
    rotary_clk = Pin(PIN_ROTARY_CLK, Pin.IN, Pin.PULL_UP)
    rotary_dt = Pin(PIN_ROTARY_DT, Pin.IN, Pin.PULL_UP)
    rotary_sw = Pin(PIN_ROTARY_SW, Pin.IN, Pin.PULL_UP)
    return {"clk": rotary_clk, "dt": rotary_dt, "sw": rotary_sw}


def init_display():
    try:
        import ssd1306
    except ImportError:
        ssd1306 = None
    if ssd1306:
        try:
            i2c = SoftI2C(
                sda=Pin(PIN_SDA),
                scl=Pin(PIN_SCL),
            )
            return ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)
        except Exception as e:
            print("\n[INFO] OLED init failed...\n")


def configure_irq(
    clk,
    dt,
    sw,
    rotation_callback,
    btn_pushed_callback,
):
    dt.irq(
        trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING,
        handler=rotation_callback,
    )
    clk.irq(
        trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING,
        handler=rotation_callback,
    )
    sw.irq(trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING, handler=btn_pushed_callback)
