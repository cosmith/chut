# Printing the Chut stick

## XIAO closer to the key (v33)

Open the [119 mm shell](Chut-v33-Anker-shell-A1-mini.3mf) or [60 mm fit test](Chut-v33-Anker-fit-A1-mini.3mf) as a Bambu Studio project. Use the A1 mini, 0.4 mm nozzle, textured PEI plate and PLA at 100% scale. Keep the 8 mm brims and tree supports. Reuse your keycap. The slicer estimates 6 h 03 min and 35.3 g for the full shell, or 2 h 46 min and 15.1 g for the fit test.

![Before and after moving the XIAO toward the key](../cad/renders/history/v33_xiao.png)

Use both v33 halves. The XIAO, rails and Anker stop move 3 mm toward the key. The cable end thickens to 5.5 mm and the opening stays 5.4 mm wide. The estimated 46 mm seated length and assembly steps below still apply. Route the wires along the sides of the screw post. The centre gap between the board edge and post is only 1 mm. Dry-fit without screws before powering up.

## Braided Anker cable (v32)

Use this version when the braid starts directly at the black plug body. The photos suggest a 20 mm plug body and about 46 mm from the far edge of the XIAO to the start of the braid with the cable fully seated. The model allows 47 mm between the end stops, including 0.5 mm clearance at each end for a 46 mm assembly. Verify the fit before printing the full shell.

![Open v32 test with simplified XIAO and cable, showing the plug shoulder and screw post](../cad/renders/history/v32_anker.png)

| A1 mini project | Estimated time | PLA |
|---|---:|---:|
| [60 mm fit test](Chut-v32-Anker-fit-A1-mini.3mf) | 2 h 41 min | 14.5 g |
| [119 mm shell](Chut-v32-Anker-shell-A1-mini.3mf) | 6 h 04 min | 34.8 g |

Open as a project in Bambu Studio with a 0.4 mm nozzle, textured PEI plate and PLA. Keep 100% scale, 0.12 mm layers, four walls, upright orientation, tree supports and 8 mm brims. Use both v32 halves together. Reuse the keycap and omit the printed cable boot.

1. Remove brims and supports, especially beneath the rails. Leave the host end unplugged. Seat the plug fully in the board.
2. Rest the XIAO on its rails with components facing the lid. Only the braid passes through the flared 5.4 mm slot. Keep wires beside the screw post and clear of the seam.
3. Close the test by hand without screws. Check that the board lies flat, the braid moves freely at the rim and the plug stays seated. If the halves need force, stop and check the seated length and wire routing.

## Wired XIAO and molded USB-C collar (v31)

Start with the [60 mm fit test](Chut-v31-XIAO-fit-A1-mini.3mf). It includes the cable exit, board rails, two snaps and lower screw mount. Once it closes freely, print the [118 mm full shell](Chut-v31-XIAO-shell-A1-mini.3mf). Use both v31 halves together. The lower screw has moved 3 mm toward the button, so the old halves won't line up.

Open each file as a **project** in Bambu Studio. Use an A1 mini, 0.4 mm nozzle, textured PEI plate and PLA at 100% scale. Keep the two halves upright, with the supplied 8 mm brims and build-plate tree supports. Each project uses 0.12 mm High Quality and four walls. The halves are separate. Reuse the existing keycap and the cable's own molded strain relief.

Bambu Studio estimates 2 h 42 min and 14.3 g of PLA for the fit test, or 5 h 58 min and 34.2 g for the full shell.

![XIAO and plug test section](../cad/renders/history/v31_xiao-fit.png)

1. Remove all brims and supports, particularly beneath the rails. Disconnect the host end of the cable.
2. Seat the plug fully in the XIAO. Lay the board on the narrow rails with components facing the front. The wide plug body sits inside the case, with the narrow collar passing straight through the 8 mm slot.
3. Keep the solder rows clear of the seam. Route the wires around the post, now 55 mm from the cable end. Close by hand, leaving the screws out. Stop if the board lifts, the seam springs open or the wires pull taut.
4. Check for movement. If the plug can slide enough to loosen the connection, fit a split spacer between the wide shoulder and the end wall before final assembly. Leave a small gap so the spacer doesn't push on the socket.

The case allows 23.55 mm between the modeled socket face and end stop. CAD checks cover a 13.5 × 8 × 23 mm plug body, a 7.2 mm collar and 3.5 mm above the PCB along both pad rows. These are test dimensions. Check the real cable, solder and wires with the short print.

