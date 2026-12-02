#LAB PROGRAM 2 ----- AMRUTHA & TEAM
# IR + BUZZER + LDR ( Light Detection ) + LED 
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

LDR = 27
IR = 14
LED = 24
BUZZER = 12

GPIO.setup(LDR, GPIO.IN)
GPIO.setup(IR, GPIO.IN)
GPIO.setup(LED, GPIO.OUT)
GPIO.setup(BUZZER, GPIO.OUT)

try:
    while True:
        light = GPIO.input(LDR)
        obstacle = GPIO.input(IR)

        if light == 0:
            print("Bright Light")
        else:
            print("Dim Light")

        if obstacle == 0:
            print("Object Detected")
            GPIO.output(BUZZER, GPIO.HIGH)
        else:
            print("NO Object")
            GPIO.output(BUZZER, GPIO.LOW)

        if light == 1:
            GPIO.output(LED, GPIO.HIGH)
        else:
            GPIO.output(LED, GPIO.LOW)

        time.sleep(1)

except KeyboardInterrupt:
    print("Program Stopped")

finally:
    GPIO.cleanup()
