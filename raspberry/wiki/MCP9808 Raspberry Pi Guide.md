# MCP9808 I²C Temperature Sensor on a Raspberry Pi

This guide is for the blue MCP9808 breakout board (Adafruit-style) in the photo. It has 8 pins: **VDD, GND, SCL, SDA, Alert, A2, A1, A0**.

| Spec | Value |
|---|---|
| Range | −40 to +125 °C |
| Accuracy | ±0.25 °C typical (between −40 and +125 °C) |
| Resolution | up to 0.0625 °C (13 bits, the default) |
| Supply / logic | 2.7–5.5 V |
| Interface | I²C, up to 400 kHz |
| Default address | `0x18` |

---

## 1. Wiring

> ⚠️ **Power the board from 3.3 V, not 5 V.** The breakout pulls SDA and SCL up to VDD. At 5 V, those pull-ups would put 5 V on the Pi's GPIO pins, and the Pi's GPIO pins can't take 5 V.

### Minimum wiring (4 wires)

| MCP9808 pin | Raspberry Pi physical pin | Pi function |
|---|---|---|
| **VDD** | Pin 1 | 3.3 V |
| **GND** | Pin 6 | GND |
| **SDA** | Pin 3 | GPIO2 / SDA1 |
| **SCL** | Pin 5 | GPIO3 / SCL1 |
| A0, A1, A2 | leave unconnected | address stays `0x18` |
| Alert | leave unconnected (optional) | see section 5 |

This works the same on Pi 3, 4, 5 and Zero 2 W, because the 40-pin header layout hasn't changed.

```
 Raspberry Pi 40-pin header (top-left corner)        MCP9808 breakout
 ┌──────────────────────┐
 │ (1) 3V3  ●  ● (2) 5V │────────── red ──────────▶  VDD
 │ (3) SDA  ●  ● (4) 5V │────────── blue ─────────▶  SDA
 │ (5) SCL  ●  ● (6) GND│────────── yellow ───────▶  SCL
 │ (7) GP4  ●  ● (8) TX │   pin 6 ─ black ────────▶  GND
 │ (9) GND  ●  ● (10)RX │
 │(11) GP17 ●  ● (12)   │ - - - (optional) - - - ▶  Alert
 └──────────────────────┘
```

### Breadboard tips
- Push the header into the breadboard so each pin gets its own row. Then run jumper wires from those rows to the Pi.
- You don't need external pull-up resistors. The Pi already has 1.8 kΩ pull-ups on GPIO2 and GPIO3, and the breakout adds its own 10 kΩ pull-ups.
- Keep the wires short (under about 30 cm). If the reading is meant to track the room, keep the sensor away from the Pi's CPU, because the CPU heats nearby air and gives you readings that are too high.

### I²C address selection (up to 8 sensors on one bus)

A0, A1 and A2 have internal pull-downs. To change the address, tie one or more of them to VDD:

| A2 | A1 | A0 | Address |
|---|---|---|---|
| 0 | 0 | 0 | `0x18` (default) |
| 0 | 0 | 1 | `0x19` |
| 0 | 1 | 0 | `0x1A` |
| … | … | … | … |
| 1 | 1 | 1 | `0x1F` |

---

## 2. Enable I²C on the Pi

```bash
sudo raspi-config        # Interface Options → I2C → Enable
sudo reboot

sudo apt update
sudo apt install -y i2c-tools python3-venv
```

Check that the Pi can see the sensor:

```bash
i2cdetect -y 1
```

The output should show `18`, or whichever address you set:

```
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
10: -- -- -- -- -- -- -- -- 18 -- -- -- -- -- -- --
```

If the grid shows nothing at all, either SDA and SCL are swapped, there's no power, or I²C isn't enabled. If every cell shows a number, a wire is probably loose or shorted.

---

## 3. Option A: Read the sensor with the Adafruit library (quickest)

Recent Raspberry Pi OS releases (Bookworm and later) won't let you install Python packages system-wide with pip, so create a virtual environment first:

```bash
python3 -m venv ~/mcp9808-env
source ~/mcp9808-env/bin/activate
pip install adafruit-circuitpython-mcp9808
```

```python
# read_temp.py
import time
import board
import adafruit_mcp9808

i2c = board.I2C()                       # uses SCL/SDA (GPIO3/GPIO2)
sensor = adafruit_mcp9808.MCP9808(i2c)  # address=0x18 by default

while True:
    print(f"{sensor.temperature:.4f} °C")
    time.sleep(1)
```

---

## 4. Option B: Read the registers directly with `smbus2`

This option uses no extra library. It's useful if you want to see how the chip actually works, or if you plan to port the code to another language later.

```bash
pip install smbus2
```

### Register map (the parts that matter)

| Register | Address | Purpose |
|---|---|---|
| CONFIG | `0x01` | alert setup, shutdown mode |
| T_UPPER | `0x02` | upper alert limit |
| T_LOWER | `0x03` | lower alert limit |
| T_CRIT | `0x04` | critical limit |
| T_AMBIENT | `0x05` | temperature reading |
| MANUF_ID | `0x06` | always `0x0054` |
| DEVICE_ID | `0x07` | upper byte is `0x04` |
| RESOLUTION | `0x08` | `0`=0.5 °C (30 ms) · `1`=0.25 °C (65 ms) · `2`=0.125 °C (130 ms) · `3`=0.0625 °C (250 ms) |

