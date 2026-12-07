#anusha and her team ka code
import spidev
import time
from gpiozero import LED

# Experiment 4: MCP3208 ADC over SPI
# ADC cable -> 2nd socket (CS = CE1),  Switch & Indicator -> 1st socket (LEDs 24, 25)
# On this board: CH0 = pot, CH5 = joystick X, CH4 = joystick Y, CH3 = switch, CH7 = MQ-6
spi = spidev.SpiDev()
spi.open(0, 1)                 # SPI bus 0, CE1
spi.max_speed_hz = 1000000     # 1 MHz
led1, led2 = LED(24), LED(25)


def adc(ch):                   # read one channel (0-7) -> 0..4095
    rx = spi.xfer2([6 | (ch >> 2), (ch & 3) << 6, 0])
    return ((rx[1] & 0x0F) << 8) | rx[2]


def direction(x, y):           # dead zone 1000-3000 = centre
    d = ""
    if y < 1000:
        d += "UP "
    elif y > 3000:
        d += "DOWN "
    if x < 1000:
        d += "LEFT"
    elif x > 3000:
        d += "RIGHT"
    return d or "CENTRE"


try:
    while True:
        pot, x, y, sw, gas = adc(0), adc(5), adc(4), adc(3), adc(7)
        led1.value = pot < 2048            # LED1 ON below 2048
        led2.value = pot >= 2048           # LED2 ON at/above 2048
        print(f"POT={pot} ({pot * 3.3 / 4096:.2f} V)  X={x}  Y={y}  DIR={direction(x, y)}  "
              f"SW={'PRESSED' if sw < 1000 else 'NOT PRESSED'}  GAS={gas}")
        time.sleep(0.5)
except KeyboardInterrupt:
    print("Program Stopped.")
finally:
    spi.close()
