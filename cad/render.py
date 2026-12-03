"""Studio renders of the Sotto concepts, in Blender (Cycles).

Run:  blender -b --python cad/render.py -- [preview]
Writes PNGs to cad/renders/. Needs cad/out/*.stl from build_models.py.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
RENDERS = HERE / "renders"
RENDERS.mkdir(exist_ok=True)
PREVIEW = "preview" in sys.argv

# Model dimensions (mm), matching build_models.py
STICK = dict(L=118.0, R=12.0, back=12.0, btn_z=76.0, btn_h=28.0)
WALKIE = dict(H=104.0, W=60.0, T=22.0)

PURPLE = (0.20, 0.09, 0.95)
COLORWAYS = {
    "main": dict(body=(0.045, 0.047, 0.052), back=(0.038, 0.040, 0.045), button=PURPLE,
                 text=(0.62, 0.62, 0.64), accent=PURPLE, cable=(0.012, 0.012, 0.014)),
    # body, back half, button, text, accent text
    "light": dict(body=(0.74, 0.745, 0.73), back=(0.70, 0.705, 0.69), button=(1.0, 0.22, 0.02),
                  text=(0.02, 0.02, 0.02), accent=(1.0, 0.22, 0.02), cable=(0.04, 0.04, 0.045)),
    "dark": dict(body=(0.035, 0.036, 0.038), back=(0.03, 0.031, 0.033), button=(1.0, 0.22, 0.02),
                 text=(0.75, 0.75, 0.73), accent=(1.0, 0.22, 0.02), cable=(1.0, 0.22, 0.02)),
}


# ---------------------------------------------------------------------------
# Scene helpers
# ---------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02 if PREVIEW else 0.012
    sc.cycles.samples = 48 if PREVIEW else 192
    sc.cycles.max_bounces = 6
    sc.cycles.use_denoising = False
    sc.render.resolution_x = 800 if PREVIEW else 1600
    sc.render.resolution_y = 600 if PREVIEW else 1200
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -1.6
    sc.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("world")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.8, 0.8, 0.79, 1)
    bg.inputs[1].default_value = 0.22
    return sc


def material(name, color, rough=0.5, metallic=0.0, emission=None, strength=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1)
        p.inputs["Emission Strength"].default_value = strength
    if bump > 0:
        # Fine bead-blasted texture
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 900.0
        tex.inputs["Detail"].default_value = 2.0
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.00004
        nt.links.new(tex.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def import_stl(path):
    bpy.ops.wm.stl_import(filepath=str(path))
    ob = bpy.context.selected_objects[0]
    if bpy.app.version >= (4, 1, 0):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    else:
        bpy.ops.object.shade_smooth()
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(32)
    return ob


def text(parent, body, size, loc, mat, rot=None, align="CENTER", extrude=0.03):
    cu = bpy.data.curves.new("txt", type="FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.space_character = 1.08
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = Matrix.Translation(loc) @ (rot if rot is not None else Matrix.Identity(4))
    return ob


FACE_NEG_Y = Matrix.Rotation(math.radians(90), 4, "X")                   # text facing -Y, reading along +X
FACE_NEG_Y_VERT = FACE_NEG_Y @ Matrix.Rotation(math.radians(90), 4, "Z")  # text facing -Y, reading up +Z


def device(name, colorway, loc, rot_z_deg, standing=False, hide=(), offsets=None, back_up=False, lift=0.0,
           labels=True):
    """Import one device under an empty: lying on its back, front face up.
    hide: part names to skip; offsets: {part: (dx, dy, dz) mm} in model space
    (for exploded views); back_up: lie on the front instead (open views)."""
    offsets = offsets or {}
    cw = COLORWAYS[colorway]
    mats = dict(
        body=material(f"{name}_body", cw["body"], rough=0.52, bump=0.25),
        back=material(f"{name}_back", cw["back"], rough=0.55, bump=0.25),
        button=material(f"{name}_btn", cw["button"], rough=0.42, bump=0.1),
        boot=material(f"{name}_boot", cw["cable"], rough=0.55),
        grille=material(f"{name}_grille", (0.10, 0.10, 0.11), rough=0.32, metallic=0.85),
        switch=material(f"{name}_switch", (0.012, 0.012, 0.014), rough=0.45),
        screw=material(f"{name}_screw", (0.55, 0.55, 0.56), rough=0.3, metallic=1.0),
        led=material(f"{name}_led", (0.8, 0.75, 1.0), rough=0.3, emission=(0.55, 0.4, 1.0), strength=8.0),
        xiao=material(f"{name}_xiao", (0.02, 0.025, 0.06), rough=0.35),
        mic=material(f"{name}_mic", (0.015, 0.015, 0.015), rough=0.35),
        plug=material(f"{name}_plug", (0.02, 0.02, 0.022), rough=0.5),
        plate=material(f"{name}_plate", (0.30, 0.30, 0.32), rough=0.6),
        ledbody=material(f"{name}_ledbody", (0.9, 0.88, 1.0), rough=0.2, emission=(0.55, 0.4, 1.0), strength=3.0),
        foam=material(f"{name}_foam", (0.01, 0.01, 0.01), rough=1.0),
        insert=material(f"{name}_insert", (0.8, 0.6, 0.25), rough=0.3, metallic=1.0),
        text=material(f"{name}_txt", cw["text"], rough=0.6),
        accent=material(f"{name}_acc", cw["accent"], rough=0.6),
    )
    root = bpy.data.objects.new(f"{name}_root", None)
    bpy.context.collection.objects.link(root)
    is_stick = name.startswith("stick")
    depth = 2 * STICK["back"] if is_stick else WALKIE["T"]

    for stl in sorted(OUT.glob(f"{name}_*.stl")):
        part = stl.stem.split("_", 1)[1]
        if part in hide:
            continue
        ob = import_stl(stl)
        key = ("screw" if part.startswith("screw") else "button" if part.startswith("button")
               else "insert" if part.startswith("insert") else {"front": "body"}.get(part, part))
        ob.data.materials.append(mats[key])
        if part in offsets:
            ob.location = offsets[part]
        ob.parent = root

    if is_stick and labels and "front" not in hide:
        s = STICK
        yf = lambda x: -math.sqrt(s["R"] ** 2 - x * x) - 0.03   # on the curved front
        bh = {"stickk1": 20.0, "stickk2": 24.0, "stickk3": 28.0, "stickk4": 32.0}.get(name, 24.0)
        led_z = s["btn_z"] + bh / 2 + 9.0
        text(root, "live", 1.9, Vector((2.0, yf(3.5), led_z)), mats["text"], FACE_NEG_Y, align="LEFT")
        # the name reads up the stick; it sits on the crest and is extruded deeper,
        # so the curved surface doesn't swallow it the way it hides the small labels
        text(root, "sotto—1", 3.2, Vector((0, -s["R"] - 0.02, 32.0)), mats["text"], FACE_NEG_Y_VERT,
             extrude=0.12)
        text(root, "talk", 1.9, Vector((0, yf(2.5), s["btn_z"] - bh / 2 - 4.0)), mats["accent"], FACE_NEG_Y)
        text(root, "mic ↑", 1.9, Vector((0, yf(2.0), 109.0)), mats["text"], FACE_NEG_Y)
        # tick marks: a small Teenage-Engineering-ish detail
        for i in range(5):
            text(root, "—", 1.8, Vector((0, yf(1.0), 12.0 + i * 2.6)), mats["text"], FACE_NEG_Y)
    elif not is_stick:
        w = WALKIE
        y = -w["T"] / 2 - 0.02
        text(root, "ptt—1", 5.0, Vector((-w["W"] / 2 + 8.0, y, w["H"] - 13.0)), mats["text"], FACE_NEG_Y, align="LEFT")
        text(root, "live", 2.2, Vector((w["W"] / 2 - 13.0, y, w["H"] - 12.0)), mats["text"], FACE_NEG_Y, align="RIGHT")
        text(root, "◀ talk", 2.4, Vector((-w["W"] / 2 + 8.0, y, w["H"] - 34.0)), mats["accent"], FACE_NEG_Y, align="LEFT")
        text(root, "push · hold · talk · release", 2.0, Vector((0, y, 14.0)), mats["text"], FACE_NEG_Y)
        text(root, "48 khz · usb", 2.0, Vector((0, y, 7.0)), mats["text"], FACE_NEG_Y)
        text(root, "mic ↑", 2.2, Vector((0, y, w["H"] - 12.0)), mats["text"], FACE_NEG_Y)

    # Lie on the back with the front up (model -Y -> world +Z), then place
    lie = Matrix.Rotation(math.radians(90 if back_up else -90), 4, "X")
    loc = (loc[0], loc[1], loc[2] + lift)
    root.matrix_world = (Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rot_z_deg), 4, "Z")
                         @ Matrix.Scale(0.001, 4) @ Matrix.Translation((0, 0, depth / 2)) @ lie)
    return root, mats


def cable(points_world, colorway):
    """USB-C plug plus a soft cable following points on the floor."""
    cu = bpy.data.curves.new("cable", type="CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0017
    cu.bevel_resolution = 6
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points_world) - 1)
    for bp, p in zip(sp.bezier_points, points_world):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("cable", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material("cable", COLORWAYS[colorway]["cable"], rough=0.6))
    return ob


def plug(loc, direction_deg, colorway):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.scale = (0.0068, 0.020, 0.0058)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(direction_deg))
    mod = ob.modifiers.new("bevel", "BEVEL")
    mod.width = 0.0022
    mod.segments = 6
    bpy.ops.object.shade_smooth()
    col = (0.04, 0.04, 0.045) if colorway == "light" else (1.0, 0.22, 0.02)
    ob.data.materials.append(material("plug", col, rough=0.5))
    return ob


def studio(floor_color=(0.46, 0.465, 0.455)):
    bpy.ops.mesh.primitive_plane_add(size=6)
    floor = bpy.context.active_object
    floor.data.materials.append(material("floor", floor_color, rough=0.85))

    def area(name, loc, size, power, color=(1, 1, 1)):
        L = bpy.data.lights.new(name, "AREA")
        L.size = size
        L.energy = power
        L.color = color
        ob = bpy.data.objects.new(name, L)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        d = Vector((0, 0, 0)) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return ob

    area("key", (-0.45, -0.35, 0.65), 0.7, 32)
    area("fill", (0.6, -0.2, 0.35), 0.9, 9, (0.95, 0.97, 1.0))
    area("rim", (0.2, 0.6, 0.35), 0.5, 16)


def camera(loc, target, lens=85, fstop=5.6, focus=None):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.clip_start = 0.01
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = fstop
    ob = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.dof.focus_distance = focus if focus else d.length
    bpy.context.scene.camera = ob
    return ob


def render(name):
    path = RENDERS / (name + ("_preview" if PREVIEW else "") + ".png")
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("WROTE", path)


def tail_point(loc, rot_z_deg, depth_mm, dist_mm):
    """World point on the device's axis beyond the bottom end, at cable height."""
    a = math.radians(rot_z_deg)
    # model -Z (bottom) maps to world -Y before the Z rotation
    d = dist_mm / 1000
    return Vector((loc[0] + math.sin(a) * d, loc[1] - math.cos(a) * d, depth_mm / 2000))


