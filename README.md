# Sotto

![Sotto lying on a desk, with its grille end and purple key facing the camera](docs/images/hero.jpg)

Sotto is a small handheld USB microphone for dictating to AI agents on a Mac, at a very low voice, in an open office. You pick it up from the desk and rest its top end just under your lower lip. Then you hold the purple key while you speak. When you let go, the words you said are typed into whichever app has focus, e.g., the Claude desktop app or Codex.

The name comes from "sotto voce", which is Italian for speaking in a low voice.

The microphone is built from parts you can buy off the shelf and a 3D-printed shell, so there's no custom circuit board. As of late November 2026, the parts have arrived and the shell is ready for a test print. The firmware builds, but it hasn't run on the board yet.

## How it works

The microphone shows up on the Mac as a standard USB microphone and a USB keyboard, so it needs no drivers. The keyboard is only there to hold down one shortcut, Option+Shift+Cmd+V, which starts hold-to-dictate in the ChatGPT Mac app. ChatGPT then types what you said into the app that has focus.

The firmware handles each press in order:

1. When you press the key, the firmware holds the shortcut down right away. It turns the audio on 30 ms later with a short fade-in, so the click of the switch isn't recorded.
2. While you talk, the firmware removes rumble below 100 Hz and adds 12 dB of gain. You set the final level with the input volume slider in macOS.
3. When you let go, the audio stays on for 250 ms so your last word isn't cut. The firmware then fades the audio out and releases the shortcut.

A small LED above the key lights up while the audio is on. Between uses, the microphone lies flat on its back on the desk, with the key facing up.

![The microphone seen from above, lying on the desk with its cable curving away](docs/images/overhead.jpg)

## The design

<p>
  <img src="docs/images/top_end.jpg" width="49%" alt="Close-up of the chamfered top end, with diagonal slits cut into the shell">
  <img src="docs/images/key.jpg" width="49%" alt="Close-up of the purple key and the LED above it">
</p>

The shell is a round tube 24 mm across and 118 mm long, which is the narrowest tube that fits a full-size keyboard switch. The tube is fully round, so you can hold it with your thumb on the key, or turn it over and press the key with your index finger.

| Part | Description |
|---|---|
| Top end | The end has a 2 mm chamfer at 45°, and the grille is a set of diagonal slits cut into the shell. The microphone sits behind the slits on a foam pad. |
| Key | The key is a custom 3D-printed keycap, 14 × 24 mm, on one MX-compatible keyboard switch. It stands 3.5 mm above the shell. |
| LED | The LED sits above the key, where your fingers don't cover it. |
| Cable | The USB-C plug sits inside the shell, and only a thin cable leaves through a soft boot at the bottom. |
| Shell | The two halves join with a tongue and groove and snap shut. Two M2 screws can add extra clamping. |
| Size | The microphone measures 24 × 27 × 127 mm, including the key and the cable boot. |

## Inside the shell

<p>
  <img src="docs/images/open.jpg" width="49%" alt="The shell opened, with the parts in the front half and the empty back half beside it">
  <img src="docs/images/exploded.jpg" width="49%" alt="An exploded view of the back half, the controller board, the switch and the front half">
</p>

The parts sit in a line along the tube, joined by thin wires that run along the sides of the shell. From the top end to the bottom end, the parts are:

1. the microphone board, on a foam pad behind the grille
2. the switch, clipped into a printed plate, with the key on top
3. the controller board, lying on two rails, with the cable's USB-C plug in its socket

## Parts

| Part | Choice |
|---|---|
| Controller | Seeed XIAO RP2350, without header pins |
| Microphone | Adafruit ICS-43434 I2S MEMS microphone breakout (ADA6049) |
| Switch | Any MX-compatible switch. The first build uses a Cherry MX Red, and seven candidates will be compared for feel and noise. |
| LED | A 3 mm diffused LED, white or purple, with a 100 to 220 Ω resistor |
| Cable | A thin silicone USB-C to USB-C cable, USB 2.0 |
| Small parts | 28 to 30 AWG silicone wire, a thin foam disc, and optionally two M2 heat-set inserts with M2 × 16 mm screws |

The microphone is digital, so the controller reads its samples directly over I2S. I2S is a common serial connection for sending audio between chips. The full parts list with prices is in [PROJECT_BRIEF.md](PROJECT_BRIEF.md).

## Getting started

The full steps are in [BUILD.md](BUILD.md), which splits the build into a bench test, a few measurements, and the final assembly. Here is the short version:

1. Hold the BOOT button on the XIAO while you plug it into the Mac, and copy `firmware/release/ptt_mic.uf2` onto the RP2350 drive that appears.
2. Wire the microphone, switch and LED as shown in `BUILD.md`, and test them with QuickTime before anything goes into the shell.
3. Print the parts in `print/`, starting with the small test pieces that check how the key and the switch plate fit.
4. Assemble the shell as described in phase 3 of `BUILD.md`.

Before the first use, select the microphone as the input device in System Settings > Sound, where the firmware still lists it as PTT Mic. In the ChatGPT Mac app, set the dictation shortcut to Option+Shift+Cmd+V. macOS may open the Keyboard Setup Assistant the first time, because the microphone is also a keyboard. You can close it.

Once the board is inside the shell, you can't reach its BOOT button. To update the firmware, hold the key while you plug in the cable, and the RP2350 drive appears again.

### Building from source

The firmware is written in C with the Raspberry Pi Pico SDK and TinyUSB. You need CMake, Ninja and the Arm GNU toolchain.

```bash
git clone --depth 1 --branch 2.1.1 https://github.com/raspberrypi/pico-sdk.git
git -C pico-sdk submodule update --init --depth 1 lib/tinyusb
export PICO_SDK_PATH=$PWD/pico-sdk

cd firmware
cmake -S . -B build -G Ninja
ninja -C build    # writes build/ptt_mic.uf2
```

The shell is a parametric model in [build123d](https://github.com/gumyr/build123d), and the images are rendered in Blender 4.

```bash
pip install build123d
python3 cad/build_models.py                 # writes cad/out/*.step and *.stl
python3 cad/export_print.py                 # writes the print files in print/
blender -b --python cad/render_readme.py    # writes the images in docs/images/
```

## Repository layout

| Path | Contents |
|---|---|
| [`firmware/`](firmware/) | The C firmware, and a prebuilt `.uf2` file in `firmware/release/` |
| [`cad/`](cad/) | The build123d model, the Blender render scripts, and the design history |
| [`print/`](print/) | Print-ready STL files and slicer settings for a Bambu Lab A1 mini |
| [`docs/build-guide/`](docs/build-guide/) | An illustrated build guide as a single HTML page |
| [`BUILD.md`](BUILD.md) | Wiring, wire lengths, tests and assembly steps |
| [`PROJECT_BRIEF.md`](PROJECT_BRIEF.md) | Requirements, design decisions, and the parts list with prices |
| [`HANDOFF.md`](HANDOFF.md) | Notes for debugging the firmware on a Mac with the board plugged in |

## Design history

![Four earlier versions side by side, from a white boxy stick to the current dark grey round stick](docs/images/history.jpg)

The design went through 26 versions in CAD, shown from left to right in the strip above. The first version compared a boxy stick with a walkie-talkie shape, in white with an orange key. By version 5 the colours had changed to a dark grey shell with a purple key, and version 10 compared three round sticks with different keys. The rightmost image is version 26, which is the current design. The renders for most versions are in [`cad/renders/history/`](cad/renders/history/).
