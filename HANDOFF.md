# Handoff: debug Sotto locally

This brief is for a new Claude Code session on the Mac, with the board plugged in. Paste the prompt at the bottom into that session.

## Where things stand

- **Hardware:** received. XIAO RP2350, Adafruit ICS-43434 I2S mic breakout, Cherry MX Red (plus other switches to compare), 3 mm LED.
- **Firmware:** in `firmware/`. It builds cleanly, and a prebuilt `firmware/release/ptt_mic.uf2` is committed. **It has never run on hardware.** Expect first-boot bugs.
- **Enclosure:** CAD is at v26 (`cad/build_models.py`), and the print files are in `print/`. That work is paused while the electronics are tested.
- **Current step:** phase 1 of `BUILD.md`, the bench test: flash the board, wire it on the bench, and test on the Mac.

Read these first:
- `PROJECT_BRIEF.md`: goals and decisions
- `BUILD.md`: wiring, wire lengths and the test steps
- `firmware/README.md`: firmware behaviour, pins and settings

## What the firmware should do

The board shows up on the Mac as **PTT Mic**, a composite USB device:
- **USB Audio Class 2 microphone:** 48 kHz, 16-bit, mono.
- **HID keyboard:** used only to hold the dictation shortcut.

While the key is held:
- The firmware holds **⌥⇧⌘V**, the ChatGPT Mac app's hold-to-dictate shortcut.
- The audio is live, with a 30 ms delay and a 10 ms fade-in so the switch click isn't recorded.

After release, the audio stays live for 250 ms, fades out, and then the shortcut is released. A new press within 350 ms of that release waits until the 350 ms is up, so ChatGPT doesn't see a double-tap.

| Signal | XIAO pad | GPIO |
|---|---|---|
| Mic BCLK | D6 | 0 |
| Mic LRCL (WS) | D7 | 1 |
| Mic DOUT | D8 | 2 |
| Switch, other leg to GND | D9 | 4 |
| External LED, through a resistor; cathode to GND | D10 | 3 |
| Onboard user LED | – | 25 |

- **Mic power:** 3V3 and GND.
- **Mic SEL:** tied to GND, so the mic is on the left channel, which is what the firmware reads.

**LED:**

| LED | Meaning |
|---|---|
| Slow blink | Not connected to a computer |
| On | Key held, mic live |
| Off | Idle |

**Bootloader:** there are two ways to get the RP2350 drive.
- **BOOT button:** the tiny button marked **B** on the top side, next to USB-C. Hold it while plugging in.
- **The mic's own key:** once the firmware is on the board, hold the key while plugging in. The firmware calls `reset_usb_boot`.

## Build the firmware on the Mac

```sh
brew install cmake ninja
brew install --cask gcc-arm-embedded      # arm-none-eabi-gcc
git clone --depth 1 --branch 2.1.1 https://github.com/raspberrypi/pico-sdk.git ~/pico-sdk
git -C ~/pico-sdk submodule update --init --depth 1 lib/tinyusb
export PICO_SDK_PATH=~/pico-sdk

cd firmware
cmake -S . -B build -G Ninja
ninja -C build            # writes build/ptt_mic.uf2
```

- The first configure downloads and builds `picotool`.
- `brew install picotool` also works.

**Flashing:**
- Copy the `.uf2` onto the RP2350 drive.
- Or, with the board in BOOTSEL: `picotool load -x build/ptt_mic.uf2`.

## There is no serial log

Both `stdio_usb` and `stdio_uart` are off in `CMakeLists.txt`:
- **USB:** the USB descriptors are custom (UAC2 plus HID), so the SDK's USB serial can't simply be switched on. Adding a CDC interface means editing `usb_descriptors.c` and `tusb_config.h`.
- **UART:** the default UART pins (D6/D7) carry I2S.

**Ways to see what's happening, cheapest first:**
1. **LED blink codes:** add temporary blink patterns in `main.c`, for example after clock init, after I2S start, and on the first DMA buffer.
2. **Mac-side checks:** see the table below.
3. **Raw I2S data:** temporarily set `GATE_AUDIO 0` in `src/config.h`, so the mic is always live and you can check the audio without the key.
4. **USB serial:** add a CDC interface to the composite device, if deeper logging is needed.

## Mac-side checks

| Check | Command or place | Expected |
|---|---|---|
| Device enumerates | `system_profiler SPUSBDataType` | "PTT Mic" listed |
| Audio device present | `system_profiler SPAudioDataType`, or Audio MIDI Setup | Input device "PTT Mic", 48 kHz, 1 channel |
| Audio level | QuickTime > New Audio Recording, input PTT Mic | Flat when idle; moves while the key is held |
| Shortcut sent | Karabiner-Elements EventViewer, or a text field | ⌥⇧⌘V down on press, up after release |
| Dictation | ChatGPT app, shortcut ⌥⇧⌘V, focus a text field | Text appears |
| Live log | `log stream --predicate 'subsystem == "com.apple.coreaudio"'` | Errors when the device is opened |

If macOS opens the Keyboard Setup Assistant, close it.

## Likely failure points

Check these first if something doesn't work:
1. **Pin mapping:** the pads (D6–D10) were mapped to GPIO numbers using the SDK's `seeed_xiao_rp2350` board file. Check against the pinout printed on the board and the Seeed wiki.
2. **I2S format:** the PIO program (`src/i2s_in.pio`) is master:
   - BCLK at 3.072 MHz, with WS = BCLK + 1.
   - The ICS-43434 sends 24-bit data, MSB first, one BCLK after each WS edge, valid on the rising edge.
   - If you get silence or noise:
     - check the bit alignment and the clock edge in the PIO program
     - check the channel (left/right) selection in `main.c`
     - check that SEL is really tied to GND
3. **System clock:** set to 153.6 MHz so the PIO divider is exactly 25. If `set_sys_clock_khz` fails, the board may hang early. That shows as no USB device at all, or the LED stuck.
4. **UAC2 on macOS:**
   - If the device enumerates but no audio device appears, check the descriptors in `src/usb_descriptors.c`: clock source, feature unit, alternate settings, endpoint size for 48 samples × 2 bytes.
   - If macOS shows the device but recording fails, look at the `tud_audio_*` callbacks in `main.c`, especially the sample-rate get/set requests.
5. **Button:** GPIO4 uses the internal pull-up and reads active low. If the key does nothing, check the wiring with a multimeter: D9 to GND should read closed when pressed.
6. **Wrong board:** the build targets `PICO_BOARD seeed_xiao_rp2350`. A plain RP2040 XIAO needs a different board name and won't boot this image.

## Not on the Mac yet

The physical tests in phase 2 of `BUILD.md` give measurements for the next CAD revision:
- T2 stem socket fit
- T3 plate hole
- T4 snap feel
- the USB-C plug size
- the XIAO thickness

Send them back to the CAD session, or note them in `PROJECT_BRIEF.md`.

## Rules for this repo

- Commit straight to `main`.
- When changing the CAD, add a numbered image to `cad/renders/history/`.

## Prompt to paste into the new session

> I'm building Sotto, a push-to-talk USB mic: XIAO RP2350 + ICS-43434 I2S mic + one MX switch + LED. Read `HANDOFF.md`, `BUILD.md` and `firmware/README.md` first. The firmware in `firmware/` has never run on hardware; I have the board wired on my bench and plugged into this Mac. Help me build and flash it, then debug step by step using the checks in `HANDOFF.md`. Start by checking the toolchain is installed and building the firmware. Ask me to report what I see (LED, `system_profiler` output, QuickTime levels) before changing code. Commit fixes straight to `main`.