# ---------------------------------------------------------------------------
# Shots
# ---------------------------------------------------------------------------
def shot_hero(name, colorway, out):
    reset()
    studio()
    rot = 100
    length = 0.116 if name == "stick" else 0.104
    loc = (length / 2 * 0.98 - 0.01, length / 2 * 0.17 + 0.01, 0)
    device(name, colorway, loc, rot)
    depth = 2 * STICK["back"] if name == "stick" else WALKIE["T"]
    p0 = tail_point(loc, rot, depth, 12)
    a = math.radians(rot)
    t1 = tail_point(loc, rot, depth, 8.5)
    t2 = tail_point(loc, rot, depth, 50)
    t2.z = 0.0017
    pts = [t1, t2, t2 + Vector((0.05, -0.06, 0)), t2 + Vector((0.12, -0.22, 0))]
    cable(pts, colorway)
    cz = 0.03 if name == "stick" else 0.025
    camera((0.15, -0.34, 0.29), (0.0, 0.0, cz * 0.4), lens=85, fstop=8.0)
    render(out)


def shot_pair(colorway, out, top_down=False):
    reset()
    studio()
    device("stick", colorway, (-0.035, 0.0, 0), 0)
    device("walkie", colorway, (0.04, 0.004, 0), 0)
    for x, depth, d in ((-0.035, 2 * STICK["back"], 0.0), (0.04, WALKIE["T"], 0.004)):
        cable([Vector((x, d - 0.0085, depth / 2000)), Vector((x, d - 0.05, 0.0017)),
               Vector((x * 1.6, d - 0.13, 0.0017)), Vector((x * 3.0, d - 0.25, 0.0017))], colorway)
    if top_down:
        camera((0.0, 0.03, 0.62), (0.0, 0.03, 0.0), lens=70, fstop=11)
    else:
        camera((0.19, -0.37, 0.37), (0.0, 0.045, 0.0), lens=80, fstop=8.0)
    render(out)


