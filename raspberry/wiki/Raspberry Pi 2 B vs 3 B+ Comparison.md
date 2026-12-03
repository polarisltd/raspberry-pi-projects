# Raspberry Pi 2 Model B v1.1 vs Raspberry Pi 3 Model B+

Both boards have the same 85 × 56 mm footprint, mounting holes and **40-pin GPIO pinout**. The Pi 3 B+ is about three years newer and is much more capable.

## How to tell them apart

| | Pi 2 Model B v1.1 | Pi 3 Model B+ |
|---|---|---|
| Silkscreen | "Raspberry Pi 2 Model B V1.1 © Raspberry Pi 2014" | "Raspberry Pi 3 Model B+ © Raspberry Pi 2017" |
| Wireless shield | None | Metal shield with embossed raspberry logo |
| PoE header | None | 4-pin header near GPIO |
| SoC top | Bare black Broadcom chip | Silver metal heat spreader |
| Ethernet/USB chip | SMSC **LAN9514** | Microchip **LAN7515** |
| FCC ID (back) | — | `2ABCB-RPI3BP` |
| `cat /proc/device-tree/model` | `Raspberry Pi 2 Model B Rev 1.1` | `Raspberry Pi 3 Model B Plus Rev 1.3` |

## Specifications

| | **Pi 2 B v1.1** | **Pi 3 B+** |
|---|---|---|
| Released | February 2015 | March 2018 |
| SoC | Broadcom BCM2836 | Broadcom BCM2837B0 |
| CPU | 4× Cortex-A7 @ **900 MHz**, ARMv7 **32-bit only** | 4× Cortex-A53 @ **1.4 GHz**, ARMv8 64-bit |
| GPU | VideoCore IV | VideoCore IV |
| RAM | 1 GB LPDDR2 (Elpida) | 1 GB LPDDR2 (Elpida) |
| Wi-Fi | **None** | Dual-band 2.4/5 GHz 802.11ac |
| Bluetooth | **None** | 4.2 + BLE |
| Ethernet | **10/100 Mbps** | Gigabit through USB 2.0 (~300 Mbps) |
| USB | 4× USB 2.0 | 4× USB 2.0 |
| Video / audio | Full-size HDMI, 3.5 mm A/V | Full-size HDMI, 3.5 mm A/V |
| Camera / display | CSI + DSI | CSI + DSI |
| PoE | No | Yes (with PoE HAT) |
| Power | micro-USB, 5 V / ~1.8 A | micro-USB, 5 V / 2.5 A |
| USB / network boot | No (SD card only) | Yes, built in |
| GPIO | 40-pin, identical pinout | 40-pin, identical pinout |
| Relative CPU speed | 1× | about 2–3× faster |

## What the differences mean for you

- **OS choice:** the Pi 2 v1.1 runs **32-bit only**. Flash *Raspberry Pi OS Lite (32-bit)*. The Pi 3 B+ can run either version, but 64-bit Lite is the better choice. (The later Pi 2 **v1.2** uses the BCM2837 chip and can run 64-bit, but your board is v1.1.)
- **Networking:** the Pi 2 needs an Ethernet cable or a USB Wi-Fi dongle. The Pi 3 B+ has Wi-Fi and Bluetooth built in.
- **Java:** use a 32-bit ARM (armhf) JDK on the Pi 2. That limits your JDK choices, and the JVM starts slowly on it. The Pi 3 B+ runs standard aarch64 JDKs.
- **Boot media:** the Pi 2 always boots from microSD. The Pi 3 B+ can boot from a USB SSD, which is faster and more reliable.

## Suggested roles

| Pi 2 B v1.1 | Pi 3 B+ |
|---|---|
| Wired sensor node (MCP9808 → MQTT) | Wireless sensor hub or gateway |
| Pi-hole on wired LAN | Home Assistant (small setup) |
| Simple GPIO / LED / relay controller | MQTT broker, WireGuard VPN |
| Serial console or UART bridge | Retro gaming, Klipper/OctoPrint |
| Learning and experiments you don't mind breaking | Lightweight Docker host |

## MCP9808 compatibility

Both boards use **exactly the same wiring and code**:

| MCP9808 | Pi physical pin |
|---|---|
| VDD | 1 (3.3 V) |
| SDA | 3 (GPIO2) |
| SCL | 5 (GPIO3) |
| GND | 6 |
| Alert (optional) | 11 (GPIO17) |

Turn on I²C with `raspi-config`, then run `i2cdetect -y 1` and check that the sensor shows up at `0x18`.

## Condition note for the Pi 2 board

There's a whitish scratch across the small components near the centre of the board (around C200, C213, C216 and U17). It may only be surface marks. If the board reboots at random, freezes, or USB and Ethernet behave unreliably, physical damage in that area is a likely cause. Check it with a magnifier for lifted or missing parts.
