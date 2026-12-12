"""Export print-ready STLs for a test run: every part in its print orientation,
sitting on the bed (z = 0), plus small test pieces to check fits first.

Run:  python3 cad/export_print.py      (writes print/*.stl)
"""
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory

from check_print import check_mesh

from build123d import (Align, Box, Locations, Pos, Rot, Text, extrude, export_stl, BuildSketch,
                       Plane, Location)

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "print"
OUT.mkdir(exist_ok=True)

M = runpy.run_path(str(HERE / "build_models.py"), run_name="cad_lib")
STICK_L = M["STICK_L"]


def on_bed(part):
    """Centre on X/Y and drop onto z = 0."""
    bb = part.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * part


def save(name, part):
    import trimesh
    part = on_bed(part)
    # Keep the last good STL if tessellation, repair or validation fails.
    with TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp) / f"{name}.stl"
        export_stl(part, str(path), tolerance=0.01, angular_tolerance=0.1)
        m = trimesh.load(path)
        if not m.is_watertight:
            m.merge_vertices(digits_vertex=4)
            trimesh.repair.fill_holes(m)
            trimesh.repair.fix_normals(m)
            m.export(path)
            m = trimesh.load(path)
        check_mesh(name, m)
        path.replace(OUT / path.name)
    bb = part.bounding_box()
    print(f"{name:28s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm  watertight={m.is_watertight}")


# MX stem cross: 4.0 mm arms, 1.3 mm thick (nominal); socket printed slightly bigger.
def cross_hole(w, t, depth):
    return Box(w, t, depth) + Box(t, w, depth)


parts = M["build_stick"]()
btn_z = STICK_L - 42.0

# Shell halves, option A (best finish): both halves standing together, facing
# each other 2.3 mm apart, joined by small break-off ties on internal
# features, so the pair stands like a full tube (24 x 26 mm footprint).
GAP = 2.0
back_moved = Pos(0, GAP, 0) * parts["back"]
ties = None
for (tx, tz) in ((2.3, 52.0), (2.3, 104.0), (-5.0, 5.0), (5.0, 5.0),
                 (-9.55, 25.0), (9.55, 25.0), (-9.55, 80.0), (9.55, 80.0)):
    t = Pos(tx, GAP / 2, tz) * Box(0.8, GAP + 0.6, 1.0)
    ties = t if ties is None else ties + t
save("1_halves_upright_paired", parts["front"] + back_moved + ties)

# Option B (most reliable on any printer): halves lying flat on the split face,
# grooves in both, plus two loose tongue strips glued into one half.
flat = M["build_stick"](joint="spline", plate="loose")   # the fused ledges reach past the split face, so B keeps the loose plate
save("1b_front_half_flat", Rot(-90, 0, 0) * flat["front"])   # split face (+Y) onto the bed
save("1b_back_half_flat", Rot(90, 0, 0) * flat["back"])      # split face (-Y) onto the bed
save("1b_tongue_strip_x2", Rot(0, 90, 0) * flat["spline0"])   # lying on its side, 0.8 mm tall

# Switch plate for option B only (option A has it built into the back half):
# flat, two hole sizes to find the one the switch clips into snugly.
plate = flat["plate"]
plate_flat = Rot(90, 0, 0) * plate                     # its normal (Y) becomes Z
save("3a_switch_plate_14.0_option_B", plate_flat)
_c = plate_flat.bounding_box().center()
plate_141 = plate_flat - (Pos(_c.X, _c.Y, _c.Z) * Box(14.1, 14.1, 10))
save("3b_switch_plate_14.1_option_B", plate_141)

# The assembly key already contains the full skirt cavity and MX socket.
save("4_key", Rot(-90, 0, 0) * parts["button"])

# Spread the two boot halves apart on the bed, wide ends down.
boot_halves = sorted(parts["boot"].solids(), key=lambda half: half.center().Y)
boot_pair = (Pos(0, -1, 0) * boot_halves[0]) + (Pos(0, 1, 0) * boot_halves[1])
save("5_cable_boot_TPU-or-PLA", Rot(180, 0, 0) * boot_pair)

# --- Test pieces -------------------------------------------------------------

# Top end only: checks the slits, chamfer and the mic pocket fit (last 16 mm)
cut = Pos(0, 0, STICK_L - 16) * Box(100, 100, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
save("T1_top_end_test", (parts["front"] & cut) + (parts["back"] & cut))

# Stem socket strip: four sockets 4.05 / 4.15 / 4.25 / 4.35 mm (arms 1.25..1.40 mm),
# socket 2 matches the production key.
strip = Box(36, 9, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
for i, (w, t) in enumerate(((4.05, 1.25), M["MX_SOCKET"], (4.25, 1.35), (4.35, 1.40))):
    x = -13.5 + i * 9
    strip = strip - (Pos(x, 0, 1.2) * cross_hole(w, t, 6).moved(Location((0, 0, 3))))
    with BuildSketch(Plane.XY.offset(5)) as sk:
        with Locations((x, -3.4)):
            Text(str(i + 1), font_size=2.6)
    strip = strip - (Pos(0, 0, -0.4) * extrude(sk.sketch, amount=0.4))
save("T2_stem_socket_test", strip)

# Plate hole test: 13.9 / 14.0 / 14.1 / 14.2 mm holes in 1.5 mm plate
ptest = Box(4 * 19 + 2, 20, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
for i, h in enumerate((13.9, 14.0, 14.1, 14.2)):
    x = -28.5 + i * 19
    ptest = ptest - (Pos(x, 0, 0) * Box(h, h, 5))
save("T3_plate_hole_test", ptest)

# Snap test: a 16 mm slice of both halves around one detent (z = 40).
# Press them together: it should click and hold.
sl = Pos(0, 0, 32) * Box(100, 100, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
save("T4_snap_test_front", parts["front"] & sl)
save("T4_snap_test_back", Pos(0, 0, 0) * (parts["back"] & sl))

# The 28 mm button test stands on two separate 4 mm brims. Leave room
# between them for both brims and the projecting tongue, without ties.
fc = Pos(0, 0, btn_z - 14) * Box(100, 100, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))
test_gap = 12.0
test_front = parts["front"] & fc
test_back = Pos(0, test_gap, 0) * (parts["back"] & fc)
save("T5_button_fit_check", test_front + test_back)

print("done ->", OUT)