def shot_grille_detail(colorway, out):
    reset()
    studio()
    device("stick", colorway, (0, 0, 0), -35)
    camera((0.155, 0.16, 0.06), (0.067, 0.097, 0.011), lens=100, fstop=16.0)
    render(out)


def shot_stick_variants(colorway, out):
    """The three stick variants side by side."""
    reset()
    studio()
    for i, name in enumerate(("stick", "stickrk", "sticksq")):
        x = (i - 1) * 0.045
        device(name, colorway, (x, 0.0, 0), 0)
        cable([Vector((x, -0.0085, 0.012)), Vector((x, -0.04, 0.0017)),
               Vector((x * 1.3, -0.12, 0.0017)), Vector((x * 2.0, -0.25, 0.0017))], colorway)
    camera((0.10, -0.27, 0.26), (0.0, 0.05, 0.0), lens=80, fstop=8.0)
    render(out)


def shot_stick_views(colorway, out):
    """Front and side views of the stick, lying on the desk."""
    reset()
    studio()
    device("stick", colorway, (-0.022, -0.06, 0), 0)
    device("stick", colorway, (0.022, -0.06, 0), 0)
    root = bpy.data.objects["stick_root.001"]
    # second copy turned onto its side to show the key's profile
    root.matrix_world = (Matrix.Translation((0.022, -0.06, 0)) @ Matrix.Scale(0.001, 4)
                         @ Matrix.Translation((0, 0, STICK["back"])) @ Matrix.Rotation(math.radians(-90), 4, "X")
                         @ Matrix.Rotation(math.radians(90), 4, "Z"))
    camera((0.0, 0.0, 0.42), (0.0, 0.0, 0.0), lens=85, fstop=11)
    render(out)


