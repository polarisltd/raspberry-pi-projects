# Switching LED Christmas Lights with a Raspberry Pi

This guide covers the Fotek SSR-25 DA and better alternatives for small LED loads.

> ⚠️ Every part that carries 230 V must go in a closed enclosure with a fuse in the live line. Never run mains through a breadboard or Dupont jumper wires.

## Short answer

The SSR-25 DA **can** switch LED Christmas lights, but **only on the 230 V AC side**. Small LED strings often **glow when off or flicker when on**. A mechanical relay module or a smart plug usually works better.

---

## Does the SSR-25 DA work with your lights?

| How your lights are powered | Does the SSR-25 DA work? |
|---|---|
| Plug straight into a 230 V socket, or have a plug-in adapter | ✅ Switch the 230 V side (see the caveats below) |
| Low-voltage DC adapter (e.g. 24 V or 31 V DC), switching the DC side | ❌ The SSR only switches AC. Switch the 230 V side of the adapter instead. |
| Battery or USB powered | ❌ Use a logic-level MOSFET module |

---

## Why small LED loads cause trouble

1. **Glowing when off.** The relay's internal TRIAC and snubber let a few mA flow even when it's off. A heater doesn't notice, but LEDs glow faintly or flicker.
2. **Flickering when on.** The TRIAC needs a minimum current to stay switched on. A typical LED string uses **3–10 W**, which is only about **15–45 mA at 230 V**. That can be below the threshold.

**Rule of thumb:** a total load of **20 W or more** usually switches cleanly. A single small string often doesn't.

---

## Better options

### 1. Mechanical relay module (recommended)
- A 5 V, opto-isolated, 1-channel module rated **10 A 250 V AC**. Cheap and common.
- It **fully breaks the circuit**, so there's no glowing and no minimum load.
- The click doesn't matter for lights you switch a few times a day.

| Relay module | Pi 3 B+ physical pin |
|---|---|
| VCC | Pin 2 (5 V) |
| GND | Pin 6 (GND) |
| IN | Pin 11 (GPIO17) |

Mains side: **live → COM**, **NO → lights' live**, and neutral goes straight to the lights.

Many modules are **active-LOW**: they switch on when IN is pulled to GND.

```python
from gpiozero import OutputDevice
lights = OutputDevice(17, active_high=False, initial_value=False)
lights.on()
```

### 2. Keep the SSR and add a dummy load
- Put a small load **in parallel** with the lights: a resistor rated for mains, or a small incandescent bulb.
- It soaks up the leakage current and keeps the TRIAC stable.
- The downside is constant power use and heat. It works, but it's less tidy.

### 3. Smart plug (safest)
- A Shelly plug, or any Tasmota or Zigbee plug: **no mains wiring at all**.
- The Pi 3 B+ controls it over Wi-Fi.

```bash
# Shelly Plug (Gen2+) local HTTP API
curl "http://<plug-ip>/rpc/Switch.Set?id=0&on=true"
curl "http://<plug-ip>/rpc/Switch.Set?id=0&on=false"
```

Tasmota plugs can be controlled the same way over MQTT or HTTP (`/cm?cmnd=Power%20On`).

---

## Scheduling (for example, 16:00–23:00)

### Option A: gpiozero `TimeOfDay`
```python
from datetime import time
from signal import pause
from gpiozero import OutputDevice, TimeOfDay

lights = OutputDevice(17, active_high=False, initial_value=False)
schedule = TimeOfDay(time(16, 0), time(23, 0), utc=False)

lights.source = schedule   # lights follow the schedule automatically
pause()
```

### Option B: cron
```bash
crontab -e
0 16 * * *  /usr/bin/python3 /home/pi/lights.py on
0 23 * * *  /usr/bin/python3 /home/pi/lights.py off
```

Check the Pi's time zone first with `timedatectl`. Set it with `sudo timedatectl set-timezone Europe/Riga`.

---

## Choosing an option

| Situation | Best choice |
|---|---|
| One or two small LED strings | Mechanical relay module or smart plug |
| Large total load (20 W or more) | SSR-25 DA is fine |
| Silent switching or frequent toggling | SSR plus a dummy load |
| No mains wiring wanted | Smart plug |
| DC or battery LED strings | MOSFET module |

## Safety checklist
- [ ] Mains is unplugged while you wire
- [ ] Only live passes through the relay; neutral goes straight to the lights
- [ ] Fuse is in the live line
- [ ] Closed enclosure with cable strain relief
- [ ] Proper ferrules or crimp terminals, not jumper pins
- [ ] Control circuit tested with mains disconnected
