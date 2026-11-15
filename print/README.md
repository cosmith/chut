# Test print: PTT mic stick (v21)

Every STL here is already in its print orientation and sitting on the bed: import it and slice, no rotating needed. Regenerate the files with `python3 cad/export_print.py`.

![print set](print_set.png)

## 1. Test pieces first (about 30 min)

| File | Check | Report back |
|---|---|---|
| `T1_top_end_test.stl` | Top end only: slits, chamfer, mic pocket | Are the slits clean? Does the mic board drop into the pocket? |
| `T2_stem_socket_test.stl` | Four cross sockets for the switch stem, numbered 1–4 (4.05 to 4.35 mm) | Which number grips the stem firmly without cracking? |
| `T3_plate_hole_test.stl` | Plate holes: 13.9 / 14.0 / 14.1 / 14.2 mm | Which hole does the switch click into and stay in? |

## 2. Full set

| File | Qty | Notes |
|---|---|---|
| `1_front_half.stl` | 1 | Lies flat on its split face, outside up. No supports. |
| `2_back_half.stl` | 1 | Same |
| `3a_switch_plate_14.0.stl` | 1 | Use whichever hole size won on T3 |
| `3b_switch_plate_14.1.stl` | 1 | |
| `4a_key_FDM_flat-top.stl` | 1 | Top face on the bed; the flat top replaces the dish for FDM |
| `4b_key_RESIN_dished.stl` | 1 | Only for a resin printer or a printing service |
| `5_cable_boot_TPU-or-PLA.stl` | 1 | TPU ideally; PLA is fine for a test fit |

**Why the halves now lie flat:** v20 printed them standing up, and on the A1 mini (a bed-slinger) the tall, narrow halves broke loose. v21 lays them flat on their split face. The inside ceiling of each half is now a pointed arch: 45° sides and a 10 mm flat top that bridges cleanly. So nothing needs support, and each half sits on about 700 mm² of bed instead of 160.

## Bambu Studio, A1 mini, PLA

| Setting | Value |
|---|---|
| Filament | Bambu PLA Basic (or your PLA), default temperatures |
| Process | 0.12 mm Fine for the halves and the key; 0.20 mm Standard is fine for the test pieces and the plate |
| Wall loops | 4 |
| Top and bottom shell layers | 5 |
| Sparse infill | 15% gyroid |
| Support | **Off** for everything |
| Brim | None needed; auto is fine |
| Seam | Aligned or back; it lands on the split face or the ends |
| Plate | Textured PEI |
| Placement | Halves anywhere, lengthwise along X or Y. Each is only 12 mm tall. |

**Key:** 0.08 mm Extra Fine gives a better fit for the cross socket.

**PLA notes:**
- **Heat-set inserts:** press them in at about 180–190 °C.
- **Heat:** PLA softens around 55 °C, so don't leave the stick in a hot car.
- **Brittleness:** a tight switch hole may crack instead of flexing, so print T3 first.

## Hardware for the full assembly

| Part | Qty |
|---|---|
| M2 heat-set inserts, about 3.2 mm across × 4 mm long | 2 |
| M2 × 16 mm screws (button or pan head, 4 mm head) | 2 |
| 3 mm diffused LED, ideally white or purple, with a resistor (about 220 Ω at 3.3 V) | 1 |
| Thin silicone wire, 28–30 AWG | About 7 short lengths |
| Open-cell foam disc, about 19 mm across × 1.5 mm, cut from the BerryBase windscreen | 1 |

Press the inserts with a soldering iron (180–190 °C for PLA, about 220 °C for PETG) into the two bosses on the front half.

## Known limits of this test version

- **Key underside:** the stem socket and the clearance over the switch housing are first guesses. T2 tells us the socket size. Measuring a real switch (stem height above the housing, housing top size, housing height above the plate) lets me fix the rest.
- **Plug housing:** the cable stop block assumes a 12 × 6.5 × 18 mm plug housing. Measure your cable's and tell me.
- **Seam:** the halves have no locating pins yet. Hold them aligned when you screw them together.
- **Firmware:** the LED behind the window needs its own pin in the firmware, a small change once you've wired it.

See `cad/DFM.md` for the full printability review.
