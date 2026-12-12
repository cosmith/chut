# Chut firmware

Both images target the Seeed XIAO RP2350. Both send 48 kHz, 16-bit mono USB audio. **Use Chut Test first**, especially when replacing an older build that could repeatedly paste.

| Release file | macOS name | USB interfaces | Button |
|---|---|---|---|
| [chut-test.uf2](release/chut-test.uf2) | Chut Test | UAC2 + CDC serial | 250 ms of 1 kHz, then live mic until release |
| [chut.uf2](release/chut.uf2) | Chut | UAC2 + HID keyboard | Hex hold-to-dictate with ⌃⌥⇧⌘B |

## Flash and test

1. Unplug USB. Hold the XIAO's onboard **BOOT** button while connecting USB. Release BOOT when the RP2350 drive appears. Check that `INFO_UF2.TXT` identifies an RP2350.
2. Copy one UF2 onto the drive. The board reboots and the drive goes away. Allow the accessory in macOS if asked. The bench firmware ignores the external switch for bootloader entry.
3. With Chut Test, start a recording or run the level meter **before** pressing. The tone goes to the USB input. There is no speaker on the board. The blue LED should turn on and off with each press, even when no app is recording.
4. Hold for three seconds while speaking, release for three seconds and repeat twice. Expect a tone, then a varying voice level, then digital silence. Reopen the stream and check for silence again.
5. After the bench checks pass, verify Hex's shortcut and mode. Flash the Hex image via BOOT. Choose **Chut** as Hex's microphone and test in a blank local document. Close Keyboard Setup Assistant if it appears. Unplug if keys stick and return to Chut Test via BOOT.

With the Hex image, holding the external button during a normal power-up for about 550 ms also enters the bootloader. Use onboard BOOT if the installed firmware is unknown.

## Wiring

Disconnect USB before moving wires. See the [breadboard diagram](../docs/figures/chut-bench-wiring.svg).

| XIAO | GPIO | Connection |
|---|---|---|
| 3V3 | | Adafruit ICS-43434 3V |
| GND | | Mic ground, button return and LED cathode |
| D6 | 0 | BCLK |
| D7 | 1 | LRCL (WS) |
| D8 | 2 | DOUT |
| D9 | 4 | Normally open switch to GND, internal pull-up |
| D10 | 3 | Series resistor to blue LED anode |

Use two legs of the tactile switch that connect only when pressed. The Adafruit breakout's 47 kΩ pull-down selects left with SEL open. SEL high selects right. The firmware reads left by default. Both raw channels appear in diagnostics. UART stays disabled because its pins carry BCLK and LRCL.

## Diagnostics on macOS

From the repository root, use separate terminals. Replace the serial path with the one listed for Chut Diagnostics.

```sh
ioreg -r -n 'Chut Test' -l -w0 | grep IOCalloutDevice
head -n 40 /dev/cu.usbmodem1103
```

```sh
system_profiler SPAudioDataType
swift firmware/tools/level.swift 20 "Chut Test"
```

The meter only opens the named input and prints 100 ms summaries without saving audio. The serial port emits aggregate statistics twice per second when connected. A slow reader can miss lines without stalling audio. Raw levels are measured even with the button up.

| Field | Interpretation |
|---|---|
| `raw btn down up` | Active-low GPIO translated to pressed = 1, debounced state and cumulative edge counts |
| `sys dma dt` | System clock in Hz, stereo frames read from the DMA ring and window duration in ms. Expect about 24,000 frames per 500 ms |
| `L R` | Signed 24-bit min, max and RMS in each slot before filtering, gain or gating |
| `stream pkt tone short` | Streaming alternate setting, USB packet callbacks, tone packets and incomplete FIFO writes. Expect about 500 packets per 500 ms while recording |
| `under over` | Queue below one packet or above eight. A short queue is expected at stream start and button edges when buffers are cleared |
| `mute vol256` | Master and mono-channel controls. Either mute silences output. Divide each signed volume by 256 for dB and add them |

