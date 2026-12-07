import time
import RPi.GPIO as GPIO

# ---------- Settings ----------
SCK, MOSI, MISO, RST, CS = 4, 2, 3, 15, 18   # RFID pins
SDA, SCL = 10, 9                              # DAC pins
DAC_ADDR = 0x60                               # try 0x61 or 0x62 if the DAC doesn't respond
BLOCK = 4                                     # tag block where the name is stored
KEY = [0xFF] * 6                              # default tag password

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(SCK, GPIO.OUT, initial=0)
GPIO.setup(MOSI, GPIO.OUT, initial=0)
GPIO.setup(CS, GPIO.OUT, initial=1)
GPIO.setup(RST, GPIO.OUT, initial=0)
GPIO.setup(MISO, GPIO.IN)

# ---------- Talking to the RFID chip ----------
def spi_byte(byte_out):                       # send 1 byte, get 1 byte back
    byte_in = 0
    for i in range(7, -1, -1):
        GPIO.output(MOSI, (byte_out >> i) & 1)
        GPIO.output(SCK, 1)
        byte_in = (byte_in << 1) | GPIO.input(MISO)
        GPIO.output(SCK, 0)
    return byte_in

def write_reg(reg, value):                    # write a value into a chip register
    GPIO.output(CS, 0)
    spi_byte((reg << 1) & 0x7E)
    spi_byte(value)
    GPIO.output(CS, 1)

def read_reg(reg):                            # read a value from a chip register
    GPIO.output(CS, 0)
    spi_byte(((reg << 1) & 0x7E) | 0x80)
    value = spi_byte(0)
    GPIO.output(CS, 1)
    return value

# Start the chip: reset, set timer, turn antenna ON
GPIO.output(RST, 1)
time.sleep(0.05)
for reg, value in [(1, 0x0F), (0x2A, 0x8D), (0x2B, 0x3E), (0x2D, 30),
                   (0x2C, 0), (0x15, 0x40), (0x11, 0x3D), (0x14, 0x83)]:
    write_reg(reg, value)
    time.sleep(0.05)

# ---------- Talking to the tag ----------
def talk(data, cmd=0x0C, bits=0):             # send bytes to tag, return its reply
    write_reg(0x02, 0xF7)
    write_reg(0x04, 0x7F)
    write_reg(0x0A, 0x80)                     # clear the FIFO
    write_reg(0x01, 0)
    write_reg(0x0D, bits)
    for b in data:
        write_reg(0x09, b)                    # put data in the FIFO
    write_reg(0x01, cmd)
    if cmd == 0x0C:
        write_reg(0x0D, bits | 0x80)          # start sending
    for _ in range(2000):                     # wait for reply or timeout
        if read_reg(0x04) & 0x31:
            break
    if not (read_reg(0x04) & 0x30) or (read_reg(0x06) & 0x1B):
        return None                           # no reply or error
    count = read_reg(0x0A)
    return [read_reg(0x09) for _ in range(count)]

def talk_crc(data, cmd=0x0C, bits=0):         # same as talk, but adds 2 CRC bytes
    write_reg(0x01, 0)
    write_reg(0x05, 4)
    write_reg(0x0A, 0x80)
    for b in data:
        write_reg(0x09, b)
    write_reg(0x01, 3)                        # chip calculates the CRC
    time.sleep(0.01)
    crc = [read_reg(0x22), read_reg(0x21)]
    return talk(data + crc, cmd, bits)

def halt():                                   # put tag to sleep
    talk_crc([0x50, 0])
    write_reg(0x08, 0)

def find_tag():                               # returns (uid, can_read_name)
    if talk([0x52], bits=7) is None:
        return None, False                    # no tag nearby
    uid = []
    for level in (0x93, 0x95):                # tags have a 4-byte or 7-byte UID
        r = talk([level, 0x20])
        if not r or len(r) != 5:
            return None, False
        talk_crc([level, 0x70] + r)           # select the tag
        if r[0] == 0x88:
            uid += r[1:4]                     # 0x88 = more UID bytes coming
        else:
            uid += r[:4]
            break
    talk([0x60, BLOCK] + KEY + r[:4], cmd=0x0E)   # log in to the block
    if read_reg(0x08) & 8:
        return uid, True                      # login worked
    halt()
    return uid, False                         # login failed

def read_name():
    r = talk_crc([0x30, BLOCK])               # read the 16 bytes of the block
    if not r:
        return ""
    name = bytes(r[:16]).split(b"\0")[0].decode("ascii", "ignore")
    if name.isprintable():
        return name
    return ""

def write_name(name):
    talk_crc([0xA0, BLOCK])                   # "I want to write this block"
    data = name.encode()[:16].ljust(16, b"\0")
    talk_crc(list(data))

# ---------- DAC (MCP4725) over I2C ----------
def line(pin, value):                         # 1 = let line float high, 0 = pull low
    if value:
        GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    else:
        GPIO.setup(pin, GPIO.OUT)
        GPIO.output(pin, 0)

def dac(value):                               # value 0-4095 = LED brightness
    line(SDA, 1); line(SCL, 1); line(SDA, 0); line(SCL, 0)       # start
    for byte in (DAC_ADDR << 1, value >> 8, value & 0xFF):
        for i in range(7, -1, -1):
            line(SDA, (byte >> i) & 1)
            line(SCL, 1)
            line(SCL, 0)
        line(SDA, 1); line(SCL, 1); line(SCL, 0)                 # skip ACK bit
    line(SDA, 0); line(SCL, 1); line(SDA, 1)                     # stop

# ---------- Main program ----------
name = input("Name to write on tag (press Enter to skip): ")
if name:
    print("Hold the tag on the reader...")
    uid, can_store = None, False
    while not uid:
        uid, can_store = find_tag()
        time.sleep(0.1)
    if can_store:
        write_name(name)
        print("Saved:", read_name())
        halt()
    else:
        print("This tag can't store a name. UID:", bytes(uid).hex())

print("Scanning... (press Stop to quit)")
fade = list(range(0, 4096, 256)) + list(range(3840, 0, -256))    # up, then down
try:
    while True:
        for level in fade:
            uid, can_read = find_tag()
            if uid:
                who = ""
                if can_read:
                    who = read_name()
                    halt()
                if who:
                    print("GRANTED:", who, "| UID:", bytes(uid).hex())
                    dac(4095)                 # bright = granted
                else:
                    print("DENIED (no name on tag) | UID:", bytes(uid).hex())
                    dac(600)                  # dim = denied
                time.sleep(2)
            dac(level)                        # keep fading
except KeyboardInterrupt:
    pass

dac(0)
GPIO.cleanup()
