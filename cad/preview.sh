#!/usr/bin/env bash
# Fast iteration: rebuild the CAD, render low-res previews of every shot, and
# save a contact sheet to cad/renders/history/ as the next numbered version.
# Usage: cad/preview.sh <short-label>     e.g. cad/preview.sh round-stick
set -euo pipefail
cd "$(dirname "$0")/.."
label="${1:-iteration}"
python3 cad/build_models.py
blender -b --python cad/render.py -- preview > /tmp/preview_render.log 2>&1 || { tail -20 /tmp/preview_render.log; exit 1; }
python3 - "$label" <<'PY'
import glob, re, sys
from pathlib import Path
from PIL import Image
order = ["stick_variants", "stick_hero", "walkie_hero", "pair", "stick_grille", "walkie_grille"]
ims = [Image.open(f"cad/renders/{n}_preview.png") for n in order if Path(f"cad/renders/{n}_preview.png").exists()]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 3, h * ((len(ims) + 2) // 3)), (255, 255, 255))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 3) * w, (i // 3) * h))
hist = Path("cad/renders/history")
hist.mkdir(parents=True, exist_ok=True)
nums = [int(m.group(1)) for p in hist.glob("v*_*.png") if (m := re.match(r"v(\d+)_", p.name))]
out = hist / f"v{max(nums, default=0) + 1}_{sys.argv[1]}.png"
sheet.save(out)
print("saved", out)
PY