If the LED works but there is no tone, check the selected input, stream counters, mute and gain. If the tone works but both slots stay flat, check power, ground, BCLK, LRCL and DOUT. A moving right slot alone points to channel selection. A flat DMA counter indicates a capture issue upstream of USB.

## Hex operation

```sh
hex settings get dictation_hotkey   # control+option+shift+command+b
hex settings get shortcut_mode       # hold
hex settings get microphone          # Chut
```

The LED follows the 5 ms debounced switch. Audio opens after another 30 ms, fades in over 10 ms and passes through a 100 Hz high-pass filter with +12 dB base gain. Release keeps the mic open for 250 ms, fades over 20 ms, then waits 30 ms before all-keys-up. A press during the tail continues the utterance. Hex handles text insertion. The firmware never sends a paste command.

An accepted down report is sent once. Audio and LED timing do not wait for USB completion. A pending release has priority, with a 350 ms guard after confirmation. A 500 ms release timeout detaches USB and restarts the board. A one-second hardware watchdog covers a stalled main loop. Wake sends a neutral report and requires a fresh press.

## Build and verify

Use CMake, Ninja, Arm GNU (`arm-none-eabi-gcc`), picotool and Pico SDK 2.1.1 with its pinned TinyUSB submodule. If needed, clone the SDK outside the repository.

```sh
git clone --depth 1 --branch 2.1.1 https://github.com/raspberrypi/pico-sdk.git ~/pico-sdk
git -C ~/pico-sdk submodule update --init --depth 1 lib/tinyusb
export PICO_SDK_PATH="$HOME/pico-sdk"

cd firmware
cmake -S . -B build/bench -G Ninja -DCHUT_BENCH=ON
cmake --build build/bench
python3 tests/check_bench.py build/bench/chut-test.elf
cc -std=c11 -Wall -Wextra -Werror -Isrc tests/test_bench.c -o build/test_bench
build/test_bench
cc -std=c11 -Wall -Wextra -Werror -Isrc tests/test_ptt.c src/ptt.c -o build/test_ptt
build/test_ptt

# Only after hardware checks and shortcut verification
cmake -S . -B build/hex -G Ninja -DCHUT_BENCH=OFF
cmake --build build/hex
```

The default is the keyboard-free build. Outputs are `build/bench/chut-test.uf2` and `build/hex/chut.uf2`. Use separate build directories to avoid reusing a cached keyboard setting.

## Capture timing

`src/i2s_in.pio` samples on BCLK rising edges. Each slot has 30 loop samples plus two final samples. WS flips one bit before the next MSB. At 150 MHz, the PIO divider is 24 + 106/256, yielding 6.144 MHz instruction rate, 3.072 MHz BCLK and 48 kHz stereo frames. The top 24 bits of each 32-bit slot are sign-extended. Two chained DMA channels wrap over a 4 KiB ring (512 stereo frames). The main loop processes at most 64 frames per pass so USB and the button get service between batches.

The USB host has its own clock. Each IN callback drains up to 48 samples, pads shortages with zero and trims excessive backlog. The test tone replaces the packet independently of DMA. Host mute applies to both sources. The tone peaks at −12 dBFS at unity and caps positive host gain. The stream queue resets on close and reopen.

## Stream restart regression on macOS

Close other recording apps, keep the button released, and run from `firmware/`. Replace `Chut` with `"Chut Test"` for the diagnostic image.

```sh
mkdir -p build
swiftc tools/level.swift -o build/level
python3 tests/reopen_macos.py Chut
```

This checks for silent samples and a stable USB registry identity over eight opens separated by three seconds. Shorter gaps may leave the stream running between opens. The RP2350 workaround in `retire_audio_in()` revokes the final IN buffer at interface close. Recheck this workaround if upgrading TinyUSB.
