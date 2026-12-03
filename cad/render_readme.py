"""Beauty shots of the current stick for the README, in Blender (Cycles).

Run:  blender -b --python cad/render_readme.py -- [preview] [only=hero,top_end]
Writes JPEGs to docs/images/. Needs cad/out/*.stl from build_models.py.
Reuses the scene helpers, materials and labels from render.py.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as r  # noqa: E402

IMAGES = Path(__file__).resolve().parent.parent / "docs" / "images"
IMAGES.mkdir(parents=True, exist_ok=True)
PREVIEW = "preview" in sys.argv


def setup(width, height):
    sc = r.reset()
    scale = 0.25 if PREVIEW else 1.0
    sc.render.resolution_x = int(width * scale)
    sc.render.resolution_y = int(height * scale)
    sc.cycles.samples = 32 if PREVIEW else 96
    sc.cycles.adaptive_threshold = 0.05 if PREVIEW else 0.015
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    return sc


def to_world(loc, rot_z_deg, along_mm, up_mm=12.0, side_mm=0.0):
    """World point for a spot on a stick placed with device(loc, rot_z_deg).
    along_mm: distance from the bottom end toward the top end (model Z).
    up_mm: height above the desk. side_mm: model X."""
    a = math.radians(rot_z_deg)
    x, y = side_mm / 1000, along_mm / 1000
    return Vector((loc[0] + x * math.cos(a) - y * math.sin(a),
                   loc[1] + x * math.sin(a) + y * math.cos(a),
                   loc[2] + up_mm / 1000))


def stick_with_cable(loc, rot, bends):
    """The stick plus a cable that leaves the boot and follows `bends`,
    given as (along_mm, side_mm) pairs in the stick's own frame."""
    r.device("stick", "main", loc, rot)
    pts = [to_world(loc, rot, -8.5, 12.0)]
    for along, side in bends:
        pts.append(to_world(loc, rot, along, 1.7, side))
    r.cable(pts, "main")


def save(name):
    path = IMAGES / (name + ("_preview" if PREVIEW else "") + ".jpg")
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("WROTE", path)


# ---------------------------------------------------------------------------
# Shots
# ---------------------------------------------------------------------------
def centered(rot, along_mm=59.0):
    """Stick position that puts the given point of its axis at the origin."""
    c = to_world((0.0, 0.0, 0.0), rot, along_mm, 0.0)
    return (-c.x, -c.y, 0.0)


def hero():
    """Wide banner: the stick seen low from the top end, grille and key in view."""
    setup(2000, 1000)
    r.studio()
    rot = 148
    loc = centered(rot)
    stick_with_cable(loc, rot, [(-45, 0), (-95, -10), (-160, -45), (-300, -60)])
    key = to_world(loc, rot, 76, 26)
    r.camera((0.075, -0.29, 0.115), Vector((-0.003, 0.0, 0.012)), lens=78, fstop=8.0,
             focus=(key - Vector((0.075, -0.29, 0.115))).length)
    save("hero")


def top_end():
    """Close-up of the chamfered top end with the grille slits."""
    setup(1600, 1200)
    r.studio()
    loc, rot = (0.0, 0.0, 0.0), -35
    stick_with_cable(loc, rot, [(-45, 0), (-120, -30), (-220, -10)])
    tip = to_world(loc, rot, 110, 13)
    r.camera((0.170, 0.168, 0.075), tip, lens=100, fstop=8.0)
    save("top_end")


def key():
    """The purple key with its talk and live labels, from above and to the side."""
    setup(1600, 1200)
    r.studio()
    rot = 90
    loc = centered(rot, 80)
    stick_with_cable(loc, rot, [(-45, 0), (-110, -25), (-220, -40)])
    k = to_world(loc, rot, 80, 25)
    cam = Vector((0.06, -0.15, 0.17))
    r.camera(cam, k, lens=100, fstop=5.6)
    save("key")


def overhead():
    """Straight down on the desk, with the cable curving away."""
    setup(1600, 1000)
    r.studio()
    # top end toward the upper right, so the name reads left to right
    rot = -58
    loc = centered(rot, 40)
    stick_with_cable(loc, rot, [(-35, 0), (-70, -6), (-100, -30), (-118, -68), (-150, -92), (-300, -105)])
    r.camera((-0.022, -0.012, 0.40), (-0.022, -0.012, 0.0), lens=64, fstop=11)
    save("overhead")


def open_shell():
    """Back half lifted off: the front half as a tray with the parts inside."""
    setup(1600, 1000)
    r.studio()
    r.device("stick", "main", (-0.0635, 0.016, 0), 90, back_up=True, hide=("back",), lift=0.0045, labels=False)
    r.device("stick", "main", (0.0635, -0.022, 0), 90,
             hide=("front", "button", "switch", "led", "boot", "xiao", "mic", "plug", "plate", "ledbody",
                   "foam", "insert0", "insert1"), labels=False)
    r.camera((0.0, -0.20, 0.27), (0.0, -0.003, 0.0), lens=72, fstop=11)
    save("open")


def exploded():
    """Exploded along the depth: back half, board, plate and switch, front half."""
    setup(1600, 1000)
    r.studio()
    off = {"back": (0, 34, 0), "screw0": (0, 48, 0), "screw1": (0, 48, 0),
           "xiao": (0, 20, 0), "plug": (0, 20, 0), "mic": (0, 20, 0), "foam": (0, 20, 0),
           "plate": (0, 8, 0), "switch": (0, 8, 0), "ledbody": (0, 8, 0),
           "button": (0, -14, 0), "boot": (0, 0, -14)}
    r.device("stick", "main", (-0.0635, 0.0, 0), 90, offsets=off, back_up=True, lift=0.006, labels=False)
    r.camera((0.05, -0.25, 0.20), (0.0, 0.006, 0.022), lens=62, fstop=11)
    save("exploded")


SHOTS = dict(hero=hero, top_end=top_end, key=key, overhead=overhead, open=open_shell, exploded=exploded)

if __name__ == "__main__":
    only = [a for a in sys.argv if a.startswith("only=")]
    names = only[0][5:].split(",") if only else list(SHOTS)
    for n in names:
        SHOTS[n]()
