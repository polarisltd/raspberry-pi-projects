# Fotek SSR-25 DA Solid-State Relay with a Raspberry Pi 3 B+

> ⚠️ **Mains voltage can kill.** The load side of this relay carries 230 V AC. Wire it only with the power unplugged. Put everything in a closed enclosure with no exposed metal, add a fuse, and don't run mains through a breadboard or Dupont jumper wires. If you're not confident with mains wiring, have an electrician check it before you plug it in.

## What it is

| | |
|---|---|
| Type | Solid-state relay (SSR): no moving contacts and no clicking. Inside, an optocoupler drives a TRIAC. |
| Code "DA" | **D**C control → **A**C load |
| Control input (terminals 3 +, 4 −) | **3–32 V DC**, about 7–15 mA. The LED on the front lights when the input is on. |
| Load side (terminals 1 ~, 2 ~) | **24–380 V AC**, rated **25 A** |
| Switching | Zero-cross: it turns on when the AC voltage crosses zero, which keeps electrical noise down |
| Isolation | Optical: the Pi side never touches mains |

### Real-world limits (important)
- **It only switches AC.** It can't switch a DC load such as an LED strip, a 12 V pump or a DC motor. For those, use a MOSFET module.
- **Many "Fotek" SSRs sold online are clones.** Their actual safe current is often well below 25 A. Assume **10 A at most** unless you know the relay is genuine.
- **It gets hot.** The relay drops about 1–1.6 V while conducting, which means roughly 1.5 W of heat per amp. Above about **2–3 A**, bolt it to a metal heatsink with thermal paste.
- **It leaks current when off.** A few mA still flows, which can make LED bulbs glow faintly and makes a multimeter show voltage on an "off" load.
- **It usually fails stuck ON.** That's why a fuse and, for heaters, a thermal cutoff are essential.

**Good loads:** heaters, kettles, incandescent or halogen lamps, soldering stations, 3D-printer heated beds (AC).
**Poor loads:** small LED bulbs (they glow when off), big motors and transformers (inrush current), anything DC.

---

## Control wiring to the Pi 3 B+

### Option A: direct from GPIO (simplest, usually works)

| SSR terminal | Pi 3 B+ physical pin |
|---|---|
| **3 (+)** | Pin 11 (GPIO17) |
| **4 (−)** | Pin 9 (GND) |

The Pi's GPIO outputs 3.3 V, which is just above the SSR's 3 V minimum. Most units switch reliably at that level, but some clones flicker or won't turn on. The input also draws close to the GPIO's comfortable current limit.

### Option B: transistor driver from 5 V (recommended)

This gives the SSR a solid 5 V input and takes the load off the GPIO pin.

```
Pi pin 2 (5V) ───────────────► SSR 3 (+)
                               SSR 4 (−) ──► Collector
                                            NPN (2N2222 / BC547)
Pi pin 11 (GPIO17) ──[ 1 kΩ ]──► Base
Pi pin 9  (GND) ────────────► Emitter
```

When GPIO17 goes **HIGH**, the transistor conducts and the SSR turns **ON**. The logic isn't inverted. A logic-level N-MOSFET such as the 2N7000 works in place of the NPN transistor; with a MOSFET, add a 100 kΩ pull-down resistor from the gate to GND.

### Default state at boot
GPIO17 starts as an input with a pull-down, so the SSR stays **OFF** while the Pi boots. Avoid GPIO pins that start HIGH by default (GPIO 0–8 have pull-ups), or the load may switch on briefly during boot.

---

## Load (mains) wiring

The SSR switches the **live (L)** wire only, in series with the load:

```
Mains L (brown) ──[ FUSE ]──► SSR 1 ~      SSR 2 ~ ──► Load L
Mains N (blue) ─────────────────────────────────────► Load N
Mains PE (green/yellow) ────────────────────────────► Load earth / metal enclosure / heatsink
```

- **Live and neutral must never both go to the SSR terminals.** Neutral bypasses the relay entirely.
- Choose a fuse rating that suits the load and the wire size, for example 10 A for a 2 kW heater on 1.5 mm² wire.
- Use crimped ferrules or ring/fork terminals under the screws, never bare twisted strands or jumper pins.
- Earth the heatsink.

---

## Software (Python, gpiozero)

### On/off test
```python
from time import sleep
from gpiozero import OutputDevice

ssr = OutputDevice(17, active_high=True, initial_value=False)

ssr.on();  print("ON");  sleep(3)
ssr.off(); print("OFF")
```

### Thermostat with your MCP9808

This combines the earlier sensor guide with the relay to make a heater controller. It uses **hysteresis** so the relay doesn't switch on and off rapidly around the setpoint.

```python
import time, signal, sys
import board, adafruit_mcp9808
from gpiozero import OutputDevice

SETPOINT  = 22.0   # °C
HYST      = 0.5    # switches ON below 21.5, OFF above 22.5
MAX_TEMP  = 35.0   # safety cutoff
MIN_CYCLE = 30     # seconds between switches (protects the load)

sensor = adafruit_mcp9808.MCP9808(board.I2C())
heater = OutputDevice(17, active_high=True, initial_value=False)
last_switch = 0

def shutdown(*_):
    heater.off()
    sys.exit(0)

signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

while True:
    try:
        t = sensor.temperature
    except OSError:
        heater.off()          # fail safe: no reading means heater off
        time.sleep(2)
        continue

    now = time.monotonic()
    if t >= MAX_TEMP:
        heater.off()
    elif now - last_switch >= MIN_CYCLE:
        if t < SETPOINT - HYST and not heater.value:
            heater.on();  last_switch = now
        elif t > SETPOINT + HYST and heater.value:
            heater.off(); last_switch = now

    print(f"{t:6.2f} °C  heater={'ON' if heater.value else 'off'}")
    time.sleep(1)
```

**Design points:**
- **Fail safe:** any sensor error, crash or `systemctl stop` turns the heater off.
- **Software isn't enough protection by itself.** Because SSRs fail stuck ON, add a hardware **thermal cutoff** (a bimetal thermostat or thermal fuse) in series with the heater.
- Run the script as a `systemd` service with `Restart=always`. The Pi 3 B+ has a hardware watchdog (`dtparam=watchdog=on`), which reboots the Pi if it hangs.
- For finer temperature control, swap the on/off hysteresis for **time-proportional PID**: switch the heater on for X seconds out of every 10-second window. Zero-cross SSRs are well suited to this.

---

## Checklist before you power it up
- [ ] Mains is unplugged while you wire
- [ ] Only live passes through the SSR (terminals 1 and 2); neutral goes straight to the load
- [ ] Fuse is in the live line
- [ ] Heatsink is fitted if the load is over about 2–3 A, and it's earthed
- [ ] Closed enclosure, with cable strain relief and no exposed terminals
- [ ] Control wires are properly secured, not Dupont pins under the screws
- [ ] The control circuit has been tested with the mains disconnected (the SSR LED toggles)
- [ ] Hardware thermal cutoff is fitted for heater loads
