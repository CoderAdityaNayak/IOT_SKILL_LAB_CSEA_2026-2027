# Lab6 contributed by Ankith Suresh Kotian and his team

import RPi.GPIO as G          # GPIO library, kept to match the earlier labs
from smbus import SMBus       # library to talk over I2C
from time import sleep as z   # z(x) means wait x seconds

b = SMBus(1)                  # use I2C bus 1 (GPIO2 = SDA, GPIO3 = SCL)

L = 39                        # LCD address 0x27 (the PCF8574 backpack)
T = 90                        # touch pad address 0x5A (the MPR121)

s = ''                        # text of the keys pressed so far
p = 0                         # which pads were touched last time

# send one byte to the LCD
def w(v, r=0):                # v = data, r = 0 for command, 1 for character
    for n in v & 240, v << 4 & 240:  # split the byte into two 4-bit halves
        b.write_byte(L, n | r | 12)  # send half with backlight (8) and enable ON (4)
        b.write_byte(L, n | r | 8)   # enable OFF, so the LCD reads the data
    z(.002)                           # short wait for the LCD

# LCD start-up: 4-bit mode, 2 lines, display on, clear screen
for c in 51, 50, 40, 12, 1:
    w(c)

# touch pad setup
b.write_i2c_block_data(T, 65, [12, 6] * 12)  # touch limit 12 and release limit 6 for all 12 pads
b.write_byte_data(T, 94, 143)                # switch on all 12 pads

# main loop: runs forever (press Ctrl+C to stop)
while 1:
    m = b.read_word_data(T, 0) & 4095   # read the 12 pad states (1 bit per pad)
    n = m & ~p                          # keep only pads newly touched now
    p = m                               # remember the state for next time

    if n:                               # if some pad was just touched
        # add the pad numbers to the text, keep the last 11 characters
        s = (s + ''.join('%d,' % i for i in range(12) if n >> i & 1))[-11:]
        w(1)                            # clear the LCD

        for c in 'Keys:' + s:           # write "Keys:" and the pressed keys
            w(ord(c), 1)                # send each letter as a character

    z(.05)                              # check the pad 20 times per second
