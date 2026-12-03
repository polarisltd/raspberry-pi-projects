# main.py: Raspberry Pi Pico H + Fotek SSR-25 DA lamp effects (MicroPython)
#
# Modes (press the BOOTSEL button to cycle):
#   0 wave   - smooth "breathing" between V_MIN and V_MAX (RMS-equivalent volts)
#   1 blink  - on/off blinking that speeds up, then slows down, and repeats
#   2 on     - steady full power
#   3 off    - lamp off
#
# How it works: the SSR-25 DA is a ZERO-CROSS relay, so it cannot cut part of a
# mains cycle (no phase dimming). Instead we use cycle skipping with a sigma-delta
# spread: every mains cycle (20 ms at 50 Hz) we decide ON or OFF so that the
# average power matches the target. That works for incandescent/halogen lamps.
# Do NOT use wave mode with non-dimmable LED lamps or plug-in adapters.

import math
import time
import rp2
from machine import Pin, Timer

# Configuration
SSR_PIN        = 15        # GP15 = physical pin 20
MAINS_V        = 230.0     # Latvia/EU mains
MAINS_HZ       = 50

V_MIN          = 100.0     # wave lower limit (RMS-equivalent volts)
V_MAX          = 230.0     # wave upper limit
WAVE_PERIOD_MS = 8000      # one full up-and-down breath

BLINK_SLOW_MS  = 2000      # slowest on/off interval
BLINK_FAST_MS  = 150       # fastest on/off interval (keep >= 100 ms)
BLINK_FACTOR   = 0.85      # interval multiplier per blink while speeding up

START_MODE     = 0
USE_WATCHDOG   = False     # True for unattended use (False while developing in Thonny)

# Hardware
ssr = Pin(SSR_PIN, Pin.OUT, value=0)
led = Pin("LED", Pin.OUT, value=0)   # onboard LED mirrors the SSR state

# Sigma-delta cycle-skipping driver (runs once per mains cycle)
_duty = 0.0
_acc = 0.0

def _tick(_t):
    global _acc
    _acc += _duty
    if _acc >= 1.0:
        _acc -= 1.0
        ssr.value(1)
        led.value(1)
    else:
        ssr.value(0)
        led.value(0)

def set_duty(d):
    """Fraction of mains cycles that are ON, 0.0 to 1.0 (proportional to lamp power)."""
    global _duty
    _duty = 0.0 if d < 0.0 else (1.0 if d > 1.0 else d)

def set_vrms(v):
    """Set the RMS-equivalent voltage. Power scales with V^2, so duty = (V / Vmains)^2."""
    set_duty((v / MAINS_V) ** 2)

# Effects
def wave_update(now_ms):
    phase = (now_ms % WAVE_PERIOD_MS) / WAVE_PERIOD_MS
    s = 0.5 - 0.5 * math.cos(2 * math.pi * phase)        # 0 -> 1 -> 0, smooth ends
    set_vrms(V_MIN + (V_MAX - V_MIN) * s)

class BlinkRamp:
    def __init__(self):
        self.reset()

    def reset(self):
        self.interval = BLINK_SLOW_MS
        self.speeding_up = True
        self.on = False
        self.next = time.ticks_ms()

    def update(self, now_ms):
        if time.ticks_diff(now_ms, self.next) < 0:
            return
        self.on = not self.on
        set_duty(1.0 if self.on else 0.0)
        if not self.on:                                    # one full blink done
            if self.speeding_up:
                self.interval = int(self.interval * BLINK_FACTOR)
                if self.interval <= BLINK_FAST_MS:
                    self.interval, self.speeding_up = BLINK_FAST_MS, False
            else:
                self.interval = int(self.interval / BLINK_FACTOR)
                if self.interval >= BLINK_SLOW_MS:
                    self.interval, self.speeding_up = BLINK_SLOW_MS, True
        self.next = time.ticks_add(now_ms, self.interval)

MODES = ("wave", "blink", "on", "off")

# Main loop
def main():
    mode = START_MODE
    blink = BlinkRamp()
    timer = Timer(mode=Timer.PERIODIC, freq=MAINS_HZ, callback=_tick)
    wdt = None
    if USE_WATCHDOG:
        from machine import WDT
        wdt = WDT(timeout=3000)          # a hung loop resets the Pico, so the SSR goes OFF

    was_pressed = False
    print("Mode:", MODES[mode])
    try:
        while True:
            now = time.ticks_ms()

            pressed = rp2.bootsel_button() == 1
            if pressed and not was_pressed:
                mode = (mode + 1) % len(MODES)
                blink.reset()
                print("Mode:", MODES[mode])
            was_pressed = pressed

            if mode == 0:
                wave_update(now)
            elif mode == 1:
                blink.update(now)
            elif mode == 2:
                set_duty(1.0)
            else:
                set_duty(0.0)

            if wdt:
                wdt.feed()
            time.sleep_ms(20)
    finally:                             # Ctrl+C, an exception or Stop in Thonny: lamp OFF
        timer.deinit()
        set_duty(0.0)
        ssr.value(0)
        led.value(0)

main()
