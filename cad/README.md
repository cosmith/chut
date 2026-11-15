# CAD and renders

Concept CAD for the two shortlisted shapes, with studio renders in a Teenage Engineering-inspired style: dark grey case, purple keycap, small lowercase labels.

Both devices have **one** switch. The mic sits on the top end, so the device works whichever way you hold it: thumb on the key, or flipped round to press with the index finger.

| | Stick | Walkie-talkie |
|---|---|---|
| Body | Round tube, 24 mm across, 118 mm long | Rounded slab, 104 × 60 × 22 mm |
| On the desk | A slight flat on the back keeps it from rolling | Lies flat |
| Grille | Centre of the flat top end: one hole plus rings of 6 and 12 | Top edge, 9 × 3 holes |
| Key | Low-profile 1.5u keycap on the front | Low-profile round keycap (18 mm) on the left edge |
| Overall, including key and cable boot | 24 × 28 × 127 mm | 65 × 22 × 113 mm |

## Shared features

- **Switch:** a full-size MX switch on a 1.5 mm plate with the standard 14 × 14 mm cutout.
- **Key:** a 5 mm-tall low-profile keycap. The plate is sunk so the cap rests about flush with the body and stands 5 mm proud of it. On a press it travels 4 mm down into the well.
- **Cable:** captive. The USB-C plug sits inside the housing, and only the cable leaves through a strain-relief boot at the bottom.
- **Shell:** two halves split front and back, closed with M2 screws on the back.
- **LED:** a window for the board's light.

**Why 24 mm for the stick:** it's the narrowest round tube that fits a full-size MX switch. A low-profile switch would allow about 20–22 mm, where the controller board becomes the limit.

## Status

This is the exterior only. Still to come once the real parts are measured:
- the board pocket
- the mic gasket and foam pocket behind the grille
- the screw bosses
- the cable clamp

The keycaps are placeholder shapes for bought low-profile MX keycaps.

## Files

| File | What it is |
|---|---|
| `build_models.py` | Parametric model in [build123d](https://github.com/gumyr/build123d). Writes `out/stick.step`, `out/walkie.step` and one STL per part. |
| `render.py` | Blender (Cycles) scene: materials, labels, lighting, cameras. Writes PNGs to `renders/`. |
| `renders/` | Final images |

## Rebuilding

```sh
pip install build123d
python3 cad/build_models.py
blender -b --python cad/render.py              # full quality
blender -b --python cad/render.py -- preview   # quick low-res check
```

Blender 4.0 or later. This Blender build has no built-in denoiser, so the final images were cleaned up with OpenCV's non-local-means filter afterwards.
