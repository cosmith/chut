# PTT Mic firmware

Firmware for the push-to-talk USB mic on a Seeed XIAO RP2350.

The device shows up on the Mac as two things:
- **A USB microphone:** 48 kHz, 16-bit, mono.
- **A USB keyboard:** used only to hold the dictation shortcut.

While the button is held, it holds **Ctrl+Option+Shift+Cmd+B** down (set as the ChatGPT Mac app's hold-to-dictate shortcut) and its audio is live. Otherwise it sends silence.

**Status:** works on the bench: USB mic, gated audio and the dictation shortcut tested on macOS with the ChatGPT app.

## What happens when you press

1. **Press:** the shortcut goes down immediately. The audio stays muted for 30 ms, then fades in over 10 ms, so the switch click isn't recorded.
2. **Talk:** the audio goes through a 100 Hz high-pass filter (against handling noise and close-talk rumble) and +12 dB of fixed gain. The macOS input volume slider adjusts the gain on top of that.
3. **Release:** the audio stays live for 250 ms so your last word isn't cut, fades out over 20 ms, and then the shortcut is released.
4. **Press again:** a press in the first 350 ms after the shortcut is released waits until that time is up. That way two quick presses can't look like ChatGPT's double-tap "hands-free" gesture.

**LED** (the board's user LED):

| LED | Meaning |
|---|---|
| Slow blink | Not connected to a computer |
| On | Shortcut held, mic live |
| Off | Idle |

## Wiring

| XIAO pad | GPIO | Connects to |
|---|---|---|
| 3V3 | – | Mic **3V** (VDD) |
| GND | – | Mic **GND**, mic **SEL**, and one leg of the switch |
| D6 | 0 | Mic **BCLK** |
| D7 | 1 | Mic **LRCL** (WS) |
| D8 | 2 | Mic **DOUT** |
| D9 | 4 | Other leg of the switch |
| D10 | 3 | External 3 mm LED behind the window, through a 100–220 Ω resistor; its cathode goes to GND |

Pin names on the Adafruit ICS-43434 breakout are in bold.

Notes:
- **SEL to GND** selects the left channel, which the firmware reads by default. Tie it explicitly rather than relying on the breakout's default.
- **A second mic** goes on the same 3V, GND, BCLK, LRCL and DOUT wires, with its SEL tied to 3V3 (right channel). Set `MIC_CHANNEL` in `src/config.h` to use it.
- **The switch** needs no resistor; the firmware enables the internal pull-up.
- **D6 and D7** are the board's default UART pins; the firmware doesn't use the UART.

The XIAO pad-to-GPIO mapping above follows the SDK's board definition. Check it against the pinout printed on the board or the Seeed wiki before soldering.

## Flashing

A prebuilt file is in `release/ptt_mic.uf2`.

1. Hold the **BOOT** button on the XIAO while plugging it into the Mac. A drive called `RP2350` appears.
2. Copy `ptt_mic.uf2` onto that drive. The board reboots into the firmware.

Once the board is inside the shell, you can't reach BOOT. Instead, **hold the mic's own button while plugging it in** for about half a second. The firmware then reboots into the same `RP2350` drive.

## Mac setup

1. **Keyboard Setup Assistant:** macOS may open it the first time, because the mic is also a keyboard. Close it, or pick any layout. The shortcut works either way.
2. **Input device:** in System Settings > Sound > Input, select **PTT Mic**. Alternatively, select it only inside the dictation app, if the app lets you.
3. **Input volume:** start with the slider at about the middle, then adjust after a test recording.
4. **ChatGPT:** set its dictation shortcut to **Ctrl+Option+Shift+Cmd+B**. Don't use a shortcut another app already uses: ⌥⇧⌘V, for example, is Paste and Match Style in most apps.

## First tests

1. **Audio:**
   - Open QuickTime Player > New Audio Recording, choose PTT Mic, and record yourself holding the button and speaking softly.
   - Check that the audio is silent unless the button is held, and that the start of each recording has no click.
2. **Dictation:**
   - Focus a text field, hold the button, speak, release. The text should appear.
   - If ChatGPT goes into hands-free mode by mistake, increase `REPRESS_GUARD_MS`.
3. **Switch noise:** record a press and release of each candidate switch with the mic about 2 cm away.

## Changing settings

Everything adjustable is in `src/config.h`:

| Setting | Controls |
|---|---|
| Pins | Which pads the mic and switch use |
| `MIC_CHANNEL` | Which mic slot to read, or both averaged |
| `HOTKEY_MODIFIERS`, `HOTKEY_KEYCODE` | The shortcut held while talking |
| Timing values | Debounce, gate delay, fades, release tail, re-press guard |
| `BASE_GAIN_DB` | Fixed gain on top of the macOS slider |
| `HIGHPASS_HZ` | High-pass filter corner |
| `GATE_AUDIO` | Set to 0 to keep the mic always live |

After changing anything, rebuild and reflash.

## Building

Requirements:
- CMake, Ninja, the Arm GNU toolchain (`arm-none-eabi-gcc`)
- Raspberry Pi Pico SDK 2.1.1 with its TinyUSB submodule

```sh
git clone --depth 1 --branch 2.1.1 https://github.com/raspberrypi/pico-sdk.git
git -C pico-sdk submodule update --init --depth 1 lib/tinyusb
export PICO_SDK_PATH=$PWD/pico-sdk

cd firmware
cmake -S . -B build -G Ninja
ninja -C build
```

The output is `build/ptt_mic.uf2`. The first configure downloads and builds `picotool`, which the SDK needs to produce RP2350 images.

## How it works

| File | What it does |
|---|---|
| `src/i2s_in.pio` | PIO program that clocks the mic as I2S master (BCLK 3.072 MHz, 48 kHz frames) and reads 32-bit slots |
| `src/mic.c` | Two chained DMA channels copy the PIO FIFO into a ring buffer continuously |
| `src/main.c` | Filtering, gain and gate; the button and shortcut state machine; USB audio and HID callbacks |
| `src/usb_descriptors.c` | Composite USB device: UAC2 microphone plus HID keyboard |
| `src/config.h` | User settings |

The system clock is set to 153.6 MHz so the PIO clock divides exactly to 48 kHz. The mic and USB then run from the same crystal, and the audio never drifts.
