from evdev import InputDevice, categorize, ecodes
import requests
import time

last_press_time = 0
COOLDOWN = 0.5
COOLDOWN_VOL = 0.15

POWER_BTN = 0x45
VOL_UP = 0x46
VOL_DOWN = 0x15
PAUSE = 0x40
NEXT = 0x43
BACK = 0x44
FUNC = 0x47
DOWN = 0x07
UP = 0x09
ZERO = 0x16
ONE = 0xc
TWO = 0x18
THREE = 0x5e
FOUR = 0x08
FIVE = 0x1c
SIX = 0x5a
SEVEN = 0x42
EIGHT = 0x52
NINE = 0x4a

dev = InputDevice('/dev/input/event0')

VOL_API = "http://192.168.0.24:5000/volume/"
PLAY_API = "http://192.168.0.24:5000/play/"
PROG_API = "http://192.168.0.24:5000/prog/"
POWER_API = "http://192.168.0.24:5000/power/"
ERROR_API = "http://192.168.0.24:5000/error/"

# At the top of your script
active_button = None

def ir_listener():
    global last_press_time, active_button
    try:
        for event in dev.read_loop():
            if event.type == ecodes.EV_MSC and event.code == ecodes.MSC_SCAN:
                current_time = time.time()
                val = event.value
                
                # 1. Simple Debounce Check (Global)
                # If the same button is pressed within 0.2s, it's almost certainly a hardware repeat
                if val == active_button and (current_time - last_press_time) < 0.2:
                    continue 

                active_button = val
                elapsed = current_time - last_press_time

                # Group 1: Volume
                if val in [VOL_UP, VOL_DOWN]:
                    if elapsed > COOLDOWN_VOL:
                        volume(val)
                        last_press_time = current_time
                
                # Group 2 & 3: Playback, Power, Programs
                # We use a longer cooldown here to prevent accidental double-triggers
                elif val in [PAUSE, NEXT, BACK, POWER_BTN, ZERO, ONE, TWO, THREE]:
                    # Increase COOLDOWN to something like 0.5 or 0.8
                    if elapsed > COOLDOWN:
                        if val == POWER_BTN:
                            power()
                        elif val in [ZERO, ONE, TWO, THREE]:
                            programs(val)
                        else:
                            play_back(val)
                        last_press_time = current_time

    except KeyboardInterrupt:
        requests.get(ERROR_API + "KeyboardInterrupt")

    except Exception as e:
        try:
            requests.get(ERROR_API, params={'msg': str(e)})
        except:
            print("Could not even reach Error API. Check network.")

def power():
    requests.get(POWER_API + "power")

def volume(req):
    if req == VOL_UP:
        requests.get(VOL_API + "up") 
    elif req == VOL_DOWN:
        requests.get(VOL_API + "down")

def play_back(req):
    if req == PAUSE:
        requests.get(PLAY_API + "pause")        
    elif req == NEXT:
        requests.get(PLAY_API + "next")
    elif req == BACK:
        requests.get(PLAY_API + "back")

def programs(req):
    if req == ZERO:
        requests.get(PROG_API + "zero")        
    elif req == ONE:
        requests.get(PROG_API + "one")
    elif req == TWO:
        requests.get(PROG_API + "two")
    else:
        requests.get(PROG_API + "three")

ir_listener()