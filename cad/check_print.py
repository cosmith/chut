"""Validate print meshes and the geometry packed in the A1 mini project."""
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import trimesh
from trimesh.intersections import mesh_plane, plane_lines

PRINT = Path(__file__).resolve().parent.parent / "print"
KEY = "4_key"
TEST = "T5_button_fit_check"


def check_mesh(name, mesh):
    if not mesh.is_volume:
        raise ValueError(f"{name} must be a closed, consistently wound solid")
    if name == KEY:
        if mesh.body_count != 1:
            raise ValueError("The key must be one piece")
        # Sample the centre and each arm of the MX cross. The two surfaces
        # along each vertical line must be the socket ceiling and dished top.
        for x, y in [(0, 0), (1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8)]:
            section = mesh_plane(mesh, [0, 1, 0], [0, y, 0])
            hits, _ = plane_lines([x, 0, 0], [1, 0, 0], section.transpose(1, 0, 2))
            z = np.unique(hits[:, 2].round(4))
            if len(z) != 2 or z[0] < 3 or z[1] - z[0] < 3:
                raise ValueError(f"Expected at least 3 mm each of socket depth and roof at ({x}, {y}), got Z={z}")
    elif name == TEST:
        halves = sorted(mesh.split(only_watertight=False, repair=False), key=lambda h: h.bounds[0, 1])
        if len(halves) != 2 or not all(h.is_volume for h in halves):
            raise ValueError("The button test must have two separate solid halves, without ties")
        if halves[1].bounds[0, 1] - halves[0].bounds[1, 1] <= 8:
            raise ValueError("Leave room for two independent 4 mm brims")


def check_project(project_path=PRINT / "Chut-v30-A1-mini.3mf", names=(TEST, KEY), directory=PRINT):
    # Bambu Studio recentres each STL in its own object file.
    with ZipFile(project_path) as project:
        for i, name in enumerate(names, 1):
            root = ET.fromstring(project.read(f"3D/Objects/object_{i}.model"))
            vertices = [[float(v.attrib[k]) for k in ("x", "y", "z")]
                        for v in root.iterfind(".//{*}vertex")]
            faces = [[int(f.attrib[k]) for k in ("v1", "v2", "v3")]
                     for f in root.iterfind(".//{*}triangle")]
            packed = trimesh.Trimesh(vertices, faces, process=False)
            stl = trimesh.load(directory / f"{name}.stl")
            if packed.triangles.shape != stl.triangles.shape or not np.allclose(
                    packed.triangles - packed.bounds[0], stl.triangles - stl.bounds[0],
                    rtol=0, atol=1e-4):
                raise ValueError(f"A1 mini project differs from {name}.stl")


if __name__ == "__main__":
    files = sorted(PRINT.glob("*.stl"))
    for path in files:
        check_mesh(path.stem, trimesh.load(path))
    check_project()
    print(f"Checked {len(files)} STLs and the A1 mini button project")
