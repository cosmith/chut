# CAD and renders

Concept CAD of the stick, with preview renders in a Teenage Engineering-inspired style: dark grey case, purple keycap, small lowercase labels. The walkie-talkie and the other stick variants were dropped after v10. They remain in `renders/history/` and in git.

## Current design (v19)

| | |
|---|---|
| Body | Round tube, 24 mm across, 118 mm long. Fully round, so it works in any orientation: thumb on the key, or turned round for the index finger. |
| Top end | 2 mm chamfer at 45°. The grille is cut straight into the housing as diagonal 45° slits. The mic is on top, so it faces the mouth whichever way the stick is held. |
| Key | Custom low keycap, 14 mm wide × 24 mm long, with a short tapered top and a shallow dish, standing 2.5 mm proud. One full-size MX switch. The cutout has rounded corners. |
| LED | Above the key, between it and the grille, so the fingers don't cover it |
| Cable | Captive. The USB-C plug sits inside, and only the cable leaves through a strain-relief boot at the bottom. |
| Shell | Two halves split front and back, closed with M2 screws on the back |
| Overall | 24 × 27 × 127 mm, including the key and the cable boot |

**Key geometry:**
- **Plate depth:** the key's top is 14.7 mm above the plate. The plate top sits 0.2 mm behind the tube's axis, so the key stands 2.5 mm proud (v27, after the button fit check; it was 3.5 mm).
- **Minimum width:** 13 mm, because the cap has to swallow the top of the switch housing (about 11 × 11 mm) when pressed.
- **Plate size:** 18 mm whatever the cutout size.

**Why 24 mm:** it's the narrowest round tube that fits a full-size MX switch.

## Status

This is the exterior only. Still to come once the real parts are measured:
- the board pocket
- the mic gasket and foam pocket behind the grille
- the screw bosses
- the cable clamp
- the narrowed switch plate

The key is a custom part to be 3D printed, with an MX stem socket underneath (not modelled yet).

## Files

| File | What it is |
|---|---|
| `build_models.py` | Parametric model in [build123d](https://github.com/gumyr/build123d). Writes `out/stick.step` and one STL per part. |
| `render.py` | Blender (Cycles) scene: materials, labels, lighting, cameras |
| `preview.sh <label>` | Rebuilds the model, renders low-res previews, and saves a contact sheet as the next version in `renders/history/` |
| `render_all.sh <label>` | Full-quality renders, denoised and archived |
| `render_readme.py` | The images in the main README, written to `docs/images/`. Run it with `blender -b --python cad/render_readme.py`, and add `-- preview` for quick low-resolution versions. |
| `renders/history/` | One contact sheet per design iteration |

Requirements: `pip install build123d`, Blender 4.0 or later, and `opencv-python-headless` for denoising the full-quality renders.
