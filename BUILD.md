# Building Chut

Three phases, with a working check at the end of each:

1. **Bench test:** flash the board, wire the parts with their final wire lengths, and test on the Mac. Nothing goes in the shell yet.
2. **Measure:** a few calipers readings so the next CAD revision fits the real parts.
3. **Assemble:** fit everything into the printed shell.

Don't skip phase 1. Every fault is easier to fix while the joints are still reachable.

## What you need

- **Electronics:** XIAO RP2350, ICS-43434 mic breakout, one switch (start with the Cherry MX Red), 3 mm LED, USB-C cable
- **Resistor for the LED:** 100 Ω for a white, blue or purple LED; 220 Ω for red, yellow or green
- **Wire:** thin silicone wire, 28–30 AWG, ideally several colours
- **Small parts:** heat-shrink tubing, Kapton tape or electrical tape
- **Tools:** soldering iron with a fine tip, flux, flush cutters, tweezers, calipers
- **Printed parts:** from `print/`, once phase 1 works

## Phase 1: bench test

### 1. Flash the board, before soldering anything

1. Hold **BOOT** on the XIAO and plug it into the Mac. A drive called **RP2350** appears.
2. Copy `firmware/release/chut.uf2` onto it. The board reboots and the drive disappears.
3. The board's LED should now blink slowly, then go off once the Mac recognises it.
4. If macOS opens the **Keyboard Setup Assistant**, close it.
5. In **System Settings > Sound > Input**, check that **Chut** is listed.

If Chut is listed, the USB side works. Unplug before soldering.

### Breadboard wiring

![Top view of the XIAO RP2350 with USB on the right, wired to an ICS-43434, a button and an optional LED](docs/figures/chut-bench-wiring.svg)

Disconnect USB before moving wires. Connect the XIAO GND pin to the same ground rail as the microphone and the switch. Wire colors in the drawing identify signals. The [Adafruit breakout](https://github.com/adafruit/Adafruit-I2S-MEMS-Microphone-Breakout-PCB) has a 47 kΩ pull-down on SEL, so the jumper to ground is optional on that board.

If Chut appears in Sound but the meter stays flat, unplug USB and hold the external switch while reconnecting. Keep holding for one second. The Chut firmware should open the RP2350 drive if D9 reads low. Unplug and reconnect with the button released to resume normal use. Select Chut and hold the button while speaking.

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
- **Mic SEL pin:** on the mic board, bridge **SEL** to **GND** with a short scrap of wire. This makes it the left channel, which is what the firmware reads.

### 3. Solder

1. **Mic board first:** solder from the side with the pin labels. Keep the joints flat; the board sits under the grille with its sound hole facing out.
2. **XIAO:** solder to the top-side pads. Leave the bottom side flat, because it rests on the rails.
3. **LED:** put the resistor in the anode wire, close to the LED, and cover it with heat-shrink.
4. **Switch:** its two pins have no polarity.

Do **not** snap the switch into a plate yet; that comes in phase 3.

### 4. Test on the Mac

1. **Recording:** plug in, open QuickTime Player > New Audio Recording, and pick **Chut**.
   - Without pressing the switch, the level meter stays flat.
   - Hold the switch and speak softly about 2 cm from the mic's hole. The level moves.
   - Record a few seconds and play it back. There should be no click at the start, and your last word shouldn't be cut.
2. **LED:** it lights while you hold the switch.
3. **Dictation:** focus a text field, hold the switch and speak. ChatGPT's dictation (⌃⌥⇧⌘B) should type what you said.
4. **Volume:** if the sound is too quiet or too loud, adjust the input volume slider in System Settings > Sound.

**If something doesn't work, send me:**
- what you see: a flat meter, noise, or no device at all
- a photo of both sides of the solder joints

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
   - Plug the cable into the XIAO. Lay the cable in the slot below the plug, curving it gently toward the centre of the exit.
   - Dry-fit the two boot halves around the cable. Bond each wide end to its own shell half with an adhesive compatible with the printed materials. Keep glue clear of the seam and cable.
6. **Back half:** lay the XIAO on its rails, components facing the front half.
7. **Wires:** route them along the sides, past the switch. Tape them down with Kapton if they spring up.
8. **Close:**
   - Line up the tongue with the groove and press the halves together until they click.
   - Optionally add the two M2 × 14 mm screws from the back.
9. **Test again:** repeat the phase 1 tests. The key only comes off with the shell open.

**Firmware updates later:** hold the key while plugging in the cable, for about half a second. The RP2350 drive appears; copy the new `.uf2` onto it.