The chip sends registers **MSB first**. SMBus `read_word_data` assumes the opposite byte order (little-endian), so the code below uses `read_i2c_block_data` to avoid swapping bytes by hand.

```python
# mcp9808_raw.py
import time
from smbus2 import SMBus

ADDR = 0x18
REG_AMBIENT, REG_MANUF, REG_DEVICE, REG_RES = 0x05, 0x06, 0x07, 0x08

def read16(bus, reg):
    msb, lsb = bus.read_i2c_block_data(ADDR, reg, 2)
    return (msb << 8) | lsb

def read_temp(bus):
    msb, lsb = bus.read_i2c_block_data(ADDR, REG_AMBIENT, 2)
    msb &= 0x1F                         # drop the 3 alert-flag bits
    temp = (msb & 0x0F) * 16 + lsb / 16.0
    if msb & 0x10:                      # sign bit → negative temperature
        temp -= 256
    return temp

with SMBus(1) as bus:
    assert read16(bus, REG_MANUF) == 0x0054, "Not an MCP9808?"
    assert read16(bus, REG_DEVICE) >> 8 == 0x04, "Unexpected device ID"

    bus.write_byte_data(ADDR, REG_RES, 0x03)   # 0.0625 °C resolution

    while True:
        print(f"{read_temp(bus):.4f} °C")
        time.sleep(0.5)                       # each reading takes ≥250 ms at max resolution
```

---

## 5. Optional: Use the Alert pin as a hardware thermostat

The chip can compare the temperature against limits by itself and drive the Alert pin. Your code can then react to an interrupt instead of checking the temperature in a loop.

**Extra wire:** MCP9808 **Alert** → Pi **pin 11 (GPIO17)**.

Alert is an **open-drain** output, so it needs a pull-up resistor. The Pi's internal pull-up is enough, and the code below turns it on.

```python
# alert_demo.py   (pip install smbus2 gpiozero)
from signal import pause
from smbus2 import SMBus
from gpiozero import Button

ADDR = 0x18

def write16(bus, reg, value):
    bus.write_i2c_block_data(ADDR, reg, [(value >> 8) & 0xFF, value & 0xFF])

def temp_to_reg(t_c):
    # Limits are in 0.25 °C steps (bits 12..2); two's complement for negatives
    return int(round(t_c * 4)) * 4 & 0x1FFC

with SMBus(1) as bus:
    write16(bus, 0x01, 0x0000)            # alert off while configuring
    write16(bus, 0x02, temp_to_reg(28.0)) # T_UPPER
    write16(bus, 0x03, temp_to_reg(18.0)) # T_LOWER
    write16(bus, 0x04, temp_to_reg(60.0)) # T_CRIT. Set this! It defaults to 0 °C,
                                          # which makes the alert fire right away
    write16(bus, 0x01, 0x0008)            # alert on, comparator mode, active-low

alert = Button(17, pull_up=True)          # active-low → "pressed" while alert is active
alert.when_pressed  = lambda: print("⚠️ Temperature outside 18–28 °C")
alert.when_released = lambda: print("✅ Back in range")
pause()
```

**CONFIG register bits:**

| Bit | Name | Meaning |
|---|---|---|
| 0 | Alert Mode | 0 = comparator (a thermostat; follows the temperature), 1 = interrupt (latched until you clear it) |
| 1 | Alert Polarity | 0 = active-low (needs a pull-up), 1 = active-high |
| 2 | Alert Select | 0 = triggers on upper, lower and critical limits; 1 = triggers on critical only |
| 3 | Alert Control | 1 = Alert output enabled |
| 8 | SHDN | 1 = shutdown mode, drawing about 0.1 µA (use for battery projects) |
| 9–10 | Hysteresis | 0 / 1.5 / 3 / 6 °C, which stops the alert from flickering at the threshold |

For an easier option, the Pi also has an interrupt-capable GPIO on every pin. Because comparator mode follows the temperature, it can switch a fan through a transistor or relay with no software involved.

---

## 6. Troubleshooting

| Symptom | Likely cause |
|---|---|
| `i2cdetect` grid is empty | I²C not enabled, SDA/SCL swapped, no 3.3 V on VDD |
| `OSError: [Errno 121] Remote I/O error` | Wrong address, or a loose breadboard contact |
| Temperature reads a few °C too high | Sensor is too close to the Pi's CPU, or sitting in the Pi's warm airflow |
| Readings jump to around −256 °C or 4000+ °C | Bytes swapped, e.g. from using `read_word_data` without swapping them back |
| Alert pin always active | T_CRIT left at its default of 0 °C, or no pull-up on Alert |

---

## 7. Production notes

- **Run it as a service:** wrap the script in a `systemd` unit with `Restart=on-failure`, and write readings to the journal or to MQTT, InfluxDB or Prometheus. A small Prometheus `node_exporter` textfile collector is a lightweight option.
- **Handle errors:** I²C over breadboard wires sometimes drops a transfer. Catch `OSError`, retry with backoff, and don't let one failed read crash the loop.
- **Long cable runs:** once wires go past about 1 m, add an I²C bus extender such as the P82B715 or a differential I²C module. Lowering the bus speed in `/boot/firmware/config.txt` with `dtparam=i2c_arm_baudrate=50000` also helps.
- **Java on the Pi:** if you'd rather use the JVM, **Pi4J v2** (I²C provider with `linuxfs-i2c`) reads the same registers with the same MSB-first byte handling.
