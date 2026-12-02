#LAB PROGRAM 3 CONTRIBUTED BY ADYA R NAYAK AND TEAM
# ULTRASONIC SENSOR + BUZZER 

import RPi.GPIO as G
import time, statistics
G.setmode(G.BCM)
G.setwarnings(False)

T,E,B,L1,L2 = 16,12,24,14,15
G.setup(T,G.OUT)
G.setup(E,G.IN)
G.setup([B,L1,L2],G.OUT)

def distance():
    G.output(T,0)
    time.sleep(.000002)
    G.output(T,1)
    time.sleep(.00001)
    G.output(T,0)

    start=time.monotonic()
    while not G.input(E):
        if time.monotonic()-start>.03: return None
    s=time.monotonic()

    while G.input(E):
        if time.monotonic()-s>.03: return None
    return (time.monotonic()-s)*17150

try:
    while True:
        r=[d for _ in range(5) if (d:=distance()) is not None and 2<=d<=400]
        if not r:
            print("No echo detected")
            G.output([B,L1,L2],0)
            continue

        d=statistics.median(r)
        print("Distance: %.2f cm"%d)

        if d<20:
            G.output(L1,1); G.output(L2,0)
            print("WARNING: OBJECT TOO CLOSE")
            G.output(B,1); time.sleep(.06); G.output(B,0)
            time.sleep(max(.02,min(.74,d/40-.06)))

        elif d<=50:
            G.output(L1,1); G.output(L2,1); G.output(B,0)
            print("OPTIMAL DISTANCE")
            time.sleep(.1)
        else:
            G.output(L1,0); G.output(L2,1); G.output(B,0)
            print("OBJECT TOO FAR")
            time.sleep(.1)

except KeyboardInterrupt:
    print("Program stopped")
finally:
    G.cleanup()
