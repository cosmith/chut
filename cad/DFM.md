# Can the stick be 3D printed?

Mostly yes, on an ordinary FDM printer. Since v21 the two shell halves print **lying flat on their split face**, with no supports. One part and two fits need real measurements before printing. The cap (the custom keycap) is the hardest part: the safest route is to get it resin printed.

This review is of the v20 CAD in `cad/build_models.py`. Overhangs and part overlaps were checked by script: `trimesh` measures each part in its print orientation, and a build123d check looks for overlaps between parts.

## Part sizes used

| Part | Size used | Source | Confidence |
|---|---|---|---|
| Seeed XIAO RP2350 | 21 × 17.8 mm | [Seeed wiki](https://wiki.seeedstudio.com/getting-started-xiao-rp2350/). Some shops say 17.5 mm wide. | Good |
| XIAO board thickness | 1.0 mm board, USB-C socket 3.2 mm tall | Assumed; Seeed doesn't publish it | **Measure** |
| Adafruit ICS-43434 (6049) | 16.5 × 12.7 mm (0.65 × 0.50 in), 1.6 mm board, sound port through the board | [Adafruit fab drawing](https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/downloads) | Good |
| Cherry MX switch | 15.63 mm square; 18.5 mm tall in total; 4 mm travel (triggers at 2 mm); 14 × 14 mm plate hole; 1.5 mm plate; 5 mm from the top of the plate to the bottom of the switch | [Cherry MX2A datasheet](https://cdn.sparkfun.com/assets/a/9/b/6/2/MX2A_RED-Datasheet-EN_US.pdf), [ai03 plate guide](https://wiki.ai03.com/books/case-and-plate-design/page/switch-dimensions-and-physical-specifications/revisions/97) | Good for the overall size |
| MX housing above the plate, stem height | 6.6 mm housing, stem top 10.2 mm above the plate | Derived from the 18.5 mm total minus the pins and the part below the plate | **Measure** |
| USB-C plug housing | 12 × 6.5 × 18 mm | No standard size; it varies by cable | **Measure** |
| Cable | 3.3 mm | Goobay listing | Good |

## How to print each part

| Part | Material | Orientation | Supports |
|---|---|---|---|
| Front and back halves | PLA or PETG, 0.12 mm layers | Flat on the split face, outside up | None |
| Switch plate | PLA or PETG | Flat | None |
| Cable boot | TPU 95A, or PLA for a test | Wide end down | None |
| Key | Resin recommended; FDM at 0.08 mm works for tests | Top face down | None |

**History of the orientation:**
- **v20, upright:** each half stood on its bottom end. The test print on a Bambu A1 mini failed: the bed moves along Y, and the 118 mm tall, 24 × 12 mm parts broke loose, tree supports and all.
- **v21, flat:** a round inner ceiling printed flat would need support all along its length. So the interior of each half is now a **pointed arch**: round up to 45°, straight 45° lines above, and a 10 mm flat top. The outside stays round, and the wall stays at least 2 mm everywhere. The arch costs a little room at the very top of each half. Nothing sits there, and the collision check still passes.

**Remaining overhang per half:** about 80 mm². That's a 5 mm-long round ceiling over the mic pocket, plus the 4 mm cable hole. The rest is about 0.8–1.1 cm² of short flat bridges, about 10 mm wide across the arch top.

**Changes so features start from the bed:**
- **Board rails:** a foot now reaches down to the split face, outside the board's edge.
- **Board end stop:** now a block standing on the split face.

**Grille:** the slits now sit in a vertical end wall. Because they're angled at 45°, their top edges are 45° overhangs and print without support.

## Checks

| Check | Result |
|---|---|
| Wall thickness | 2.0 mm, or 5 lines at 0.4 mm. Thinned to 1.6 mm around the mic. OK |
| Grille slits | 1.0 mm wide with 1.2 mm bars. OK at 0.4 mm. Print a test end first. |
| Overhangs, flat (v21) | About 80 mm² of steep overhang per half, plus short flat bridges across the arch top. No supports needed. OK |
| Part overlaps | None, apart from the two intended ones: the plug inside the USB socket, and the stand-in solid key around the switch |
| Mic board fit | Its diagonal is 19.8 mm against a 20 mm bore. Too tight, so the wall is thinned locally to give 20.8 mm. OK, check the print |
| Controller board fit | 17.8 mm wide in a 19.6 mm chord where it sits. OK |
| Screw bosses | M2 heat-set inserts in 3.2 mm holes, 6 mm teardrop bosses, M2 × 16 screws from the back. OK |
| Cable strain relief | A solid block at the bottom stops the plug housing, so a pull on the cable loads the shell, not the board's USB socket. OK, once the plug is measured |

## Issues found and fixed in the CAD

1. **The switch couldn't be fitted.** An MX switch clicks into its plate from the key side. The 15.2 mm key cutout is narrower than the 15.63 mm switch housing, so it couldn't go in from outside. **Fix:** the plate is a separate part. The switch clicks into it on the bench, then the plate drops into the front half. Four ribs hold it in the front half, and four posts on the back half clamp it when the shell closes.
2. **The LED window had no LED behind it.** The board's own LED is down by the cable, under the fingers. **Fix:** a 3 mm diffused LED goes behind the window, on two wires to a free pin. That needs a one-line firmware change: the LED pin.
3. **The mic board didn't fit the bore.** Fixed with the local wall thinning above.
4. **A screw collided with the plug.** The old lower screw at 14 mm went straight through the plug housing. **Fix:** the screws moved between parts, to 52 mm (below the switch) and 104 mm (between the key and the mic).
5. **Several features needed support upright.** **Fix:** the cable ring became a solid block, the bosses became teardrops, the plate posts became diamonds, and the mic shelf and board end stop got 45° undersides.

## Still open

1. **Key underside (highest risk).** The real key needs a cross-shaped socket for the switch stem, and a hollow that clears the top of the switch housing over the full 4 mm of travel.
   - The online data only gives the switch's total height, not the stem and housing heights separately. My derived numbers don't quite close: with them, the socket would bottom out on the housing before full travel.
   - **To do:** measure a real switch with calipers: the stem height above the housing, the housing-top size and the housing height above the plate. The cap is still modelled as solid.
   - At 14 mm wide, the key is close to the limit where it can surround the housing.
2. **Fit of the cross socket.** In FDM at 0.4 mm it's marginal. Print a strip of sockets at 4.0–4.3 mm and keep the one that grips. Or get the key resin printed (JLC3DP and similar, a few euros).
3. **Measure on arrival:**
   - the XIAO's thickness and USB socket position
   - the plug housing size, to set the plug pocket and stop block
   - the mic board's port position, which is about 1.5 mm off-centre (fine, the foam spreads it)
4. **Seam alignment.** The halves only meet at the screws. Add two locating pins or a tongue-and-groove so they don't shift sideways.
5. **Wiring.** Seven wires run from the board to the mic (5: 3V, GND, BCLK, LRCL, DOUT), the switch (2) and the LED (2, sharing GND where possible). There's a channel past the switch on either side, about 3 mm.
6. **Plate fit.** Print it at 14.0 mm and a 14.1 mm variant. The switch clips need a snug hole.

## Assembly order

1. Solder short silicone wires to the mic, switch and LED.
2. Click the switch into the plate.
3. In the front half:
   - Place the plate on its ribs.
   - Glue the LED behind the window.
4. In the top end:
   - Lay the foam disc into the pocket.
   - Place the mic board on top, port up, on the shelf.
5. Thread the cable through the boot and the bottom hole, plug it into the XIAO, and solder the wires.
6. In the back half:
   - Slide the XIAO onto its rails, with the plug housing resting on the stop block.
7. Close the halves and fit two M2 screws into the heat-set inserts.
8. Press the key onto the stem from outside.
