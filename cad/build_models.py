"""Concept CAD for the two shortlisted PTT mic shapes: the stick and the walkie-talkie.

Exterior shells only: hollow two-part housings with the grille, button cap,
cable exit with a strain-relief boot, LED window and screw holes. The USB-C
cable is captive: its plug sits inside the housing in the board's socket, and
only the cable leaves through the boot. Internal mounts (switch plate,
board pocket, mic gasket) come once the real parts are measured.

Coordinates: X = width, Y = depth (front face toward -Y, facing the user),
Z = up (top end, where the grille is, toward +Z). Units: mm.

Run:  python3 cad/build_models.py      (writes cad/out/*.step and *.stl)
"""
import math
from pathlib import Path
from build123d import (
    Align, Axis, Box, BuildPart, BuildSketch, Circle, Cone, Cylinder, Sphere, loft, Location, Mode, Plane,
    Pos, Rectangle, RectangleRounded, Rot, SlotOverall, Vector, export_step,
    export_stl, extrude, fillet, Compound, Part,
)

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

WALL = 2.0
SEAM_GAP = 0.3          # visible split line between front and back halves


def rounded_section(width, depth, r_front, r_back):
    """Rounded-rectangle cross-section in XY, front edge at -Y."""
    with BuildSketch() as sk:
        Rectangle(width, depth)
        verts_front = sk.vertices().filter_by(lambda v: v.Y < 0)
        verts_back = sk.vertices().filter_by(lambda v: v.Y > 0)
        fillet(verts_front, radius=r_front)
        fillet(verts_back, radius=r_back)
    return sk.sketch


