# Building Chut

Three phases, with a working check at the end of each:

1. **Bench test:** flash the board, wire the parts with their final wire lengths, and test on the Mac. Nothing goes in the shell yet.
2. **Measure:** a few calipers readings so the next CAD revision fits the real parts.
3. **Assemble:** fit everything into the printed shell.

Don't skip phase 1. Every fault is easier to fix while the joints are still reachable.

## What you need

- **Electronics:** XIAO RP2350, ICS-43434 mic breakout, four-legged tactile button and blue LED for the bench, MX switch and 3 mm LED for the shell, USB-C cable
- **Resistor for the LED:** 100 Ω for a white, blue or purple LED; 220 Ω for red, yellow or green
- **Wire:** thin silicone wire, 28–30 AWG, ideally several colours
- **Small parts:** heat-shrink tubing, Kapton tape or electrical tape
- **Tools:** soldering iron with a fine tip, flux, flush cutters, tweezers, calipers
- **Printed parts:** from `print/`, once phase 1 works

## Phase 1: bench test

### 1. Start with the keyboard-free firmware

1. Hold the XIAO's onboard **BOOT** button and connect USB. Release BOOT when the **RP2350** drive appears.
2. Copy `firmware/release/chut-test.uf2` to that drive. Avoid older keyboard images that could repeatedly paste.
3. Allow the accessory if macOS asks. Check for **Chut Test** under System Settings > Sound > Input, then unplug before moving any wires.

### Breadboard wiring

![Top view of the XIAO RP2350 with USB on the right, wired to an ICS-43434, a button and an optional LED](docs/figures/chut-bench-wiring.svg)

Disconnect USB before moving wires. Connect the XIAO GND pin to the same ground rail as the microphone and the switch. Wire colors in the drawing identify signals. The [Adafruit breakout](https://github.com/adafruit/Adafruit-I2S-MEMS-Microphone-Breakout-PCB) has a 47 kΩ pull-down on SEL, so the jumper to ground is optional on that board.

On a four-legged tactile button, use two terminals that connect only when pressed. Wire D9 to one and GND to the other. The external LED on D10 follows the debounced button even when no app is recording.

### 2. Cut the wires to their final lengths

These lengths fit the stick, so the bench wiring goes straight into the shell later.

| Wire | From XIAO pad | To | Length |
|---|---|---|---|
| 3V | 3V3 | Mic **3V** | 85 mm |
| GND | GND | Mic **GND** | 85 mm |
| BCLK | D6 | Mic **BCLK** | 85 mm |
| LRCL | D7 | Mic **LRCL** (word select) | 85 mm |
| DOUT | D8 | Mic **DOUT** | 85 mm |
| Switch | D9 | Switch pin 1 | 55 mm |
| Switch GND | GND | Switch pin 2 | 55 mm |
| LED | D10 | Resistor, then the LED's **long leg** (anode) | 70 mm |
| LED GND | GND | LED's **short leg** (cathode) | 70 mm |

- **Ground:** the three ground wires can share the XIAO's single GND pad. Twist and tin them together first, or run one ground to the switch and continue on from there to the LED.
- **Mic SEL pin:** leave open on the Adafruit breakout for the left channel. A direct connection to GND also selects left.

### 3. Solder

1. **Mic board first:** solder from the side with the pin labels. Keep the joints flat; the board sits under the grille with its sound hole facing out.
2. **XIAO:** solder to the top-side pads. Leave the bottom side flat, because it rests on the rails.
3. **LED:** put the resistor in the anode wire, close to the LED, and cover it with heat-shrink.
4. **Switch:** its two pins have no polarity.

Do **not** snap the switch into a plate yet; that comes in phase 3.

### 4. Test on the Mac

1. Open a QuickTime audio recording with **Chut Test** selected. Hold the button while speaking for three seconds, then release for three seconds. Repeat twice.
2. Check for a brief tone, speech and then silence on each cycle. Check that the blue LED turns off every time. For a flat meter, use the [serial diagnostics and Mac level meter](firmware/README.md#diagnostics-on-macos).
3. Confirm that Hex uses ⌃⌥⇧⌘B in hold mode. Only after the bench tests pass, use onboard BOOT to flash the current `firmware/release/chut.uf2`. Select **Chut** in Hex.
4. Dictate into a blank document several times. Hex should insert each phrase once. If a key sticks, unplug Chut and return to Chut Test using onboard BOOT.

## Phase 2: measure (calipers)

These numbers aren't published anywhere, and the CAD needs them:

| What | How | Why |
|---|---|---|
| Switch: height of the stem's top above the top of the housing | Switch unpressed | Key socket depth and clearance |
| Switch: housing top, its flat top face width | Across the top | Key hollow size |
| Switch: housing height above the plate | From the clip ledge to the housing top | Plate depth in the tube |
| USB-C plug housing on your cable | Width × thickness × length of the plastic part | Plug pocket and stop block |
| XIAO: total thickness, board plus USB socket | Thickest point | Board rails |
| Fit test T2: which socket (1–4) grips the stem? | Press the switch stem in | Key socket size |
| Fit test T3: which hole does the switch click into firmly? | Push the switch in from the top | Plate hole |
| Fit test T4: does the snap click? Too stiff or too loose? | Press the two pieces together | Snap bumps |

## Phase 3: assemble into the shell

1. **Inserts (optional):** if you're using screws, press the two M2 heat-set inserts into the front-half bosses with the iron at 180–190 °C for PLA.
2. **Switch and key:**
   - Click the switch into the two ledges in the back half, from the open side, so its flange sits in the nook between the lips. (Option B: click it into the separate square plate instead.)
   - Press the key onto the switch stem now. The key flares out below the tube surface, so it can't go in through the cutout from outside.
3. **Front half:**
   - Option A: nothing to do here; the key goes through the cutout when you close the halves in step 8.
   - Option B: from inside, feed the key up through the cutout, then lower the plate onto its four ribs.
   - Push the LED into the window from inside, with a drop of hot glue behind it.
4. **Top end:**
   - Lay the foam disc into the pocket.
   - Put the mic board on top, **sound hole toward the grille**, resting on the shelf.
5. **Cable:**
   - Plug the cable into the XIAO with the host end disconnected.
   - For the [v32 braided Anker shell](print/README.md#braided-anker-cable-v32), seat the wide plug shoulder inside the end wall and guide the braid through the flared slot. Skip the separate boot.
   - For the [v31 wired shell](print/README.md#wired-xiao-and-molded-usb-c-collar-v31), let the molded collar pass straight through the slot. Check the shoulder against the end stop. Skip the separate boot.
   - For the original shell, curve the cable gently toward the centre of the exit. Dry-fit the two boot halves around it. Bond each wide end to its own shell half with an adhesive compatible with the printed materials. Keep glue clear of the seam and cable.
6. **Back half:** lay the XIAO on its rails, components facing the front half.
7. **Wires:** route them along the sides, past the switch. Tape them down with Kapton if they spring up.
8. **Close:**
   - Line up the tongue with the groove and press the halves together until they click.
   - Optionally add the two M2 × 14 mm screws from the back.
9. **Test again:** repeat the phase 1 tests. The key only comes off with the shell open.

**Firmware updates with the Hex build:** hold the key while plugging in the cable, for about half a second. The RP2350 drive appears; copy the new `.uf2` onto it.
