"""Export the v31 wired XIAO test and full shell in A1 mini orientation."""
import argparse
from pathlib import Path

from build123d import Box, Pos, Rot, export_stl
import numpy as np
import trimesh
from trimesh.intersections import mesh_plane, plane_lines

from build_models import build_stick
from check_print import PRINT, check_mesh, check_project


def check_bores(mesh, side):
    # The print rotation puts the screw axis along X. Sample near the
    # split face, clear of the head recess and inside the insert pocket.
    x = mesh.bounds[1, 0] - (11 if side == "back" else 1)
    section = mesh_plane(mesh, [0, 1, 0], [0, 0, 0])
    hits, _ = plane_lines([x, 0, 0], [1, 0, 0], section.transpose(1, 0, 2))
    radius = 1.1 if side == "back" else 1.6
    for z in (55, 104):
        if z > mesh.extents[2]:
            continue
        edges = np.unique(hits[:, 2].round(3))
        local = edges[np.abs(edges - z) < 4]
        if len(local) != 4 or not np.allclose(local - z, [-3, -radius, radius, 3], atol=0.01):
            raise ValueError(f"{side} screw mount at {z} mm has unexpected section {local}")


def export_wired(directory):
    directory.mkdir(parents=True, exist_ok=True)
    parts = build_stick(wired=True)
    # Include the two snap positions, end stops and first screw post.
    test_region = Pos(0, 0, 30) * Box(40, 40, 60)
    # Allow for solder on either face along both rows of pads.
    envelopes = {name: parts[name] for name in ("xiao", "plug")}
    for x in (-7.75, 7.75):
        envelopes[f"pads {x}"] = Pos(x, 0, 37.5) * Box(2.5, 7.6, 21)
    for side in ("front", "back"):
        shell = parts[side]
        for name, envelope in envelopes.items():
            overlap = (shell & envelope).volume
            if overlap > 1e-5:
                raise ValueError(f"{side} overlaps {name} by {overlap:.3f} mm³")
        for label, shape in (("Chut", shell), ("Fit", shell & test_region)):
            path = directory / f"{label}-{side}.stl"
            upright = Rot(0, 0, -90) * shape
            bounds = upright.bounding_box()
            centre = bounds.center()
            upright = Pos(-centre.X, -centre.Y, -bounds.min.Z) * upright
            export_stl(upright, str(path), tolerance=0.01, angular_tolerance=0.1)
            mesh = trimesh.load(path)
            check_mesh(path.stem, mesh)
            check_bores(mesh, side)
            if mesh.body_count != 1:
                raise ValueError(f"{path} has disconnected features")
            print(path, mesh.extents)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check-projects", action="store_true", help="compare with both saved 3MF projects")
    args = parser.parse_args()
    export_wired(args.directory)
    if args.check_projects:
        for project, label in (("fit", "Fit"), ("shell", "Chut")):
            check_project(PRINT / f"Chut-v31-XIAO-{project}-A1-mini.3mf",
                          (f"{label}-back", f"{label}-front"), args.directory)