def screw_head(d=4.2, h=1.0):
    """Low-profile M2 button-head screw with a hex socket."""
    head = Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    socket = Cylinder(0.75, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    socket = Pos(0, 0, h * 0.4) * socket
    return head - socket


KEYCAP_H = 5.0          # low-profile keycap height
CAP_ABOVE_PLATE = 5.0   # an MX stem holds the cap's base about this far above the plate


def round_keycap(plane, diameter=18.0, height=KEYCAP_H):
    """Low-profile round keycap with a shallow spherical dish."""
    with BuildPart() as kp:
        with BuildSketch(plane):
            Circle(diameter / 2)
        with BuildSketch(plane.offset(height)):
            Circle(diameter / 2 - 1.0)
        loft()
    cap = kp.part
    dish_r = 40.0
    cap = cap - (plane.location * Pos(0, 0, height + dish_r - 0.6) * Sphere(dish_r))
    try:
        cap = fillet(cap.edges().filter_by(lambda e: (e.center() - plane.origin).dot(plane.z_dir) > height - 1.0), radius=0.5)
    except Exception:
        pass
    return cap


def keycap(plane, units=1.5, height=KEYCAP_H):
    """Low-profile MX keycap (placeholder for a real one): base on `plane`,
    long axis along plane X, rising along plane Z, cylindrical dish on top."""
    bw, bd = 19.05 * units - 0.95, 18.1
    tw, td = bw - 2.6, 16.0
    with BuildPart() as kp:
        with BuildSketch(plane):
            RectangleRounded(bw, bd, 1.2)
        with BuildSketch(plane.offset(height)):
            RectangleRounded(tw, td, 2.2)
        loft()
    cap = kp.part
    dish_r = 34.0
    dish = plane.location * Pos(0, 0, height + dish_r - 0.6) * Rot(0, 90, 0) * Cylinder(dish_r, bw + 10)
    cap = cap - dish
    try:
        cap = fillet(cap.edges().filter_by(lambda e: (e.center() - plane.origin).dot(plane.z_dir) > height - 1.5), radius=0.5)
    except Exception:
        pass
    return cap


def key_well(shell, plane, well_w, well_l, depth_out, plate_t=1.5, round_well=False):
    """Cut a flat-floored well for the keycap and add a 1.5 mm switch plate
    with the standard 14 x 14 mm MX cutout. `plane`: origin on the well floor,
    z_dir pointing out of the device, x_dir along the key's long axis."""
    if round_well:
        well = plane.location * Pos(0, 0, depth_out / 2) * Cylinder(well_w / 2, depth_out)
        plate = plane.location * Pos(0, 0, -plate_t / 2) * Cylinder(well_w / 2 + 1.0, plate_t)
    else:
        well = plane.location * Pos(0, 0, depth_out / 2) * Box(well_l, well_w, depth_out)
        plate = plane.location * Pos(0, 0, -plate_t / 2) * Box(well_l, well_w, plate_t)
    hole = plane.location * Box(14.0, 14.0, 10)
    return (shell - well) + (plate - hole)


def cable_exit(shell):
    """Round hole in the bottom end plus a tapered strain-relief boot."""
    shell = shell - (Pos(0, 0, -1) * Cylinder(2.3, WALL + 2,
                                             align=(Align.CENTER, Align.CENTER, Align.MIN)))
    boot = Cone(3.6, 2.1, 9.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    boot = Pos(0, 0, 0) * Rot(180, 0, 0) * boot          # points down, out of the bottom end
    boot = boot - (Rot(180, 0, 0) * Cylinder(1.65, 12, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return shell, boot


def split_front_back(solid, y_split):
    """Split a solid at Y = y_split, leaving a small seam gap."""
    big = 400
    back_cut = Pos(0, y_split - big / 2 + SEAM_GAP / 2, 0) * Box(big, big, big)
    front_cut = Pos(0, y_split + big / 2 - SEAM_GAP / 2, 0) * Box(big, big, big)
    front = solid - front_cut
    back = solid - back_cut
    return front, back


def save(name, parts):
    for pname, p in parts.items():
        export_stl(p, str(OUT / f"{name}_{pname}.stl"), tolerance=0.01, angular_tolerance=0.08)
    export_step(Compound(children=list(parts.values())), str(OUT / f"{name}.step"))


# ---------------------------------------------------------------------------
# Stick: round tube, 24 mm across, 118 mm long, one low-profile keycap on the
# front. The grille is in the centre of the flat top end, so the mic works
# whichever way the stick is held: thumb on the key, or flipped round for the
# index finger. A slight flat on the back stops it rolling on the desk.
# 24 mm is the narrowest round tube that fits a full-size MX switch.
# ---------------------------------------------------------------------------
STICK_D = 24.0
STICK_L = 118.0
STICK_FLAT = 1.4


def build_stick():
    L, D = STICK_L, STICK_D
    R = D / 2

    def tube(radius, length, z0=0.0):
        return Pos(0, 0, z0) * Cylinder(radius, length, align=(Align.CENTER, Align.CENTER, Align.MIN))

    flat_cut = Box(200, 200, 400, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((0, R - STICK_FLAT, 0)))

    body = tube(R, L) - flat_cut
    for grp in (-1, 0):
        try:
            body = fillet(body.edges().group_by(Axis.Z)[grp], radius=2.0)
        except Exception:
            pass
    inner = tube(R - WALL, L - 2 * WALL, WALL) - flat_cut.moved(Location((0, -WALL, 0)))
    shell = body - inner

    # Grille: centre hole plus two rings on the flat top end
    holes = [(0.0, 0.0)]
    for ring_r, n in ((3.3, 6), (6.6, 12)):
        for k in range(n):
            a = 2 * math.pi * k / n + (math.pi / n if n == 12 else 0.0)
            holes.append((ring_r * math.cos(a), ring_r * math.sin(a)))
    for x, y in holes:
        shell = shell - (Pos(x, y, L) * Cylinder(0.7, 8))

    # One keycap on the front (-Y). The plate sits 7 mm in from the axis, so the
    # low-profile cap rests flush with the tube and stands 5 mm proud.
    btn_z, btn_h = L - 40.0, 28.0
    floor = 7.0
    kplane = Plane(origin=(0, -floor, btn_z), x_dir=(0, 0, 1), z_dir=(0, -1, 0))
    shell = key_well(shell, kplane, well_w=19.4, well_l=29.6, depth_out=12)
    cap = keycap(Plane(origin=(0, -(floor + CAP_ABOVE_PLATE), btn_z), x_dir=(0, 0, 1), z_dir=(0, -1, 0)))

    # LED window below the button
    led_z = btn_z - btn_h / 2 - 8.0
    shell = shell - (Pos(0, -R, led_z) * Rot(90, 0, 0) * Cylinder(1.3, 6))
    led_pipe = Pos(0, -R + 1.5, led_z) * Rot(90, 0, 0) * Cylinder(1.25, 3.1)

    # Captive cable: round exit and strain-relief boot in the bottom end
    shell, boot = cable_exit(shell)

    # Screws on the back flat
    screws = []
    yb = R - STICK_FLAT
    for z in (14.0, L - 30.0):
        shell = shell - (Pos(0, yb, z) * Rot(90, 0, 0) * Cylinder(2.3, 1.2))
        screws.append(Pos(0, yb - 1.0, z) * Rot(-90, 0, 0) * screw_head(d=4.0))

    front, back = split_front_back(shell, y_split=0.0)
    parts = {"front": front, "back": back, "button": cap, "led": led_pipe, "boot": boot}
    for k, sc in enumerate(screws):
        parts[f"screw{k}"] = sc
    return parts


# ---------------------------------------------------------------------------
# Walkie-talkie: 104 x 60 x 22 mm slab, grille on the top edge, one round
# keycap on the left edge near the top.
# ---------------------------------------------------------------------------
def build_walkie():
    H, W, T = 104.0, 60.0, 22.0

    with BuildPart() as bp:
        with BuildSketch(Plane.XZ):
            RectangleRounded(W, H, 9.0)
        extrude(amount=T / 2, both=True)
        fillet(bp.edges().filter_by(Axis.Y, reverse=True), radius=3.0)
    body = Pos(0, 0, H / 2) * bp.part

    with BuildPart() as ip:
        with BuildSketch(Plane.XZ):
            RectangleRounded(W - 2 * WALL, H - 2 * WALL, 7.0)
        extrude(amount=T / 2 - WALL, both=True)
    shell = body - (Pos(0, 0, H / 2) * ip.part)

    # Grille on the top edge: 9 x 3 holes
    for i in range(9):
        for j in range(3):
            x = (i - 4) * 3.4
            y = (j - 1) * 3.4
            shell = shell - (Pos(x, y, H) * Cylinder(0.75, 8))

    # One round keycap on the left edge (-X), near the top. The plate sits
    # 5 mm in from the edge, so the cap rests flush and stands 5 mm proud.
    # Flip the device over to press it with the index finger instead of the thumb.
    btn_z = H - 34.0
    floor_x = -(W / 2 - CAP_ABOVE_PLATE)
    kplane = Plane(origin=(floor_x, 0, btn_z), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))
    shell = key_well(shell, kplane, well_w=19.4, well_l=19.4, depth_out=10, round_well=True)
    cap = round_keycap(Plane(origin=(floor_x - CAP_ABOVE_PLATE, 0, btn_z), x_dir=(0, 0, 1), z_dir=(-1, 0, 0)))

    # LED window on the front face, top right
    led_pos = (W / 2 - 10.0, -T / 2, H - 12.0)
    shell = shell - (Pos(*led_pos) * Rot(90, 0, 0) * Cylinder(1.4, 6))
    led_pipe = Pos(led_pos[0], led_pos[1] + 1.5, led_pos[2]) * Rot(90, 0, 0) * Cylinder(1.35, 3.2)

    # Captive cable: round exit and strain-relief boot in the bottom edge
    shell, boot = cable_exit(shell)

    # Four screws on the back
    screws = []
    for x in (-W / 2 + 8.0, W / 2 - 8.0):
        for z in (8.0, H - 8.0):
            shell = shell - (Pos(x, T / 2, z) * Rot(90, 0, 0) * Cylinder(2.3, 1.2))
            screws.append(Pos(x, T / 2 - 1.0, z) * Rot(-90, 0, 0) * screw_head())

    front, back = split_front_back(shell, y_split=1.0)
    parts = {"front": front, "back": back, "button": cap, "led": led_pipe, "boot": boot}
    for k, s in enumerate(screws):
        parts[f"screw{k}"] = s
    return parts


if __name__ == "__main__":
    for name, fn in (("stick", build_stick), ("walkie", build_walkie)):
        parts = fn()
        save(name, parts)
        bb = Compound(children=list(parts.values())).bounding_box()
        print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
              f"parts: {', '.join(parts)}")
