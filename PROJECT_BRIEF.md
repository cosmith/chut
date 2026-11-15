# Push-to-talk USB mic: project brief

A tiny handheld USB microphone for talking softly to AI agents (the Claude desktop app on a Mac) in an open office. You pick it up from the desk, rest its top just under your lower lip, hold a thumb button while you speak, and put it back down.

Built from off-the-shelf parts and a 3D-printed shell. No custom PCB for now.

Status (15 November 2026): requirements and concept settled, parts ordered, shape being explored with playdough models. First firmware written and building (`firmware/`), not yet tested on hardware.

## Requirements

- **Use:** dictation to the Claude desktop app on macOS, many short bursts a day.
- **Voice:** very soft speech, so the mic sits 1–2 cm below the lips. Speech-to-text accuracy matters more than studio sound.
- **Button:** hold to talk, walkie-talkie style. While held, the device sends a keyboard shortcut and its audio is live; otherwise it sends silence.
- **Size and look:** small and cute, roughly lip-balm sized. No stand, cradle or base: it lies flat on the desk. No foam ball on the head.
- **Connection:** wired USB-C with a thin, flexible cable.
- **Platform:** macOS only. Standard USB audio and USB keyboard, no drivers.

## Concept

- **Form:** two shortlisted shapes from the playdough models, both pressable with either the thumb or the index finger:
  - **Stick:** about 110–125 mm long and 32–36 mm wide, a raised button pad on the front face near the top.
  - **Walkie-talkie:** a flat slab about 100–110 mm long and 60 mm wide, a button on one edge near the top.
  - Sizes are rough estimates from an angled photo; accurate measurements pending. Both are longer than the first 60 mm estimate, because the hand wants to wrap all four fingers around it. The parts need about 22 mm of width and 20 mm of depth at the switch.
  - The pistol grip model was dropped.
- **Grille:** on the top end, slanted 30–45° toward the user, held just under the mouth so the voice reaches it and the breath passes over it.
- **Foam:** 5–8 mm of open-cell foam fills a pocket between the grille and the mic, with fine mesh under the grille. The mic's port is sealed so it only connects to the foam pocket.
- **Button:** a thumb button on the same face as the grille, below it. The index finger braces the back. It uses a full-size keyboard switch with a custom 3D-printed cap.
- **Layout inside:** in line, top to bottom: mic, switch, controller board. The board's own USB-C socket sits at the tail, so the cable is detachable.
- **On the desk:** lies on its flat back, button and grille facing up, on a non-slip surface.
- **Indicator:** the board's LED shows when audio is live. It isn't visible at the mouth, so the app's own recording indicator matters.

### Directions considered and dropped

- **Baton (130 mm wand) in a weighted leaning cradle:** dropped as too bulky; the user doesn't want a base.
- **Foam ball head:** dropped on looks; the foam goes inside the shell.
- **Face mask cup for privacy:** not needed; the goal is low volume, not hiding the speech.
- **Index-finger side button:** the thumb button on the front was preferred. It presses straight through the device, so the mic stays on the lip.

## Electronics

| Part | Choice | Notes |
|---|---|---|
| Controller | Seeed XIAO RP2350, without header | Native USB, 21 × 17.8 mm. Chosen over the Waveshare RP2040-Zero because the in-stock Waveshare has pre-soldered pins. |
| Mic | Adafruit ICS-43434 I2S MEMS breakout (ADA6049) | Digital, bottom-ported, omnidirectional. Two ordered, so a second mic can later be used for noise reduction on the same I2S bus (one set to left channel, one to right). |
| Switch | To be chosen by testing | MX-compatible cross stem so one printed cap fits all candidates. |
| Cable | Thin silicone USB-C, USB 2.0 | About 3 mm. To buy separately. |

Firmware plan: C with the Raspberry Pi Pico SDK and TinyUSB. The device appears as a 48 kHz, 16-bit mono USB microphone plus a USB keyboard.

- **Press:** sends the shortcut that starts the Claude app's dictation, then unmutes after about 30 ms with a short fade-in, so the click isn't recorded.
- **Release:** keeps audio live for about 200–300 ms so the last syllable isn't clipped, then fades out and sends the stop action.
- **Filtering:** a high-pass filter around 100 Hz against handling noise and close-talk bass.
- **Gain:** set by the macOS input volume slider.

### Where the text goes

