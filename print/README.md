# Test print: PTT mic stick (v20)

Every STL here is already in its print orientation and sitting on the bed: import it and slice, no rotating needed. Regenerate the files with `python3 cad/export_print.py`.

![print set](print_set.png)

## 1. Test pieces first (about 30 min)

| File | Check | Report back |
|---|---|---|
| `T1_top_end_test_PETG.stl` | Top end only: slits, chamfer, mic pocket | Are the slits clean? Does the mic board drop into the pocket? |
| `T2_stem_socket_test_PETG.stl` | Four cross sockets for the switch stem, numbered 1–4 (4.05 to 4.35 mm) | Which number grips the stem firmly without cracking? |
| `T3_plate_hole_test_PETG.stl` | Plate holes: 13.9 / 14.0 / 14.1 / 14.2 mm | Which hole does the switch click into and stay in? |

## 2. Full set

| File | Qty | Material | Notes |
|---|---|---|---|
| `1_front_half_PETG.stl` | 1 | PETG (or PLA) | Stands 118 mm tall; use a brim |
| `2_back_half_PETG.stl` | 1 | PETG (or PLA) | Same as the front half; print both together |
| `3a_switch_plate_14.0_PETG.stl` | 1 | PETG | Use whichever hole size won on T3 |
| `3b_switch_plate_14.1_PETG.stl` | 1 | PETG | |
| `4a_key_FDM_flat-top_PETG.stl` | 1 | PETG, any colour, purple ideally | Top face on the bed, flat top (dish removed for FDM) |
| `4b_key_RESIN_dished.stl` | 1 | Resin | Better stem fit and the dished top; for a resin printer or a service such as JLC3DP |
| `5_cable_boot_TPU.stl` | 1 | TPU 95A | If you have no TPU, PETG works for a test |

## Slicer settings (PETG, 0.4 mm nozzle)

| Setting | Value |
|---|---|
| Layer height | 0.12–0.16 mm (0.12 for the shell and the key) |
| Walls | 4 |
| Top and bottom layers | 5 |
| Infill | 15% gyroid |
| Supports | **Off** for every part; nothing needs them in these orientations |
| Brim | 6–8 mm on the two halves. They are tall and narrow, so stop if they wobble. |
| Speed | Outer walls 40 mm/s or slower; tall thin parts like it slow |
| Seam | Put it on the flat split face, so it ends up inside the stick |
| Elephant foot compensation | 0.15 mm |

The halves are 118 mm tall with a small footprint. If they wobble, print them with a 0.4 mm gap between their flat split faces and a shared brim.

## Hardware for the full assembly

| Part | Qty |
|---|---|
| M2 heat-set inserts, about 3.2 mm across × 4 mm long | 2 |
| M2 × 16 mm screws (button or pan head, 4 mm head) | 2 |
| 3 mm diffused LED, ideally white or purple, with a resistor (about 220 Ω at 3.3 V) | 1 |
| Thin silicone wire, 28–30 AWG | About 7 short lengths |
| Open-cell foam disc, about 19 mm across × 1.5 mm, cut from the BerryBase windscreen | 1 |

Press the inserts in with a soldering iron at about 220 °C for PETG, into the two bosses on the front half.

## Known limits of this test version

- **Key underside:** the stem socket and the clearance over the switch housing are first guesses. T2 tells us the socket size. Measuring a real switch (stem height above the housing, housing top size, housing height above the plate) lets me fix the rest.
- **Plug housing:** the cable stop block assumes a 12 × 6.5 × 18 mm plug housing. Measure your cable's and tell me.
- **Seam:** the halves have no locating pins yet. Hold them aligned when you screw them together.
- **Firmware:** the LED behind the window needs its own pin in the firmware, a small change once you've wired it.

See `cad/DFM.md` for the full printability review.