## Earlier prints (v29 and v30)

Every STL here is already in its print orientation and sitting on the bed: import it and slice, no rotating needed. Regenerate the STLs with `python3 cad/export_print.py`. The exporter checks each mesh before replacing the previous file.

Run `python3 cad/check_print.py` to validate the saved STLs and compare the two button-test meshes with the A1 mini project. The check requires at least 3 mm of material over the MX cross and room for both 4 mm brims. If you change the test or key, update the Bambu Studio project separately and run the check again.

## Original A1 mini shell with separate cable boot

Open [Chut-full-no-keycap-A1-mini.3mf](Chut-full-no-keycap-A1-mini.3mf) as a **project** in Bambu Studio. The plate has the two 118 mm upright shell halves and both cable boot halves. The back includes the switch mount. Use your existing v29/v30 keycap.

- Select your PLA spool, confirm the 0.4 mm nozzle and textured PEI plate, and slice at 100% without rearranging. The PLA cable boot is rigid. For a flexible boot, print the boot separately in TPU.
- The project uses 0.12 mm High Quality, four walls, 15% gyroid and reduced acceleration. Each shell half has an 8 mm outer brim. Each boot half has a 3 mm brim.
- These shells print separately with no ties. Keep the build-plate tree supports enabled on the shells for the overhangs. Peel off the brims and remove the trees before fitting the electronics. Check the grille slots and switch ledges for debris.
- Bambu Studio estimates about 6 hours 6 minutes and 35 g of PLA. The individual STL settings below apply to the other layouts.

## Button fit on the A1 mini

Open [Chut-v30-A1-mini.3mf](Chut-v30-A1-mini.3mf) as a project in Bambu Studio. It contains only the 28 mm section and one key. Select your PLA spool, confirm the 0.4 mm nozzle and textured PEI plate, then slice at 100% scale. Both objects use 0.08 mm Extra Fine, four walls and 15% gyroid. Only the key uses tree supports from the build plate. Each shell half has its own 4 mm brim. The key has a 3 mm brim.

![Button test in print orientation](../cad/renders/history/v30_button-fit.png)

1. Peel the brims off the two separate shell halves and the key.
2. Remove the supports from inside the key and check that the cross socket is clear.
3. Click the switch into the back ledges from the open side. Press the key straight onto the stem, then close the front over it.
4. Press at the centre and both ends. Check for full travel and a clean return. If the socket resists, try T2 before forcing the key.

## Full print set

![print set](print_set.png)

## 1. Test pieces first

| File | Check | Report back |
|---|---|---|
| `T1_top_end_test.stl` | Top end only: slits, chamfer, mic pocket | Are the slits clean? Does the mic board drop into the pocket? |
| `T2_stem_socket_test.stl` | Four cross sockets, numbered 1–4. Socket 2 matches the key at 4.15 × 1.35 mm | Which number grips the stem firmly without cracking? |
| `T3_plate_hole_test.stl` | Plate holes: 13.9 / 14.0 / 14.1 / 14.2 mm | Which hole does the switch click into and stay in? |
| `T5_button_fit_check.stl` | A 28 mm slice of both halves around the key, printed upright as separate halves with the switch ledges built into the back half. Use a 4 mm outer brim on each half. | Does the switch click into the back half's ledges and sit still? Does the key move freely through the cutout once the two pieces snap together? |
| `T4_snap_test_front.stl` + `T4_snap_test_back.stl` | A 16 mm slice of both halves around one snap point, printed standing | Do they press together with a click? Too hard, too loose, or does something crack? |

## 2. Full set

### Shell: pick one option

| Option | File(s) | Finish | Reliability |
|---|---|---|---|
| **A, recommended** | `1_halves_upright_paired.stl` | Best: clean rings around the tube, crisp slits and chamfers | Both halves stand facing each other, joined by 8 small ties, so they print like one 24 × 26 mm tube |
| B, fallback | `1b_front_half_flat.stl`, `1b_back_half_flat.stl`, and `1b_tongue_strip_x2.stl` printed twice | Visible steps on the round outside | Rock solid; no supports |

- **Option A:** after printing, snap the 8 ties with flush cutters. They sit on internal parts, so the nubs end up hidden inside.
- **Option B:** a tongue can't print on the bed face, so both halves get grooves. Glue the two strips into the back half's grooves with a drop of CA glue, and they become the tongue.

