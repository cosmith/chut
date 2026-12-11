# Can the stick be 3D printed?

The v29 A1 mini [button project](../print/Chut-v29-A1-mini.3mf) pairs the upright section with a top-up key. Tree supports go inside the key only. The full shell prints upright as a tied pair (option A) or flat (option B).

The assembly uses the Cherry MX reference STEP. Check the real switch, USB plug and board dimensions before committing to a full print.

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
| Shell, option A | PLA or PETG, 0.12 mm layers | Both halves upright, facing each other 2.3 mm apart, joined by 8 break-off ties | None |
| Shell, option B | PLA or PETG | Each half flat on its split face, plus two loose tongue strips | None |
| Switch plate | PLA or PETG | Flat | None |
| Cable boot | TPU 95A, or PLA for a test | Wide end down | None |
| Key | PLA or PETG at 0.08 mm | Top up, on its skirt rim. The dished top is the last layers, and the cross socket is still a vertical hole. | Inside only, under the ceiling. The socket starts on the bed. |

**How the orientation evolved:**
- **v20:** single halves stood upright. On a Bambu A1 mini, which moves its bed along Y, the 24 × 12 mm footprints broke loose.
- **v21:** halves printed flat, with a pointed-arch interior: round up to 45°, then straight 45° lines with a 10 mm flat top, so no supports are needed. That was stable, but the round outside shows layer steps at the crown.
- **v22:** both halves upright together. Eight 0.8 × 1 mm ties join them across the gap: 2 on the screw bosses (beside the holes), 2 on the cable block and 4 on the seam bead. Together they stand like a full 24 × 26 mm tube and get the best surface finish.

The flat option stays as a fallback. The arch interior suits both.

## Seam: tongue, groove and snap (v22)

- **Bead:** a 0.8 mm bead along the inside of the seam, running from 4 mm to 106 mm, thickens the wall enough for a groove.
- **Tongue:** on the back half, 0.8 mm wide, reaching 1.2 mm past the seam.
- **Groove:** in the front half, 1.0 mm wide and 1.5 mm deep. That leaves walls of 0.8 mm outside and 1.0 mm inside.
- **Snap bumps:** four of them, at 15, 40, 70 and 95 mm. Each is a 0.4 mm radius bump on the tongue's outer face, overlapping the groove wall by 0.3 mm on the way in, then dropping into a 0.45 mm radius dimple. Closed, the halves don't overlap at all (checked by script).
- **Board position:** the controller board moved 1.3 mm toward the front. The front half's board clips then end before the seam instead of crossing it, which would have left loose slivers in the print.
- **Flat option:** both halves get grooves, and two loose 0.8 × 2.6 mm strips act as the tongue.

## Checks

| Check | Result |
|---|---|
| Wall thickness | 2.0 mm, or 5 lines at 0.4 mm. Thinned to 1.6 mm around the mic. OK |
| Grille slits | 1.0 mm wide with 1.2 mm bars. OK at 0.4 mm. Print a test end first. |
| Overhangs, flat (v21) | About 80 mm² of steep overhang per half, plus short flat bridges across the arch top. No supports needed. OK |
| Part overlaps | The modeled plug enters the socket and the switch clips engage the ledges. The cap clears the housing at 4 mm travel. |
| Mic board fit | Its diagonal is 19.8 mm against a 20 mm bore. Too tight, so the wall is thinned locally to give 20.8 mm. OK, check the print |
| Controller board fit | 17.8 mm wide in a 19.6 mm chord where it sits. OK |
| Screw bosses | M2 heat-set inserts in 3.2 mm holes, 6 mm teardrop bosses, M2 × 14 screws from the back. The blind hole leaves 0.6 mm at the tip. |
| Cable strain relief | A solid block at the bottom stops the plug housing, so a pull on the cable loads the shell, not the board's USB socket. OK, once the plug is measured |

## Issues found and fixed in the CAD

1. **The switch couldn't be fitted.** An MX switch clicks into its plate from the key side. The 15.2 mm key cutout is narrower than the 15.63 mm switch housing, so it couldn't go in from outside. **Fix:** the plate is a separate part. The switch clicks into it on the bench, then the plate drops into the front half. Four ribs hold it in the front half, and four posts on the back half clamp it when the shell closes. **v26:** the loose plate could slide around, so for the upright halves (option A) it became two clip ledges built into the back half, with lips that locate the switch flange. The switch clicks in with the shell open, and the key passes out through the cutout as the front half closes. The flat halves (option B) keep the loose plate, because the ledges reach past the split face. **v27:** after the first fit check, the switch and key sit 1 mm deeper, and the key cutout's clearance went from 0.3 to 0.5 mm because the key rubbed on its way back up.
2. **The LED window had no LED behind it.** The board's own LED is down by the cable, under the fingers. **Fix:** a 3 mm diffused LED goes behind the window, on two wires to a free pin. That needs a one-line firmware change: the LED pin.
3. **The mic board didn't fit the bore.** Fixed with the local wall thinning above.
4. **A screw collided with the plug.** The old lower screw at 14 mm went straight through the plug housing. **Fix:** the screws moved between parts, to 52 mm (below the switch) and 104 mm (between the key and the mic).
5. **Several features needed support upright.** **Fix:** the cable ring became a solid block, the bosses became teardrops, the plate posts became diamonds, and the mic shelf and board end stop got 45° undersides.

## v29 fit checks

- The key and T2 socket 2 share the 4.15 × 1.35 mm cross. The post and rim share a first layer. The lower side walls are about 0.9 mm thick and the roof above the cross is about 3.57 mm thick.
- At 4 mm travel, the reference housing has 0.24 mm clearance to the key. Verify the return stroke with the actual switch and T5.
- The curved pin recess leaves a 1.2 mm shell wall. Keep solder joints low and dry-fit the back.
- Two stops grow from the board rails. This removes the floating span above the XIAO.
- The cable stop sits 0.3 mm below the modeled overmold. Check the plug length and cable bend against the actual cable. The two boot halves fit around a 3.3 mm cable with a 3.6 mm bore.

Follow the [assembly sequence](../BUILD.md#phase-3-assemble-into-the-shell). Fit the key before closing the shell.
