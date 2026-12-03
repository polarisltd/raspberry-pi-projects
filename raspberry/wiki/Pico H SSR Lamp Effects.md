# Raspberry Pi Pico H + Fotek SSR-25 DA: Lamp Wave and Blink Effects

> ⚠️ **230 V can kill.** Wire everything with the mains unplugged. Mains parts go in a closed enclosure with a fuse in the live line and crimped ferrules on the wire ends. The Pico and breadboard stay on the low-voltage side only.

## 1. What's possible with this relay

The SSR-25 DA is a **zero-cross** relay. It can only switch on when the AC voltage crosses zero, so it **can't do phase-angle dimming**, which is what a wall dimmer does to lower the voltage within each cycle.

Instead, the code uses **cycle skipping**: it switches whole 20 ms mains cycles on or off, spreads them evenly with a sigma-delta method, and so controls the **average power**:

| Target (RMS-equivalent) | Cycles ON (= power) |
|---|---|
| 230 V | 100 % |
| 180 V | 61 % |
| 140 V | 37 % |
| 100 V | 19 % |

(Power scales with V², so duty = (V / 230)².)

| Lamp type | Wave mode | Blink mode |
|---|---|---|
| Incandescent / halogen, 40 W or more | ✅ Works. The filament's heat smooths out the skipped cycles. | ✅ |
| Small incandescent, under 25 W | ⚠️ Visible flicker at low levels | ✅ |
| Non-dimmable LED bulb | ❌ Flickers and can damage the LED driver | ✅ (with an LED bulb, the relay's leakage may cause a faint glow when off) |
| LED string with a plug-in adapter | ❌ | ⚠️ Adapters don't like rapid switching. Keep intervals at 1 s or longer. |

At **100 V (19 %)**, only about 1 cycle in 5 is on, so even a halogen bulb shows some flicker. If it bothers you, raise `V_MIN` to 130–150.

**Advantage over a mechanical relay:** an SSR has no contacts to wear out, so it can blink thousands of times a day indefinitely.

---

## 2. Wiring

### Pico H pins used

| Pico H physical pin | Signal |
|---|---|
| **20** | GP15 → SSR control |
| **18** (or 23, 38) | GND |
| **39** | VSYS (~5 V when powered from USB) |
| BOOTSEL button | Mode select (read in software) |
| Onboard LED | Shows the SSR state |

### Option A: transistor driver (recommended)

The Pico's GPIO outputs **3.3 V at 12 mA at most**. That's only just above the SSR's 3 V minimum, and some clones won't switch reliably at that level. Driving the SSR with 5 V through an NPN transistor fixes this:

```
Pico pin 39 (VSYS ≈5V) ───────────────► SSR 3 (+)
                                        SSR 4 (−) ──► C ┐
Pico pin 20 (GP15) ──[ 1 kΩ ]──┬──────────────────► B  ├ BC547 / 2N2222 (NPN)
                             [10 kΩ]                    │
Pico pin 18 (GND) ─────────────┴──────────────────► E  ┘
```

- **1 kΩ** limits the base current.
- **10 kΩ** from base to GND keeps the SSR **OFF** while the Pico boots or resets.
- GP15 HIGH turns the SSR ON (normal logic).

### Option B: direct connection (quick test)

| SSR | Pico H |
|---|---|
| 3 (+) | Pin 20 (GP15) |
| 4 (−) | Pin 18 (GND) |

If the SSR's LED lights and the lamp switches reliably, this is enough for a lamp.

### Mains side

```
Mains L (brown) ──[ FUSE 2–4 A ]──► SSR 1 ~     SSR 2 ~ ──► Lamp socket L
Mains N (blue) ─────────────────────────────────────────► Lamp socket N
Mains PE (green/yellow) ────────────────────────────────► Lamp earth (if it has one)
```

- **Only live goes through the SSR.** Neutral goes straight to the lamp. Never put both L and N on SSR terminals: that's a short circuit the moment you plug it in.
- With a lamp of up to about 200 W (under 1 A), the SSR doesn't need a heatsink.
- Power the Pico from an ordinary USB phone charger. Nothing on the low-voltage side should ever touch the 230 V wiring.

---

## 3. Software setup

1. Hold **BOOTSEL** while plugging the Pico into USB. It appears as a drive called `RPI-RP2`.
2. Download the MicroPython **.uf2** file for the **Raspberry Pi Pico** (not the Pico W) from micropython.org and drag it onto that drive.
3. Open **Thonny**, select the *MicroPython (Raspberry Pi Pico)* interpreter, and save `main.py` **to the Pico**. It then runs automatically every time the Pico powers up.
4. **Test without mains first:** watch the onboard LED and the SSR's red LED.

### Modes (press BOOTSEL to switch)

| # | Mode | What it does |
|---|---|---|
| 0 | **wave** | Smoothly "breathes" from `V_MIN` to `V_MAX` and back, one breath every `WAVE_PERIOD_MS` |
| 1 | **blink** | Blinks fully on and off. Each blink is 15 % faster, down to 150 ms, then it slows back down to 2 s, and repeats. |
| 2 | **on** | Steady full brightness |
| 3 | **off** | Off |

### Settings to adjust (top of `main.py`)

| Setting | Default | Notes |
|---|---|---|
| `V_MIN` / `V_MAX` | 100 / 230 | Wave range. Raise `V_MIN` to reduce flicker. |
| `WAVE_PERIOD_MS` | 8000 | Breath speed |
| `BLINK_SLOW_MS` / `BLINK_FAST_MS` | 2000 / 150 | Blink speed range (keep the fast value at 100 ms or more) |
| `BLINK_FACTOR` | 0.85 | How quickly the blinking speeds up or slows down |
| `START_MODE` | 0 | Mode at power-up |
| `USE_WATCHDOG` | False | Set to True for unattended use. With the watchdog on, the Pico resets if the code hangs, which turns the SSR off. Leave it off while developing, because stopping the script in Thonny would also trigger a reset. |

### Safety built into the code
- The SSR pin starts **LOW**, and the 10 kΩ pull-down holds it low during boot.
- If the script stops (Ctrl+C, an error, or Stop in Thonny), the `finally` block turns the lamp **OFF**.
- The optional watchdog handles a frozen Pico.

---

## 4. Upgrade path: real smooth dimming

To get flicker-free dimming down to low brightness, or to dim **dimmable LED bulbs**, you need **phase-angle control**:
- an **AC dimmer module** that combines a TRIAC with a zero-cross detector ("AC light dimmer module", e.g. RobotDyn), **or**
- a **random-turn-on SSR** plus a separate zero-cross detector.

The Pico watches for each zero crossing and fires the TRIAC after a variable delay. The RP2040's **PIO** state machines can do this timing very precisely. That gives true 100–230 V dimming without the stepping of cycle skipping.

---

## 5. Checklist before connecting mains
- [ ] Only live passes through SSR terminals 1 and 2; neutral goes straight to the lamp
- [ ] Fuse is in the live line
- [ ] Crimped ferrules on the wire ends, not bare twisted strands
- [ ] Closed enclosure with cable strain relief
- [ ] Modes tested with the mains **unplugged** (SSR LED and onboard LED behave correctly)
- [ ] Incandescent or halogen lamp if you use wave mode
