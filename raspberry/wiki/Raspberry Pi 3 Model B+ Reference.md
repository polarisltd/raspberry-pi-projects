# Raspberry Pi 3 Model B+: Reference

## How to tell it's this model
- **Front side:** the silkscreen reads *"Raspberry Pi 3 Model B+ © Raspberry Pi 2017"*. There's a metal shield with an embossed raspberry logo over the wireless module, a 4-pin **PoE** header, and a 40-pin **GPIO** header.
- **Back side:** the board is marked `FCC ID: 2ABCB-RPI3BP` / `IC: 20953-RPI3P`, and you can see the **Elpida** LPDDR2 RAM chip and the microSD slot.
- **From the OS:** run `cat /proc/device-tree/model`, which should print `Raspberry Pi 3 Model B Plus Rev 1.3`.

It came out in **March 2018** at $35. It was the last and fastest Pi 3, the step between the Pi 3 B and the Pi 4.

---

## Specifications

| Area | Detail |
|---|---|
| **SoC** | Broadcom **BCM2837B0**, with a metal heat spreader on top |
| **CPU** | 4× ARM **Cortex-A53** (64-bit ARMv8) @ **1.4 GHz** |
| **GPU** | VideoCore IV, OpenGL ES 2.0, hardware H.264 1080p30 decode |
| **RAM** | **1 GB LPDDR2** SDRAM, on the back of the board |
| **Wi-Fi** | Dual-band 2.4 / **5 GHz** 802.11ac (Cypress CYW43455) |
| **Bluetooth** | 4.2 + BLE |
| **Ethernet** | Gigabit (Microchip **LAN7515**), but connected through USB 2.0, so the real limit is about **300 Mbps** |
| **USB** | 4× USB 2.0 (sharing one 480 Mbps link with Ethernet) |
| **Video out** | Full-size HDMI, plus composite video on the 3.5 mm jack |
| **Audio** | 3.5 mm A/V jack (4-pole: stereo and composite video) |
| **Camera / display** | CSI camera connector (J3), DSI display connector |
| **Storage** | microSD (UHS speeds aren't fully used) |
| **GPIO** | 40-pin header: I²C, SPI, UART, PWM, 3.3 V logic |
| **PoE** | 4-pin header; needs the official PoE HAT (802.3af) |
| **Power** | **5 V / 2.5 A** through **micro-USB**. Not USB-C. |
| **Size** | 85 × 56 mm, the standard B-series form factor and mounting holes |
| **Production** | Raspberry Pi has said it will keep making it until at least **January 2028** |

---

## What the B+ improved over the Pi 3 B
- **CPU clock:** 1.2 GHz → **1.4 GHz**. The heat spreader lets it run faster for longer before throttling.
- **Wi-Fi:** 2.4 GHz only → **dual-band 802.11ac**.
- **Ethernet:** 100 Mbps → about 300 Mbps.
- **PoE support** added.
- **Better thermal management:** it backs off speed gradually above 70 °C instead of dropping off sharply.
- **Network and USB-mass-storage boot** enabled out of the box.

## How it compares with newer boards

| | Pi 3 B+ | Pi 4 B | Pi 5 |
|---|---|---|---|
| CPU | 4× A53 @ 1.4 GHz | 4× A72 @ 1.5–1.8 GHz | 4× A76 @ 2.4 GHz |
| RAM | 1 GB | 1–8 GB | 1–16 GB |
| USB 3.0 | ✗ | 2 ports | 2 ports |
| Real Gigabit Ethernet | ✗ (~300 Mbps) | ✓ | ✓ |
| Power | micro-USB 2.5 A | USB-C 3 A | USB-C 5 A |
| Video | 1× HDMI | 2× micro-HDMI (4K) | 2× micro-HDMI (4K60) |

Roughly, a Pi 4 is about 2–3× faster for CPU work, and a Pi 5 is about 2–3× faster than a Pi 4.

---

## Good uses for it today
With 1 GB of RAM, it works best headless, running a 64-bit **Lite** OS (no desktop):
- **Sensor and IoT node:** for example, your MCP9808 over I²C on pins 1/3/5/6. It works exactly as described in the MCP9808 guide.
- **Pi-hole, a WireGuard VPN endpoint, or an MQTT broker** (Mosquitto)
- **Home Assistant**, fine for a small setup
- **Retro gaming** (RetroPie or Lakka, up to PS1-era systems)
- **Klipper or OctoPrint** for 3D printers
- **Kiosk or dashboard display**, or a lightweight Docker host for one or two small containers
- **Small Java services:** JDK 17 or 21 for aarch64 runs, but keep the heap small (`-Xmx256m`). Spring Boot starts slowly here, so Quarkus, Micronaut or plain Java with Pi4J is a better fit.

Avoid using it as a desktop for browsing (1 GB isn't enough RAM), for heavy Docker stacks, or for running Kubernetes control planes.

---

## Practical tips
1. **Power supply:** use a proper **5.1 V / 2.5 A** supply with a thick cable. A weak phone charger causes a lightning-bolt icon, `under-voltage detected` messages and SD card corruption. To check, run `vcgencmd get_throttled`; `0x0` means there was no throttling and no under-voltage.
2. **Cooling:** it works without a fan, but a small heatsink or case fan prevents throttling under sustained load. Check the temperature with `vcgencmd measure_temp`.
3. **Storage:** use a good A1/A2-rated microSD card. Booting from a USB SSD is faster and more reliable, and this board supports USB boot out of the box.
4. **OS:** flash it with **Raspberry Pi Imager** and choose *Raspberry Pi OS Lite (64-bit)*. In Imager's advanced settings you can preset Wi-Fi, SSH and your username before first boot.
5. **Find the board on your network:** `ping raspberrypi.local`, or whatever hostname you set, then `ssh user@hostname.local`.
6. **RUN header (the 2-pin header labelled "RUN / PEN"):** connecting the RUN pins together resets the Pi. Solder a push button across them to get a reset button.

---

## GPIO quick reference (same 40-pin layout as Pi 4 and Pi 5)

| Function | Physical pins |
|---|---|
| 3.3 V | 1, 17 |
| 5 V | 2, 4 |
| GND | 6, 9, 14, 20, 25, 30, 34, 39 |
| I²C1 (SDA / SCL) | 3 / 5 |
| UART (TX / RX) | 8 / 10 |
| SPI0 (MOSI / MISO / SCLK / CE0 / CE1) | 19 / 21 / 23 / 24 / 26 |
| HAT ID EEPROM I²C | 27 / 28 (reserved) |

Run `pinout` on the Pi itself to print a diagram of the header in the terminal.

⚠️ GPIO pins use **3.3 V logic** and are **not 5 V tolerant**. The 3.3 V pins together can supply only about 50 mA, so power heavier loads from the 5 V rail or an external supply.
