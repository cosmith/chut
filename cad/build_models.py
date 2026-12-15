"""Parametric model of the Chut stick, its mounts and reference hardware.

Coordinates: X = width, Y = depth (front face toward -Y, facing the user),
Z = up (top end, where the grille is, toward +Z). Units: mm.

Run:  python3 cad/build_models.py      (writes cad/out/*.step and *.stl)
"""
import math
from pathlib import Path
from build123d import (
    Align, Axis, Box, BuildPart, BuildSketch, Circle, Cone, Cylinder, Sphere, loft,
    chamfer as chamfer_fn, Location, Mode, Plane,
    Locations, BuildLine, Polyline, make_face, Pos, Rectangle, RectangleRounded, Rot, SlotOverall, Vector, export_step,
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
CAP_ABOVE_PLATE = 3.0   # cap top stands this far proud of the body
CAP_TOP_OVER_PLATE = 11.5  # MX: housing 6.6 + stem 3.6 above the plate, plus the cap's top wall
SKIRT_ABOVE_PLATE = 1.5 # skirt reaches down to here so the cap reads as seated; the plate
                        # is narrowed to a frame under the skirt so the key keeps full travel
CAP_TOTAL_H = CAP_TOP_OVER_PLATE - SKIRT_ABOVE_PLATE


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
    tw = bw - 3.0
    td = tw if units == 1.0 else 15.6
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


def key_well(shell, plane, well_w, well_l, depth_out, plate_t=1.5, round_well=False, corner_r=0.0,
             plate_min=18.0, with_plate=True):
    """Cut a flat-floored well for the keycap and add a 1.5 mm switch plate
    with the standard 14 x 14 mm MX cutout. `plane`: origin on the well floor,
    z_dir pointing out of the device, x_dir along the key's long axis."""
    if round_well:
        well = plane.location * Pos(0, 0, depth_out / 2) * Cylinder(well_w / 2, depth_out)
        plate = plane.location * Pos(0, 0, -plate_t / 2) * Cylinder(well_w / 2 + 1.0, plate_t)
    else:
        well_box = Box(well_l, well_w, depth_out)
        if corner_r > 0:
            well_box = fillet(well_box.edges().filter_by(Axis.Z), radius=corner_r)
        well = plane.location * Pos(0, 0, depth_out / 2) * well_box
        plate = plane.location * Pos(0, 0, -plate_t / 2) * Box(max(well_l, plate_min), max(well_w, plate_min), plate_t)
    hole = plane.location * Box(14.0, 14.0, 10)
    if not with_plate:
        return shell - well
    return (shell - well) + (plate - hole)


# Cherry MX geometry, measured from the reference model in cad/vendor/ (heights above the plate top)
MX_STEP = Path(__file__).parent / "vendor" / "SW_Cherry_MX_Plate.step"
MX_STEP_PLATE_Z = 5.0          # plate top in the STEP's own coordinates
MX_HOUSING_TOP = 6.25          # top of the housing
MX_SHOULDER_TOP = 6.75         # stem shoulder (6.7 x 5.1) under the cross
MX_STEM_TOP = 10.44            # tip of the 4 mm cross
MX_TRAVEL = 4.0
MX_FLANGE = 15.6               # housing's top flange, sits on the plate
MX_SOCKET = (4.15, 1.35)  # cross span and arm thickness, also used by T2
PLATE_HOLE = 14.1              # switch hole; 14.0 and 14.1 both clicked in flat (T3), 14.1 for the upright print
_mx_cache = {}


def mx_switch(plane, parts="all"):
    """Cherry MX switch from the reference STEP, placed with its plate top on
    `plane` (z_dir out of the device, x_dir along the key's long axis; the
    housing's narrower Y taper ends up across the key's width).
    parts: "all", "housing" (fixed parts) or "stem" (moving stem)."""
    if "solids" not in _mx_cache:
        from build123d import import_step
        _mx_cache["solids"] = import_step(str(MX_STEP)).solids()
    so = _mx_cache["solids"]
    pick = {"all": so, "housing": [so[0], so[1]], "stem": [so[2]]}[parts]
    comp = Compound(children=[x.moved(Location((0, 0, -MX_STEP_PLATE_Z))) for x in pick])
    return plane.location * comp


def _profile_loft(plane, sections):
    """Ruled loft through rounded rectangles: sections = [(h, length, width, corner), ...]."""
    solid = None
    for (h0, l0, w0, c0), (h1, l1, w1, c1) in zip(sections, sections[1:]):
        with BuildPart() as bp:
            with BuildSketch(plane.offset(h0)):
                RectangleRounded(l0, w0, c0)
            with BuildSketch(plane.offset(h1)):
                RectangleRounded(l1, w1, c1)
            loft()
        solid = bp.part if solid is None else solid + bp.part
    return solid


def flared_key(plane, length, width, top_h, flare_h, skirt_h, flare=0.45, corner=2.6, wall=1.2,
               top_gap=0.25, socket=MX_SOCKET, shrink=2.4, dish=0.45):
    """Key whose side walls flare outward below the tube surface, parallel-ish to
    the switch housing's taper, so the skirt can reach deep into the tube wall
    (hiding the underside) and still clear the housing over the full 4 mm.
    Heights are above the plate top: top_h (key top), flare_h (where the sides
    start to flare, at the tube surface), skirt_h (bottom of the skirt)."""
    wide = width + 2 * flare * (flare_h - skirt_h)
    # Leave two 0.4 mm nozzle lines along the lower sides. The MX housing
    # reaches the flare at full travel. Keep the roof and end walls thicker.
    side_wall = 0.9
    wn = side_wall * math.sqrt(1 + flare * flare)
    # Visible part: one gentle keycap taper from the tube surface to the top
    # (as in v16-v19); below the surface, the hidden flare.
    outer = _profile_loft(plane, [
        (skirt_h, length, wide, corner),
        (flare_h, length, width, corner),
        (top_h, length - shrink, width - shrink, corner - 0.6)])
    ceiling = top_h - wall
    k = (ceiling - flare_h) / (top_h - flare_h)
    inner = _profile_loft(plane, [
        (skirt_h - 0.5, length - 2 * wall, wide - 2 * wn + 2 * flare * 0.5, corner - 1.2),
        (flare_h, length - 2 * wall, width - 2 * side_wall, corner - 1.2),
        (ceiling, length - 2 * wall - shrink * k, width - 2 * wall - shrink * k, max(corner - 1.6, 0.6))])
    key = outer - inner
    dish_r = 30.0
    key = key - (plane.location * Pos(0, 0, top_h + dish_r - dish) * Rot(0, 90, 0) * Cylinder(dish_r, length + 10))
    try:   # soften the top edge (a chamfer; a fillet here tessellates badly)
        n = plane.z_dir
        key = chamfer_fn(key.edges().filter_by(lambda e: (e.center() - plane.origin).dot(n) > top_h - dish - 0.6), length=0.5)
    except Exception:
        pass
    post_h = ceiling - skirt_h
    with BuildPart() as po:
        with BuildSketch(plane.offset(skirt_h)):
            RectangleRounded(6.6, 5.0, 1.2)
        extrude(amount=post_h + 0.01)
    sock_h = MX_STEM_TOP + top_gap - skirt_h
    socket_w, socket_t = socket
    cross = plane.location * Pos(0, 0, skirt_h + sock_h / 2 - 0.01) * (Box(socket_w, socket_t, sock_h) + Box(socket_t, socket_w, sock_h))
    return key + po.part - cross, wide


def flared_opening(plane, length, width, wide, flare_h, skirt_h, travel=MX_TRAVEL, clear=0.5, corner=2.6, out_h=20.0):
    """Cut-out for the flared key: follows the key's outside with clearance, and
    keeps the skirt's full width below it for the whole travel."""
    c = 2 * clear
    return _profile_loft(plane, [
        (skirt_h - travel - 0.5, length + c, wide + c, corner + clear),
        (skirt_h, length + c, wide + c, corner + clear),
        (flare_h, length + c, width + c, corner + clear),
        (out_h, length + c, width + c, corner + clear)])


def stem_key(plane, length, width, corner=2.6, skirt=8.6, wall=1.2, top_gap=0.25,
             socket_w=4.15, socket_t=1.35, taper_h=2.0, shrink=2.4, dish=0.45, top_over_plate=None):
    """Key that sits on an MX stem and clears the housing over the full 4 mm of
    travel. `plane`: plate top, z out of the device, x along the key's length.
    The skirt ends `skirt` mm above the plate: low enough to look seated, high
    enough that at full travel it is still above the part of the housing that is
    wider than the key's hollow. A post with a cross socket hangs from the top
    and follows the stem down into the housing."""
    top = top_over_plate if top_over_plate else MX_STEM_TOP + top_gap + wall
    ceiling = top - wall
    t0 = top - taper_h
    pl = lambda h: plane.offset(h)
    with BuildPart() as ob:
        with BuildSketch(pl(skirt)):
            RectangleRounded(length, width, corner)
        with BuildSketch(pl(t0)):
            RectangleRounded(length, width, corner)
        loft()
    with BuildPart() as ot:
        with BuildSketch(pl(t0)):
            RectangleRounded(length, width, corner)
        with BuildSketch(pl(top)):
            RectangleRounded(length - shrink, width - shrink, corner - 0.6)
        loft()
    key = ob.part + ot.part
    # hollow, following the taper near the top
    in_l, in_w = length - 2 * wall, width - 2 * wall
    k = (ceiling - t0) / taper_h
    with BuildPart() as c1:
        with BuildSketch(pl(skirt - 0.5)):
            RectangleRounded(in_l, in_w, corner - 1.2)
        with BuildSketch(pl(t0)):
            RectangleRounded(in_l, in_w, corner - 1.2)
        loft()
    with BuildPart() as c2:
        with BuildSketch(pl(t0)):
            RectangleRounded(in_l, in_w, corner - 1.2)
        with BuildSketch(pl(ceiling)):
            RectangleRounded(in_l - shrink * k, in_w - shrink * k, max(corner - 1.6, 0.6))
        loft()
    key = key - (c1.part + c2.part)
    # dish
    dish_r = 30.0
    key = key - (plane.location * Pos(0, 0, top + dish_r - dish) * Rot(0, 90, 0) * Cylinder(dish_r, length + 10))
    # stem post: fits inside the stem shoulder footprint so it can follow it into the housing
    post_h = ceiling - (MX_SHOULDER_TOP + 0.1)
    with BuildPart() as po:
        with BuildSketch(pl(MX_SHOULDER_TOP + 0.1)):
            RectangleRounded(6.6, 5.0, 1.2)
        extrude(amount=post_h + 0.01)
    sock_h = MX_STEM_TOP + top_gap - (MX_SHOULDER_TOP + 0.1)       # socket only as deep as the cross; solid above
    cross = (Box(socket_w, socket_t, sock_h) + Box(socket_t, socket_w, sock_h))
    cross = plane.location * Pos(0, 0, MX_SHOULDER_TOP + 0.1 + sock_h / 2 - 0.01) * cross
    key = key + po.part - cross
    return key


def cable_exit(shell):
    """Round hole in the bottom end plus a tapered strain-relief boot."""
    shell = shell - (Pos(0, 0, -1) * Cylinder(2.3, WALL + 2,
                                             align=(Align.CENTER, Align.CENTER, Align.MIN)))
    boot = Cone(3.6, 2.6, 9.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    boot = Pos(0, 0, 0) * Rot(180, 0, 0) * boot          # points down, out of the bottom end
    # Two half sleeves can be fitted around a terminated USB cable.
    boot = boot - (Pos(0, 0, -4.5) * Cylinder(CABLE_D / 2 + 0.15, 11))
    boot = boot - (Pos(0, 0, -4.5) * Box(10, SEAM_GAP, 11))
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
# Stick: fully round tube, 24 mm across, 118 mm long, with a flat top end: a
# small bezel around a recessed grille plate with slits. One low-profile keycap on the front. Round all
# the way so it works in any direction: thumb on the key, or turned round for
# the index finger. 24 mm is the narrowest round tube that fits a full-size
# MX switch.
# ---------------------------------------------------------------------------
STICK_D = 24.0
STICK_L = 118.0
KEY_SINK = 1.0       # v27: switch and key sit 1 mm deeper than v26 (T5 fit check). The key part is unchanged.
PLATE_FRONT = 0.8 - KEY_SINK   # switch plate top, mm in front of the axis
KEY_PROUD = 3.5 - KEY_SINK     # key top above the tube
KEY_FLARE = 0.45     # key sides flare 0.45 mm outward per mm downward below the tube surface (housing tapers at ~0.57)


def section(profile, a):
    """Stick cross-section in XY: a circle, or a squircle (superellipse, n=4)
    with half-width a."""
    if profile == "round":
        with BuildSketch() as sk:
            Circle(a)
        return sk.sketch
    pts = []
    for k in range(160):
        t = 2 * math.pi * k / 160
        c, s_ = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** 0.5, c), a * math.copysign(abs(s_) ** 0.5, s_)))
    with BuildSketch() as sk:
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    return sk.sketch


