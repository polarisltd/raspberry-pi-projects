# Raspberry Pi Pico H + IntelliJ IDEA (instead of Thonny)

**Short answer:** Yes. Thonny is only an editor and REPL client. The Pico runs MicroPython firmware, and any tool that talks to its serial REPL can upload and run code. In IntelliJ you get that with a plugin.

---

## 1. Options at a glance

| Option | Verdict |
|---|---|
| **MicroPython Tools** plugin (Lukas Kremla) | ✅ **Recommended.** Actively maintained. Works in IntelliJ, PyCharm, CLion. Has file sync, a device file-system view, REPL, firmware flashing, stubs and run configurations. The free tier is enough. |
| **MicroPython** plugin (JetBrains, ID 9777) | ⚠️ The original, but it has had REPL and compatibility problems on newer IDEs. Use it only if the first option doesn't work for you. |
| **`mpremote` CLI + IntelliJ terminal** | ✅ An IDE-independent fallback that is great for scripting and CI. It is the official MicroPython tool. |

---

## 2. Prerequisites

- IntelliJ IDEA (Community or Ultimate) with the **Python** plugin.
  - Ultimate: install the "Python" plugin.
  - Community: install the "Python Community Edition" plugin.
- A local **Python 3.10+** interpreter (`brew install python` on macOS).
- A **data-capable** micro-USB cable. Many cheap cables only carry power, and this is the #1 cause of "device not found".
- MicroPython firmware **≥ 1.20** on the Pico.

---

## 3. Flash MicroPython onto the Pico H (one-time)

1. Download the **Raspberry Pi Pico** `.uf2` from <https://micropython.org/download/RPI_PICO/>. The Pico H is the same board as the Pico with pre-soldered headers, so use the plain **RPI_PICO** build, not Pico W.
2. Hold **BOOTSEL**, plug the board into USB, then release the button. It appears as a USB drive called **RPI-RP2**.
3. Drag the `.uf2` onto it. The board reboots and the drive disappears. That's expected.

> The MicroPython Tools plugin can also download and flash firmware for RP2 boards itself.

---

## 4. Set up IntelliJ

1. **Settings → Plugins → Marketplace** → search for **"MicroPython Tools"** → Install → restart.
2. Create a project: **New Project → Python** and pick your local Python 3.10+ SDK.
3. **Settings → Languages & Frameworks → MicroPython Tools**:
   - Enable MicroPython support for the project.
   - Choose the **port**, or use auto-detect:
     - macOS: `/dev/cu.usbmodemXXXX`
     - Windows: `COMx`
     - Linux: `/dev/ttyACM0`
   - Install **stubs** for `rp2` / RPI_PICO. This gives you autocomplete and type hints for `machine`, `rp2`, `utime` and so on, and removes the red squiggles under `import machine`.
4. Open the **MicroPython Tools** tool window (right sidebar) and click **Connect**. You should see the device's file system and a REPL tab.

---

## 5. Hello world: blink the onboard LED

Create `main.py` in the project:

```python
from machine import Pin
import time

led = Pin("LED", Pin.OUT)   # Pico/Pico H onboard LED (GPIO 25)

while True:
    led.toggle()
    time.sleep(0.5)
```

To run it:
- **Run in REPL**: right-click the file → *Run in MicroPython REPL*. The code runs from RAM and isn't saved to the board. Good for quick tests.
- **Upload**: right-click → *Upload to device*, or use a run configuration. A file named `main.py` on the board **runs automatically at boot**, with no PC needed.
- **Stop** a running loop by pressing `Ctrl+C` in the REPL.

---

## 6. Recommended project layout

```
pico-advent/
├── main.py          # entry point, auto-runs on boot
├── boot.py          # optional: runs before main.py (keep minimal)
├── lib/             # your modules + third-party libs (on sys.path on device)
│   └── leds.py
└── .idea/           # IntelliJ config (don't upload)
```

Mark which folders to sync, or exclude `.idea`, `venv` and so on in the plugin settings, so that only device code gets uploaded.

---

## 7. Fallback: `mpremote` from the IntelliJ terminal

```bash
pip install mpremote

mpremote connect list                 # find the board
mpremote run main.py                  # run from RAM (not saved)
mpremote cp main.py :main.py          # upload
mpremote cp -r lib :                  # upload a folder
mpremote ls                           # list device files
mpremote repl                         # interactive REPL (Ctrl+] to exit)
mpremote reset                        # soft reset
```

You can wrap these in IntelliJ **External Tools** or a **Shell Script** run configuration to get one-click upload and run.

---

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| No port found | Try another cable or USB port. Make sure the board is **not** in BOOTSEL mode (RPI-RP2 drive visible). |
| "Port busy" | Close **Thonny**, other serial monitors or another `mpremote` session. Only one program can hold the port. |
| `import machine` unresolved | Install the RP2 stubs (step 4.3). It's only an IDE warning, and the code still runs on the device. |
| Board looks "stuck" in a loop | Press `Ctrl+C` in the REPL. As a last resort, delete or rename `main.py` with `mpremote rm :main.py`. |
| Code works in REPL but not after unplugging | The file must be saved on the board as **`main.py`**. |

---

## 9. Thonny vs IntelliJ

- **Thonny**: zero setup and beginner-friendly. Fine for the advent calendar's daily snippets.
- **IntelliJ**: you get refactoring, Git, multi-file projects, stubs-based autocomplete and keybindings you already know. It's worth it once projects grow beyond a single `main.py`.

You can mix them: follow the tutorial's code in IntelliJ and ignore its Thonny screenshots, because the MicroPython code is identical.