def floor_label(body, loc, size=0.006):
    cu = bpy.data.curves.new("lbl", type="FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new("lbl", cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(material("lbl", (0.05, 0.05, 0.055), rough=0.7))


def shot_chamfers(colorway, out, overhead=False):
    """Stick ends with 1, 2 and 3 mm chamfers, side by side."""
    reset()
    studio()
    for i, (name, label) in enumerate((("stickc1", "1 mm"), ("stick", "2 mm"), ("stickc3", "3 mm"))):
        x = (i - 1) * 0.036
        device(name, colorway, (x, 0.04, 0), 180)
        floor_label(label, (x, -0.102, 0.0002))
    if overhead:
        camera((0.0, -0.035, 0.46), (0.0, -0.035, 0.0), lens=70, fstop=16)
    else:
        camera((0.0, -0.29, 0.11), (0.0, -0.085, 0.008), lens=85, fstop=16)
    render(out)


def shot_key_variants(colorway, out, overhead=True):
    """Numbered key variants side by side."""
    reset()
    studio()
    names = ("stickk1", "stickk2", "stickk3", "stickk4")
    for i, name in enumerate(names):
        x = (i - 1.5) * 0.034
        device(name, colorway, (x, -0.05, 0), 0)
        floor_label(str(i + 1), (x, 0.082, 0.0002), size=0.008)
    if overhead:
        camera((0.0, 0.035, 0.42), (0.0, 0.035, 0.0), lens=60, fstop=16)
    else:
        camera((0.10, -0.20, 0.17), (0.0, 0.035, 0.0), lens=80, fstop=11)
    render(out)


def shot_open(colorway, out):
    """Back half removed: the front half as a tray with everything inside,
    and the back half beside it, inside up."""
    reset()
    studio()
    device("stick", colorway, (-0.0635, 0.016, 0), 90, back_up=True, hide=("back",), lift=0.0045, labels=False)
    device("stick", colorway, (0.0635, -0.022, 0), 90, hide=("front", "button", "switch", "led", "boot", "xiao", "mic",
                                                         "plug", "plate", "ledbody", "foam", "insert0", "insert1"),
           labels=False)
    camera((0.0, -0.20, 0.27), (0.0, 0.0, 0.0), lens=55, fstop=11)
    render(out)


def shot_exploded(colorway, out):
    """Exploded along the depth: back half, board and plug, plate and switch, front half, key."""
    reset()
    studio()
    off = {"back": (0, 34, 0), "screw0": (0, 48, 0), "screw1": (0, 48, 0),
           "xiao": (0, 20, 0), "plug": (0, 20, 0), "mic": (0, 20, 0), "foam": (0, 20, 0),
           "plate": (0, 8, 0), "switch": (0, 8, 0), "ledbody": (0, 8, 0),
           "button": (0, -14, 0), "boot": (0, 0, -14)}
    device("stick", colorway, (-0.0635, 0.0, 0), 90, offsets=off, back_up=True, lift=0.006, labels=False)
    camera((0.05, -0.27, 0.22), (0.0, 0.0, 0.022), lens=50, fstop=11)
    render(out)


def shot_walkie_grille(colorway, out):
    reset()
    studio()
    device("walkie", colorway, (0, 0, 0), -35)
    camera((0.15, 0.16, 0.07), (0.058, 0.085, 0.012), lens=100, fstop=16.0)
    render(out)


if __name__ == "__main__":
    shots = [
        lambda: shot_open("main", "open"),
        lambda: shot_exploded("main", "exploded"),
        lambda: shot_hero("stick", "main", "stick_hero"),
    ]
    only = [a for a in sys.argv if a.startswith("only=")]
    idx = [int(i) for i in only[0][5:].split(",")] if only else range(len(shots))
    for i in idx:
        shots[i]()
