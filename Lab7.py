#LAB 7 ===> Anusha and Team
# RELAY
from smbus import SMBus
from gpiozero import OutputDevice
import time

# Experiment 7: BH1750 light sensor (I2C) + active-LOW relay
# Relay cable  -> 2nd socket on the top edge (Din = GPIO 10)
# BH1750 cable -> far-right socket on the top edge (SDA = GPIO 2, SCL = GPIO 3)
relay = OutputDevice(10, active_high=False, initial_value=False)  # active-LOW, starts OFF
bus = SMBus(1)
ADDR = 0x23                    # BH1750 I2C address
LUX_ON, LUX_OFF = 100, 150     # hysteresis band: ON below 100, OFF above 150

try:
    while True:
        try:
            d = bus.read_i2c_block_data(ADDR, 0x10, 2)   # continuous high-res mode
        except OSError:                              # one failed read -> try again
            print("Sensor read error, retrying...")
            time.sleep(0.5)
            continue
        lux = (d[0] * 256 + d[1]) / 1.2              # raw / 1.2 = lux
        if lux < LUX_ON:
            relay.on()                               # dark -> relay ON
        elif lux > LUX_OFF:
            relay.off()                              # bright -> relay OFF
        print(f"Light = {lux:.1f} lux   Relay = {'ON' if relay.value else 'OFF'}")
        time.sleep(1)
except KeyboardInterrupt:
    print("Program Stopped.")
finally:
    relay.off()
    bus.close()
