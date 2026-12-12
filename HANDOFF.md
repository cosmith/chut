# Chut bench handoff

## 12 December 2026

The breadboard is assembled. The XIAO RP2350 runs the **Chut** build with the **Hex** hold-to-dictate shortcut ⌃⌥⇧⌘B. Hex is configured to use Chut, leaving the macOS default input unchanged. The owner confirmed that three consecutive dictations each appeared once and that the blue LED went out after every release.

**Recovery** — Unplug if keys stick. Hold the XIAO's onboard BOOT button while connecting USB and release it when the RP2350 drive appears. Copy [chut-test.uf2](firmware/release/chut-test.uf2) to that drive. This image has no keyboard. Avoid old firmware revisions that could trigger repeated paste.

See [BUILD.md](BUILD.md) for assembly and the [firmware guide](firmware/README.md) for flashing, serial fields, build commands and tests. The CAD is intended for an MX switch. The breadboard uses a four-legged tactile switch.

## Hardware checks

The [wiring diagram](docs/figures/chut-bench-wiring.svg) matches the bench. D6/GPIO0 drives BCLK, D7/GPIO1 drives LRCL and D8/GPIO2 reads DOUT. D9/GPIO4 goes to ground through the button. D10/GPIO3 drives the blue LED through a series resistor. The mic uses 3V3 and common ground. The Adafruit breakout pulls SEL low with 47 kΩ, so it remains open.

| Check | Observation |
|---|---|
| Chut Test | macOS enumerated UAC2 and CDC only. The meter received 48 kHz mono. |
| Button and LED | Three debounced presses and releases matched the physical LED, including the second release. |
| Tone and microphone | A 1 kHz tone peaked at −12 dBFS, then live levels varied with speech. Released windows were all zeros. |
| I2S and DMA | About 24,000 stereo frames per 500 ms. Left changed with sound, right stayed zero. Clock rates are calculated from the 150 MHz system clock and PIO program, without a scope measurement. |
| USB and host controls | About 500 packet callbacks per 500 ms. Both mute flags were clear and both gains were 0 dB. |
| Hex | The running app reported hold mode and Ctrl+Option+Shift+Cmd+B. Hex owns insertion. The firmware only presses the chord and releases all keys. |

## Second-open failure

The release in the remote history used a V chord that macOS applications could interpret as paste. Local commits already contained the B binding. In b786b25 the audio gate depended on a completed HID press and the LED could remain lit while waiting for release. Neither dependency is needed.

An independent failure reproduced **without pressing the button**. Two of four microphone opens separated by three seconds yielded no samples and a USB reconnect with the watchdog enabled. In Pico SDK 2.1.1's pinned TinyUSB, closing an allocated isochronous stream clears the FIFO but can leave the final IN buffer available. Re-arming an available buffer reaches a panic in `rp2040_usb.c`. A stalled main loop also stops key-up and LED handling. There was no fault trace from the original UF2.

Both images now retire EP1 IN on stream close. The Hex image also decouples audio and LED timing from keyboard completion, prioritizes key-up and has watchdog recovery. Eight consecutive opens with three-second gaps passed on the updated Hex image with one stable USB registry identity. The subsequent three Hex dictations also kept the same identity.

The diagnostic hardware measurements preceded the endpoint fix. The refreshed Chut Test UF2 was rebuilt and checked for audio and serial interfaces only. The final Hex image was flashed and tested on the board. Sleep and wake were covered by host state-machine tests only.