def half_width(profile, a, y):
    """Half-width of the section at height y."""
    if abs(y) >= a:
        return 0.0
    if profile == "round":
        return math.sqrt(a * a - y * y)
    return a * (1 - (abs(y) / a) ** 4) ** 0.25


def custom_cap(R, plate_y, z, size=17.0, proud=2.0, skirt=SKIRT_ABOVE_PLATE):
    """Custom low-profile key for the stick: a square tile with rounded corners
    and straight sides whose top follows the tube (radius R + proud). It is
    hollow underneath in reality (stem socket); modelled solid here."""
    tile = Pos(0, -(R + 5), z) * Box(size, 2 * (R + 5), size)
    tile = fillet(tile.edges().filter_by(Axis.Y), radius=2.5)
    crown = Pos(0, 0, z - 20) * Cylinder(R + proud, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cap = tile & crown
    cap = cap - Box(200, 200, 200, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((0, plate_y - skirt, 0)))
    try:
        cap = fillet(cap.edges().filter_by(lambda e: e.center().Y < -(R + proud) + 1.2), radius=0.8)
    except Exception:
        pass
    return cap


def low_keycap(R, plate_y, z, proud, size=17.4, top=14.4, corner=2.6, skirt=SKIRT_ABOVE_PLATE,
               length=None, width=None):
    """Keycap-style key, lower than a bought one: straight skirt hidden in the
    well, then a short tapered top with a shallow cylindrical dish, standing
    `proud` mm above the tube. Built along -Y (the front)."""
    length = length or size
    width = width or size
    shrink = size - top
    taper_from = math.sqrt(R * R - (width / 2) ** 2) - 0.3   # where the tube surface meets the cap's edges
    top_y = R + proud
    pl = Plane(origin=(0, -(plate_y + skirt), z), x_dir=(0, 0, 1), z_dir=(0, -1, 0))
    skirt_h = taper_from - (plate_y + skirt)
    lower = Box(length, width, skirt_h)
    lower = fillet(lower.edges().filter_by(Axis.Z), radius=corner)
    lower = pl.location * Pos(0, 0, skirt_h / 2) * lower
    tp = pl.offset(skirt_h)
    with BuildPart() as kp:
        with BuildSketch(tp):
            RectangleRounded(length, width, corner)
        with BuildSketch(tp.offset(top_y - taper_from)):
            RectangleRounded(length - shrink, width - shrink, corner - 0.6)
        loft()
    cap = lower + kp.part
    dish_r = 30.0
    cap = cap - (Pos(0, -(top_y + dish_r - 0.45), z) * Rot(0, 90, 0) * Cylinder(dish_r, 40))
    try:
        # 0.4 mm chamfer on the top edge (a fillet here tessellated into an open mesh)
        cap = chamfer_fn(cap.edges().filter_by(lambda e: e.center().Y < -(top_y - 1.0)), length=0.4)
    except Exception:
        pass
    return cap


# ---------------------------------------------------------------------------
# Electronics (dimensions from manufacturer data where available, see cad/DFM.md)
# ---------------------------------------------------------------------------
XIAO_L, XIAO_W, XIAO_T = 21.0, 17.8, 1.0      # Seeed wiki: 21 x 17.8 mm; PCB thickness assumed 1.0
MIC_L, MIC_W, MIC_T = 16.5, 12.7, 1.6         # Adafruit fab print: 0.65 x 0.50 in; 1.6 mm PCB
PLUG_W, PLUG_T, PLUG_L = 12.0, 6.5, 18.0      # typical USB-C overmold, to be measured on the real cable
CABLE_D = 3.3                                 # Goobay Supersoft, ~3.3 mm


# v32 dimensions in mm. Measure the seated stack from the far PCB edge
# to the braid so the metal exposed beyond the PCB is counted only once.
ANKER_STACK = 46.0
ANKER_BODY = 20.0
ANKER_TAIL = 1.0  # additional length at the cable end only


def xiao_board(z0, y_back):
    """XIAO RP2350 placeholder lying in the XZ plane, components toward -Y,
    USB-C receptacle at the low-Z end. y_back: Y of the PCB's back face."""
    pcb = Pos(0, y_back - XIAO_T / 2, z0 + XIAO_L / 2) * fillet(Box(XIAO_W, XIAO_T, XIAO_L).edges().filter_by(Axis.Y), radius=1.5)
    usb = Pos(0, y_back - XIAO_T - 1.6, z0 + 3.6 - 1.0) * Box(8.9, 3.2, 7.3)
    mcu = Pos(0, y_back - XIAO_T - 0.45, z0 + 13.0) * Box(7.0, 0.9, 7.0)
    return pcb + usb + mcu


def mic_board(z_top):
    """ICS-43434 breakout placeholder: lies across the tube just under the
    grille, bottom side (with the sound port) facing up toward the grille."""
    pcb = Pos(0, 0, z_top - MIC_T / 2) * fillet(Box(MIC_L, MIC_W, MIC_T).edges().filter_by(Axis.Z), radius=1.27)
    pcb = pcb - (Pos(0, 0, z_top) * Cylinder(0.5, 4))                    # sound port through the PCB
    chip = Pos(0, 0, z_top - MIC_T - 0.5) * Box(3.5, 2.65, 1.0)
    return pcb + chip


def usb_plug(z_top, y_c):
    """Captive USB-C plug: metal tongue into the receptacle plus overmold below."""
    tongue = Pos(0, y_c, z_top + 3.3) * Box(8.3, 2.5, 6.6)
    over = Pos(0, y_c, z_top - PLUG_L / 2) * fillet(Box(PLUG_W, PLUG_T, PLUG_L).edges().filter_by(Axis.Z), radius=2.0)
    return tongue + over


TONGUE_X = 10.6            # centre of the tongue/groove across the split face (mm from the axis)
TONGUE_W, GROOVE_W = 0.8, 1.0
TONGUE_H, GROOVE_D = 1.2, 1.5  # tongue reaches 1.2 mm past the front half's face; groove 1.5 deep
DETENT_Z = (15.0, 40.0, 70.0, 95.0)


def seam_joint(front, back, z0, z1, R, mode="tongue"):
    """Tongue and groove along both long edges of the split face.
    mode="tongue": tongue on the back half, groove in the front half, with
    four snap detents (0.15 mm bumps that click into dimples).
    mode="spline": grooves in both halves plus two loose tongue strips, for
    printing the halves flat (a tongue can't print on the bed face)."""
    g = SEAM_GAP / 2
    length = z1 - z0
    zc = (z0 + z1) / 2
    extra = {}
    for sx in (-1, 1):
        x = sx * TONGUE_X
        groove_f = Pos(x, -g - GROOVE_D / 2 + 0.01, zc) * Box(GROOVE_W, GROOVE_D, length + 1.0)
        front = front - groove_f
        if mode == "tongue":
            tongue = Pos(x, g - (TONGUE_H + SEAM_GAP) / 2 + 0.01, zc) * Box(TONGUE_W, TONGUE_H + SEAM_GAP, length)
            back = back + tongue
            for z in DETENT_Z:
                # bump on the tongue's outer face: 0.3 mm past the groove wall going in,
                # then it drops into a dimple in that wall (the click)
                xo = sx * (TONGUE_X + TONGUE_W / 2)
                back = back + (Pos(xo, -g - 0.75, z) * Cylinder(0.4, 4.0))
                xr = sx * (TONGUE_X + GROOVE_W / 2)
                front = front - (Pos(xr, -g - 0.75, z) * Cylinder(0.45, 4.6))
        else:
            back = back - Pos(x, g + GROOVE_D / 2 - 0.01, zc) * Box(GROOVE_W, GROOVE_D, length + 1.0)
            extra[f"spline{0 if sx < 0 else 1}"] = Pos(x, 0, zc) * Box(TONGUE_W, 2 * GROOVE_D - 0.4, length - 0.5)
    return front, back, extra


def build_stick(profile="round", key="custom", chamfer=2.0, key_size=(24.0, 14.0), internals=True,
                joint="tongue", plate="fused", wired=False, anker=False, xiao_shift=0.0):
    """key_size: (length along the tube, width across it) of the custom key.
    wired: use v31 solder clearance and the cable's own molded collar.
    anker: use the same mounts with the v32 braided cable exit.
    xiao_shift: move the XIAO and Anker stop toward the key in mm.
    plate: "fused" (two clip ledges built into the back half, v26) or "loose"
    (the separate square switch plate on ribs and posts, for the flat halves)."""
    if xiao_shift and (not anker or not internals or not 0 <= xiao_shift <= 3.0):
        raise ValueError("The Anker mount allows a 0 to 3 mm shift toward the key")
    wired = wired or anker
    tail = ANKER_TAIL if anker else 0.0
    L, D = STICK_L + tail, STICK_D
    R = D / 2

    def prism(a, length, z0=0.0):
        return Pos(0, 0, z0) * extrude(section(profile, a), amount=length)

    body = prism(R, L)
    try:
        body = chamfer_fn(body.edges().group_by(Axis.Z)[0], length=1.5)
    except Exception:
        pass
    try:
        body = chamfer_fn(body.edges().group_by(Axis.Z)[-1], length=chamfer)
    except Exception:
        pass

    # Grille cut straight into the housing's top end: diagonal slits at 45 deg
    # Interior: round, but with a pointed-arch ceiling in each half (45-degree
    # sides, 10 mm flat top) so the halves print lying on their split face with
    # no supports. The outside stays round.
    ri0 = R - WALL
    arch = Pos(0, 0, WALL) * Rot(0, 0, 45) * Box(ri0 * 2, ri0 * 2, L - 2 * WALL, align=(Align.CENTER, Align.CENTER, Align.MIN))
    flat = Pos(0, 0, WALL) * Box(2 * R, 2 * (ri0 - 1.0), L - 2 * WALL, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t45 = ri0 / math.sqrt(2)          # height where the circle's slope reaches 45 degrees
    upper = Pos(0, 0, WALL) * (Box(2 * R, 2 * R, L - 2 * WALL, align=(Align.CENTER, Align.CENTER, Align.MIN))
                               - Box(2 * R, 2 * t45, L - 2 * WALL, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    interior = (prism(ri0, L - 2 * WALL, WALL) + upper) & arch & flat   # circle below 45 deg, straight 45 deg lines above
    shell = body - interior
    slit_r = R - chamfer - 1.2          # keep the slits on the flat, clear of the chamfer
    for k in range(-4, 5):
        v = k * 2.2
        if abs(v) >= slit_r - 0.8:
            continue
        half = math.sqrt(slit_r ** 2 - v ** 2) - 0.5
        if half < 1.5:
            continue
        with BuildSketch() as sl:
            SlotOverall(2 * half, 1.0)
        slot = Pos(0, 0, L - WALL - 1) * Rot(0, 0, 45) * Pos(0, v, 0) * extrude(sl.sketch, amount=WALL + 2)
        shell = shell - slot

    # One key on the front (-Y). The skirt reaches down into the well so the
    # cap reads as seated; the top stands 5 mm proud of the body.
    btn_z = L - 42.0
    btn_h = 28.0 if key == "rect" else (key_size[0] if key == "custom" else 18.0)
    if key == "custom":
        proud = KEY_PROUD
        floor = PLATE_FRONT      # plate top, mm in front of the axis: the switch sits deep so the key's skirt hides inside the wall
    else:
        floor = R + CAP_ABOVE_PLATE - CAP_TOP_OVER_PLATE
    kplane = Plane(origin=(0, -floor, btn_z), x_dir=(0, 0, 1), z_dir=(0, -1, 0))
    cap_plane = Plane(origin=(0, -(floor + SKIRT_ABOVE_PLATE), btn_z), x_dir=(0, 0, 1), z_dir=(0, -1, 0))
    if key == "rect":
        shell = key_well(shell, kplane, well_w=19.0, well_l=29.0, depth_out=12)
        cap = keycap(cap_plane, height=CAP_TOTAL_H)
    elif key == "custom":
        kl, kw = key_size
        corner = min(2.6, kw / 2 - 1.0)
        top_h = R + proud - floor                                   # key top above the plate
        flare_h = math.sqrt(R * R - (kw / 2) ** 2) - KEY_SINK - floor   # where the key starts to flare: the tube surface at the key's edge, before v27
        # Put the socket and skirt on the same first layer when printed top up.
        skirt_h = MX_SHOULDER_TOP + 0.1
        cap, wide = flared_key(kplane, kl, kw, top_h, flare_h, skirt_h, flare=KEY_FLARE, corner=corner)
        shell = shell - flared_opening(kplane, kl, kw, wide, flare_h, skirt_h, corner=corner)
    elif key == "square":
        shell = key_well(shell, kplane, well_w=19.0, well_l=19.0, depth_out=12)
        cap = keycap(cap_plane, units=1.0, height=CAP_TOTAL_H)
    else:
        shell = key_well(shell, kplane, well_w=19.0, well_l=19.0, depth_out=12, round_well=True)
        cap = round_keycap(cap_plane, height=CAP_TOTAL_H)
    switch = mx_switch(kplane)

    # LED above the key, between the key and the grille, clear of the fingers
    led_z = btn_z + btn_h / 2 + 9.0
    surf = half_width(profile, R, 0.0)
    shell = shell - (Pos(0, -surf, led_z) * Rot(90, 0, 0) * Cylinder(1.3, 6))
    led_pipe = Pos(0, -surf + 1.5, led_z) * Rot(90, 0, 0) * Cylinder(1.25, 3.1)

    # Captive cable: round exit and strain-relief boot in the bottom end
    if not wired:
        shell, boot = cable_exit(shell)

    extra = {}
    if internals:
        ri = R - WALL                                   # inner radius, 10 mm
        disk = lambda z0, h, r=ri: Pos(0, 0, z0) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # Board: XIAO lying flat, back face on two rails in the back half,
        # USB-C facing down into the captive plug.
        xiao_z0, xiao_yb = 6.0 + PLUG_L + 3.0 + tail, 0.7    # board's front face 0.3 mm past the seam, so the front half's clips stay on their side
        xiao_z0 += xiao_shift
        y_usb = xiao_yb - XIAO_T - 1.6
        socket_z = xiao_z0 + 3.6 - 1.0 - 7.3 / 2
        if anker:
            # Conservative width, thickness and braid envelopes for the
            # photographed cable. The metal section bridges to the socket.
            # Move the retaining face with the board to preserve plug travel.
            stop_top, radius = 2.5 + xiao_shift, 2.7
            shoulder = xiao_z0 + XIAO_L - ANKER_STACK
            plug = Pos(0, y_usb, shoulder + ANKER_BODY / 2) * Box(11, 8, ANKER_BODY)
            plug += Pos(0, y_usb, shoulder - 4) * Cylinder(2.3, 9)
            metal_start = shoulder + ANKER_BODY - 0.1
            plug += Pos(0, y_usb, (socket_z + metal_start) / 2) * Box(9, 3.4, socket_z - metal_start)
        elif wired:
            # Leave the molded collar outside. The end wall catches the
            # wider shoulder. Keep the channel open all the way to the seam.
            stop_top, radius = 2.4, 4.0
            plug = Pos(0, y_usb, socket_z - 11.5) * Box(13.5, 8, 23)
            plug += Pos(0, y_usb, socket_z - 27) * Cylinder(3.6, 9)
        else:
            plug = usb_plug(socket_z, y_usb)
            stop_top = plug.bounding_box().min.Z - 0.3
            radius = CABLE_D / 2 + 0.45
        stop = disk(WALL - 0.1, stop_top - WALL + 0.1)
        channel = Pos(0, y_usb / 2, 0) * Box(2 * radius, abs(y_usb), 20)
        for y in (y_usb, 0):
            channel += Pos(0, y, 0) * Cylinder(radius, 20)
        shell += stop - channel
        if wired:
            shell -= channel
        if anker:
            # Flare only the outer mouth to ease the braid over the rim.
            mouth = [e for e in shell.edges().group_by(Axis.Z)[0]
                     if e.bounding_box().size.X < 8 and abs(e.center().X) < 4]
            shell = chamfer_fn(mouth, length=0.8)

        board = xiao_board(xiao_z0, xiao_yb)
        for sx in (-1, 1):
            # Extend each rail to the board end. The small stop above it
            # prints on the rail instead of spanning the empty bore.
            rail_z = xiao_z0 + XIAO_L / 2 + 0.5
            if wired:
                # Support the underside inboard of the pads. Keep both
                # solder rows clear all the way to the wire exit.
                x = sx * 5.5
                rail = Pos(x, xiao_yb + 4.5, rail_z + 0.25) * Box(1.6, 9, XIAO_L - 0.5)
                rail += Pos(x, 3.3, xiao_z0 + XIAO_L + 1.5) * Box(1.6, 6.6, 2)
                shell += rail & disk(0, L, ri + 1)
                continue
            rail = Pos(sx * 8.0, xiao_yb + 3.0, rail_z) * Box(3.2, 6.0, XIAO_L - 1.0)
            rail += Pos(sx * 8.0, 2.0, xiao_z0 + XIAO_L + 1.4) * Box(3.2, 4.0, 2.8)
            # foot down to the split face, outside the board edge, so the rail grows from the bed
            rail = rail + Pos(sx * 9.5, xiao_yb / 2, rail_z) * Box(0.8, xiao_yb + 0.2, XIAO_L - 1.0)
            shell = shell + (rail & disk(0, L))
            clip = Pos(sx * 8.3, xiao_yb - XIAO_T - 3.0, xiao_z0 + XIAO_L / 2) * Box(1.4, 6.0, 6.0)
            shell = shell + (clip & disk(0, L))

        if wired:
            # Limit lift over the metal receptacle, clear of the pad rows.
            shell += Pos(0, -7.5, xiao_z0 + 1.5) * Box(6, 6, 3)

        plate_t = 1.5
        # Pocket in the back half around the switch body: the pointed-arch ceiling
        # pinches in behind a deep switch (wall stays >= 1.3 mm here).
        shell = shell - (Pos(0, 3.5, btn_z) * Box(16.2, 7.0, 17.2))
        # Extra clearance for solder at the two MX pins. Follow the tube
        # radius to leave at least 1.2 mm of material behind the pocket.
        pin_pocket = Pos(0, 8, btn_z) * Box(14.4, 6, 17.2)
        shell -= pin_pocket & disk(0, L, R - 1.2)
        fused_plate = None
        if plate == "fused":
            # Switch plate built into the back half (v26): only the two sides
            # where the MX clips are (across the tube, |x| = 7) get a 1.5 mm
            # ledge. Small lips at both ends of each ledge make a nook that the
            # switch's top flange (15.6 mm) drops into, so it can't slide along
            # the tube. The switch clicks in from the front with the shell open.
            hole = PLATE_HOLE / 2
            y0, y1 = -floor, -floor + plate_t                 # plate top, plate back
            ys = SEAM_GAP / 2                                  # back half starts here
            lz = 19.4                                          # ledge length along the tube
            for sx in (-1, 1):
                # behind the seam: runs into the side wall
                yb = max(ys, y0)
                fused = Pos(sx * (hole + 10.5) / 2, (yb + y1) / 2, btn_z) * Box(10.5 - hole, y1 - yb, lz)
                # in front of the seam: stays clear of the front half's bead (r 9.2)
                if y0 < ys:
                    fused += Pos(sx * (hole + 9.0) / 2, (y0 + ys) / 2, btn_z) * Box(9.0 - hole, ys - y0, lz)
                for sz in (-1, 1):
                    zc = btn_z + sz * (MX_FLANGE / 2 + 0.15 + (lz / 2 - MX_FLANGE / 2 - 0.15) / 2)
                    fused += Pos(sx * (hole + 9.0) / 2, y0 - 0.5, zc) * Box(9.0 - hole, 1.0, lz / 2 - MX_FLANGE / 2 - 0.15)
                fused_plate = fused if fused_plate is None else fused_plate + fused
        else:
            # Switch plate: separate printed part. The switch clicks into it first,
            # then it drops into the front half on four ribs and is held by posts
            # from the back half when the shell closes.
            plate = (kplane.location * Pos(0, 0, -plate_t / 2) * Box(22.0, 18.0, plate_t)) & disk(0, L, ri - 0.2)
            plate = plate - (kplane.location * Box(14.0, 14.0, 10))
            for sx in (-1, 1):
                for sz in (-1, 1):
                    pz = btn_z + sz * 10.0           # beyond the switch's ends (it spans +/-7.8)
                    rib = Pos(sx * 9.1, -floor - 2.0, pz) * Box(1.0, 4.0, 1.6)            # in front of the plate, outside the key's path
                    post = Pos(sx * 8.2, -floor + plate_t + 5.0, pz) * Rot(0, 45, 0) * Box(1.6, 10.0, 1.6)  # diamond section: self-supporting
                    shell = shell + (rib & disk(0, L)) + (post & disk(0, L))

        # LED: a 3 mm diffused LED behind the window (the XIAO's own LED is
        # down by the cable, under the fingers), on two wires to a GPIO.
        led_body = Pos(0, -surf + 5.4, led_z) * Rot(90, 0, 0) * Cylinder(1.5, 4.5)

        # Mic: breakout lies across the tube under the grille, sound port up,
        # on a 1.5 mm open-cell foam disc that seals it to the slits. The wall
        # is thinned to 1.6 mm here because the board's diagonal is 19.8 mm.
        foam_t = 1.5
        mic_top = L - WALL - foam_t
        shell = shell - disk(mic_top - MIC_T - 2.0, MIC_T + 2.0 + foam_t, ri + 0.4)   # pocket up to the end wall
        z_sh = mic_top - MIC_T - 1.6
        shelf = disk(z_sh, 1.6, ri + 0.4) - (Pos(0, 0, z_sh - 0.01) * Cone(ri + 0.41, ri - 1.0, 1.42, align=(Align.CENTER, Align.CENTER, Align.MIN))) \
            - disk(z_sh + 1.4, 0.3, ri - 1.0)   # 45-degree underside: self-supporting
        shell = shell + shelf
        mic = mic_board(mic_top)
        foam = disk(mic_top, foam_t, ri - 0.6)

        extra = {"xiao": board, "mic": mic, "plug": plug, "ledbody": led_body, "foam": foam}
        if plate != "fused":
            extra["plate"] = plate

    # Screws on the back into heat-set inserts in bosses on the front half,
    # placed between the parts: under the switch and between key and mic.
    screws, inserts = [], []
    for z in (55.0 if wired else 52.0, 104.0):
        z += tail
        rb = 3.0
        tear = lambda y: (Pos(0, y, z) * Rot(90, 0, 0) * Cylinder(rb, R)) + (Pos(0, y, z) * Rot(0, 45, 0) * Box(rb * 1.414, R, rb * 1.414))
        boss_f = tear(-R / 2 - 0.1)
        boss_b = tear(R / 2 + 0.1)
        shell = shell + ((boss_f + boss_b) & (Pos(0, 0, 0) * Cylinder(R - 0.5, 2 * L)))
        shell = shell - (Pos(0, -2.0, z) * Rot(90, 0, 0) * Cylinder(1.6, 4.0))      # M2 insert, 3.2 mm hole
        shell = shell - (Pos(0, R / 2, z) * Rot(90, 0, 0) * Cylinder(1.1, R))       # screw clearance
        shell = shell - (Pos(0, R - 0.4, z) * Rot(90, 0, 0) * Cylinder(2.3, 2.0))   # head counterbore
        # M2 x 14 from the counterbore floor, with 0.6 mm to the blind end.
        screw = screw_head(d=4.0) + Pos(0, 0, -7) * Cylinder(1, 14)
        screws.append(Pos(0, R - 1.4, z) * Rot(-90, 0, 0) * screw)
        inserts.append(Pos(0, -2.0, z) * Rot(90, 0, 0) * (Cylinder(1.6, 4.0) - Cylinder(1.0, 5.0)))

    # Seam: inner bead so the wall is thick enough for a groove, then split.
    j_z0, j_z1 = 4.0, L - 12.0          # stop below the mic pocket (wall is thinned there)
    if internals:
        bead_ring = (Pos(0, 0, j_z0) * Cylinder(R - WALL + 0.1, j_z1 - j_z0, align=(Align.CENTER, Align.CENTER, Align.MIN))) \
            - (Pos(0, 0, j_z0 - 1) * Cylinder(9.2, j_z1 - j_z0 + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        bead = bead_ring & (Pos(0, 0, j_z0) * Box(2 * R, 5.0, j_z1 - j_z0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        shell = shell + bead
        if wired:
            # At the pad rows the seam bead can otherwise crowd the wires.
            # Leave 0.75 mm before the grooves at |x| = 10.1.
            for sx in (-1, 1):
                shell -= Pos(sx * 7.9, 0, xiao_z0 + XIAO_L / 2) * Box(2.9, 8, XIAO_L + 3)
    front, back = split_front_back(shell, y_split=0.0)
    if internals and joint != "none":
        front, back, joint_parts = seam_joint(front, back, j_z0 + 2, j_z1 - 2, R, mode=joint)
        extra.update(joint_parts)
    if internals and fused_plate is not None:
        back = back + fused_plate          # added after the split: the ledges reach 0.8 mm past the seam
    parts = {"front": front, "back": back, "button": cap, "switch": switch,
             "led": led_pipe, **extra}
    if not wired:
        parts["boot"] = boot
    for k, sc in enumerate(screws):
        parts[f"screw{k}"] = sc
    for k, ins in enumerate(inserts):
        parts[f"insert{k}"] = ins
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
    shell = key_well(shell, kplane, well_w=19.0, well_l=19.0, depth_out=10, round_well=True)
    cap = round_keycap(Plane(origin=(floor_x - SKIRT_ABOVE_PLATE, 0, btn_z), x_dir=(0, 0, 1), z_dir=(-1, 0, 0)),
                       height=CAP_TOTAL_H)
    switch = mx_switch(kplane)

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
    parts = {"front": front, "back": back, "button": cap, "switch": switch, "led": led_pipe, "boot": boot}
    for k, s in enumerate(screws):
        parts[f"screw{k}"] = s
    return parts


if __name__ == "__main__":
    # The walkie-talkie and the other stick variants were dropped after v10;
    # see cad/renders/history/ and git history.
    # 2 mm chamfer chosen after comparing 1, 2 and 3 mm (v14).
    # Key variant 2 (14 x 24 mm) chosen after comparing four sizes (v18).
    variants = (("stick", build_stick),)
    for name, fn in variants:
        parts = fn()
        save(name, parts)
        bb = Compound(children=list(parts.values())).bounding_box()
        print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, "
              f"parts: {', '.join(parts)}")
