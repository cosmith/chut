# CAD and renders

Concept CAD of the stick, with preview renders in a Teenage Engineering-inspired style: dark grey case, purple keycap, small lowercase labels. The walkie-talkie and the other stick variants were dropped after v10. They remain in `renders/history/` and in git.

## Current design (v12)

| | |
|---|---|
| Body | Round tube, 24 mm across, 118 mm long. Fully round, so it works in any orientation: thumb on the key, or turned round for the index finger. |
| Grille | Flat top end with a 1.4 mm bezel around a recessed plate with slits. The mic is on top, so the grille faces the mouth whichever way the stick is held. |
| Key | Square 1u keycap (about 18 × 18 mm) on one full-size MX switch, standing 3 mm proud of the tube |
| LED | Above the key, between it and the grille, so the fingers don't cover it |
| Cable | Captive. The USB-C plug sits inside, and only the cable leaves through a strain-relief boot at the bottom. |
| Shell | Two halves split front and back, closed with M2 screws on the back |
| Overall | 24 × 27 × 127 mm, including the key and the cable boot |

**Key geometry:**
- **Plate depth:** an MX switch with its stem and the cap's top stands about 11.5 mm above the plate. So the plate sits 3.5 mm in front of the tube's axis, and the cap top ends up 3 mm proud.
- **Skirt:** the keycap reaches down to 1.5 mm above the plate, so it reads as seated in its well.
- **Travel:** the plate is meant to be a narrow frame around the switch, so the skirt has room to travel the full 4 mm.

**Why 24 mm:** it's the narrowest round tube that fits a full-size MX switch.

## Status

This is the exterior only. Still to come once the real parts are measured:
- the board pocket
- the mic gasket and foam pocket behind the grille
- the screw bosses
- the cable clamp
- the narrowed switch plate

The keycap is a placeholder shape for a bought 1u keycap.

## Files

| File | What it is |
|---|---|
| `build_models.py` | Parametric model in [build123d](https://github.com/gumyr/build123d). Writes `out/stick.step` and one STL per part. |
| `render.py` | Blender (Cycles) scene: materials, labels, lighting, cameras |
| `preview.sh <label>` | Rebuilds the model, renders low-res previews, and saves a contact sheet as the next version in `renders/history/` |
| `render_all.sh <label>` | Full-quality renders, denoised and archived |
| `renders/history/` | One contact sheet per design iteration |

Requirements: `pip install build123d`, Blender 4.0 or later, and `opencv-python-headless` for denoising the full-quality renders.