Target: type into whichever app is focused (mainly the Claude desktop app's Code tab and Codex). If nothing suitable is focused, bring the Claude app forward first.

- **Dictation engine:** the ChatGPT Mac app's system-wide dictation. It types into whichever app is focused (Claude, Codex, anything), already works for the user in French, and its shortcut is "hold to dictate, or double-tap for hands-free", currently Cmd+D. Hold-to-dictate matches the mic's button exactly.
- **Shortcut:** rebind ChatGPT's dictation from Cmd+D to a key nobody types by hand, so it can't clash with Cmd+D in other apps and only the mic triggers it. Preferred: F19 if ChatGPT's shortcut recorder accepts it, otherwise a rare combination such as Ctrl+Option+Cmd+D. The firmware holds that key down for exactly as long as the button is pressed, plus the release tail.
- **Mic selection:** ChatGPT, or macOS input settings, must use the mic as input.
- **"Nothing focused, use Claude" (optional):** a small Hammerspoon script can watch for the same key and, if no text field is focused, bring the Claude app forward first. Only worth adding if it turns out to be needed.
- **Fallbacks:** the Claude app's own dictation; other system-wide tools (Superwhisper, VoiceInk); macOS built-in dictation.

## Parts ordered

**BerryBase (Germany), 15 Nov 2026:**

| Item | Qty | Price |
|---|---|---|
| Adafruit ICS-43434 mic | 2 | €17.80 |
| Foam microphone windscreen (to cut up) | 1 | €3.90 |
| Seeed XIAO RP2350, without header | 3 | €19.50 |
| Cherry MX Red (linear, 45 cN) | 1 | €1.61 |
| Cherry MX Clear (tactile, 65 cN) | 1 | €1.28 |
| Cherry MX Speed Silver (linear, 45 cN, 1.2 mm trigger) | 1 | €1.64 |

Items total €45.73, plus €9.90 shipping (the earlier quoted rate; the order total wasn't checked). BerryBase estimated delivery for 16–18 Nov.

**InputGear (Germany), 15 Nov 2026:** one each of four silent linear switches, €4.67 delivered.

| Switch | Force (as listed) |
|---|---|
| Outemu Butterfly Silent | 37 g |
| Outemu Honey Peach V3 | 40 g |
| Gateron Oil King Pink Silent | 45 g |
| Gateron EF Silent Yellow | 50 g |

**Still to buy:**
- **Cable:** thin USB-C cable, USB-C to USB-C, USB 2.0, silicone jacket, 1.5–2 m.
- **Fasteners:** M2 heat-set inserts for 3D printing, about 3–4 mm long, with M2 × 6–8 mm screws.
- **Wire:** thin hookup wire, about 28–30 AWG, if none at home.
- **Mesh:** fine fabric mesh for under the grille.

## Switch test plan

There are seven candidates in total: the three Cherry switches (plain linear, tactile, short-trigger linear) and the four silent linears.

1. **Feel:** press each into the playdough model at the thumb position and hold for 30 seconds. Note fatigue and accidental triggering.
2. **Noise:** with the mic working, record a press and release of each at about 2 cm from the mic. Listen especially at the end of each utterance, where an undamped switch's release clack lands.
3. **Score:** give each switch a 1–5 score for feel and for noise, and pick the best combined score.

Expected outcome: a silent linear around 37–45 g. The Cherry switches clack on release, but they let the cap and firmware work start.

## Design notes for the shell

**Button feel:**
- The cap moves only one way, with no wobble.
- No free play before the switch engages.
- The cap stops on the case, not the switch, ideally on a soft pad.
- Everything in the force path is stiff.

**Mic isolation:**
- The mic board sits on a foam gasket, not screwed down rigidly.
- Thin wires with slack between parts.

**Print:**
- Two shell halves, 1.6–2 mm walls, about 0.3 mm clearance around parts.
- A tongue-and-groove seam, closed with M2 screws into heat-set inserts.
- Print a strip of test sockets at slightly different sizes to fit the cap to the switch stem.

## Visual style

These directions were explored, each with real references; no choice made yet:

| Direction | References |
|---|---|
| Playful industrial | Teenage Engineering |
| Braun functional | ET66 calculator |
| Quiet and soft | Muji, Naoto Fukasawa |
| See-through toy | Game Boy Color, iMac G3 |
| Cute character | Tamagotchi |
| Pop geometry | Sottsass, Memphis |

The current leaning is a cute, chubby shape with a restrained palette: light grey or off-white body, one bright accent button.

## Next steps

1. Build playdough models of the shape. Photograph the keepers next to a ruler.
2. Pick a visual style and brief an image model for renders of the chosen shape.
3. When parts arrive, flash `firmware/release/ptt_mic.uf2` and test on bare boards (see `firmware/README.md`): audio on the Mac, dictation through ChatGPT into Claude and Codex, and the switch noise comparison.
4. Design the shell in CAD around the measured parts and the chosen switch.
