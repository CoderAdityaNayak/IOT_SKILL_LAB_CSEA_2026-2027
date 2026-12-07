#Akshatha and team
import RPi.GPIO as G
import time
import os

G.setwarnings(False)
G.setmode(G.BCM)

G.setup([10, 9], G.IN)
G.setup([24, 25], G.OUT)

a = b = -1

try:
    while True:
        k1, k2 = G.input(10), G.input(9)

        G.output(24, k1)
        G.output(25, k2)

        if (k1, k2) != (a, b):
            os.system("clear")

            print("=" * 60 + "\n SWITCH-LED STATUS\n" + "=" * 60)
            print("+-----------+-----------+-----------+-----------+")
            print("| DEVICE    | STATUS    | DEVICE    | STATUS    |")
            print("+-----------+-----------+-----------+-----------+")
            print(f"| Switch 1  | {'PRESSED' if k1 else 'RELEASED':<9} | LED 1     | {'ON' if k1 else 'OFF':<9} |")
            print(f"| Switch 2  | {'PRESSED' if k2 else 'RELEASED':<9} | LED 2     | {'ON' if k2 else 'OFF':<9} |")
            print("+-----------+-----------+-----------+-----------+")
            print("\nPress Ctrl+C to Exit")

        a, b = k1, k2
        time.sleep(0.05)

except KeyboardInterrupt:
    G.cleanup()