### Other parts

| File | Qty | Notes |
|---|---|---|
| `3a_switch_plate_14.0_option_B.stl` / `3b_switch_plate_14.1_option_B.stl` | 1, option B only | Option A doesn't need a plate any more (see below). Use whichever hole size won on T3. |
| `4_key.stl` | 1 | Prints **top up**, standing on its skirt rim, so the dished top is the clean last surface. Supports **on**: tree, on build plate only, inside the key only. Use a 3 mm brim and 0.08 mm Extra Fine. It flares to 15.9 mm at the bottom, so it fits from inside the shell (see BUILD.md). |
| `5_cable_boot_TPU-or-PLA.stl` | 1 | Both halves of the split boot, wide ends down. Use TPU for flex or PLA for a fit test. |

### Switch mount (since v26)

![switch in the back half's ledges](T5_button_fit_check.jpg)

- **Option A:** the switch plate is built into the back half. Two 1.5 mm ledges, one on each side where the switch's clips are, with a 14.1 mm gap between them. Small lips at both ends of each ledge form a nook that the switch's top flange drops into, so it can't slide along the tube. Nothing to print separately.
- **v29 key:** The v30 test section uses the same key. The skirt and socket start on the bed together. The key sits 2.5 mm proud with a nominal 0.5 mm opening clearance. A curved pocket behind the pins gives about 1.06 mm minimum clearance to the reference pins before soldering.
- **Option B:** the ledges' lips project past the split face, so a half lying on that face can't have them. Option B keeps the separate square plate.
- **Why 14.1 mm:** both 14.0 and 14.1 clicked in on T3, which was printed flat. Here the ledges print standing, so 14.1 leaves room for a little sag.

### How the halves close

- **Tongue and groove:** a 0.8 mm tongue on the back half runs into a 1.0 mm groove in the front half, along both long edges.
- **Snap:** four 0.3 mm bumps on the tongue click into dimples in the groove.
- **Screws:** the two M2 screws are now optional extra clamping.
- **Opening it:** slide a thin blade into the seam at the bottom end.

## Bambu Studio, A1 mini, PLA

| Setting | Option A (paired, upright) | Option B and small parts |
|---|---|---|
| Process | 0.12 mm Fine | 0.12 mm Fine; 0.08 mm Extra Fine for the key |
| Wall loops | 4 | 4 |
| Sparse infill | 15% gyroid | 15% gyroid |
| Support | **Off** | **Off**, except the key (see above) |
| Brim | **Outer brim only, 8 mm** | None |
| Placement | The pair's 26 mm side running front to back (along Y) | Anywhere |
| Speed | Silent mode (50%) on the printer for this job | Normal |
| Plate | Textured PEI, a thin layer of glue stick under the brim | Textured PEI |

**Supports for option A:** nothing in it needs them.
- **Inside:** only short bridges across the arch top and over the holes.
- **Outside:** the overhangs are 45° chamfers, and the slits are vertical holes.
- **Ties:** they print as 2.3 mm bridges.

**PLA notes:**
- **Heat-set inserts:** press them in at about 180–190 °C, if you use the screws.
- **Heat:** PLA softens around 55 °C.
- **Brittleness:** print T3 and T4 first, since PLA can crack instead of flexing.

## Hardware for the full assembly

| Part | Qty |
|---|---|
| M2 heat-set inserts, about 3.2 mm across × 4 mm long (optional now that the halves snap) | 2 |
| M2 × 14 mm screws (button or pan head, 4 mm head) | 2 |
| 3 mm diffused LED, ideally white or purple, with a resistor (about 220 Ω at 3.3 V) | 1 |
| Thin silicone wire, 28–30 AWG | About 7 short lengths |
| Open-cell foam disc, about 19 mm across × 1.5 mm, cut from the BerryBase windscreen | 1 |

Press the inserts with a soldering iron (180–190 °C for PLA, about 220 °C for PETG) into the two bosses on the front half.

## Known limits of this test version

- **Key fit:** use T2 to check the socket and T5 to check full travel. MX-compatible switches can have different shoulder heights.
- **Plug housing:** the cable stop block assumes a 12 × 6.5 × 18 mm plug housing. Measure your cable's and tell me.
- **Snap force:** the tongue, groove and snap bumps are first guesses. T4 tells us whether to loosen or tighten them.

See `cad/DFM.md` for the full printability review.
