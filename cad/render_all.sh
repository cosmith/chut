#!/usr/bin/env bash
# Render every shot at full quality, denoise, and archive the run.
# Usage: cad/render_all.sh <short-label>    e.g. cad/render_all.sh round-key-walkie
set -euo pipefail
cd "$(dirname "$0")/.."
label="${1:-run}"
blender -b --python cad/render.py
python3 - <<'PY'
import cv2, glob
for f in glob.glob("cad/renders/*.png"):
    if f.endswith("_preview.png"):
        continue
    im = cv2.imread(f)
    cv2.imwrite(f, cv2.fastNlMeansDenoisingColored(im, None, 3, 3, 5, 15))
PY
dest="cad/renders/history/$(date +%Y-%m-%d_%H%M)_${label}"
mkdir -p "$dest"
cp cad/renders/*.png "$dest"/ 2>/dev/null || true
rm -f "$dest"/*_preview.png
echo "archived to $dest"
