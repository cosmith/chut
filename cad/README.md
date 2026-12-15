# CAD and renders

Concept CAD of the stick, with preview renders in a Teenage Engineering-inspired style: dark grey case, purple keycap, small lowercase labels. The walkie-talkie and the other stick variants were dropped after v10. They remain in `renders/history/` and in git.

## XIAO closer to the key (v33)

Run `python3 cad/export_wired.py cad/out/v33 --v33 --check-projects` to verify the [v33 prints](../print/README.md#xiao-closer-to-the-key-v33). The model uses `build_stick(anker=True, xiao_shift=3.0)`. The board edge is 25 mm from the key centre. The screws and key stay in their v32 positions. The board supports, pad relief and plug stop follow the board. The exporter checks both 2 × 2.5 mm wire paths past the post.

## Braided Anker cable (v32)

Regenerate and verify the [two v32 projects](../print/README.md#braided-anker-cable-v32) with `python3 cad/export_wired.py cad/out/anker --anker --check-projects`. The two projects contain the same 60 mm cable section. The full body is 119 mm long. The extra millimetre at the cable end moves both screw centres to 56 and 105 mm from that end and preserves the v31 wiring distances.

`build_stick(anker=True)` uses the photo estimate of 46 mm from the far PCB edge to the braid. The plug clearance check uses an 11 × 8 × 20 mm housing and 4.6 mm braid. The 5.4 mm cable slot has a 0.8 mm chamfer at the outer edge. The exporter checks both halves for free travel at 0.4 mm and contact at 0.6 mm when moving the reference plug toward the exit with the board fixed.

## Wired XIAO variant (v31)

Use `python3 cad/export_wired.py cad/out/wired --check-projects` to regenerate the four upright meshes and compare them with the [A1 mini projects](../print/README.md#wired-xiao-and-molded-usb-c-collar-v31). The exporter checks the board, solder and plug envelopes, screw alignment and mesh integrity. Omit `--check-projects` when iterating on a new design.

`build_stick(wired=True)` keeps the 118 mm body and key geometry. It moves the lower screw from 52 to 55 mm, moves the rails inboard of the pads and replaces the two lid clips with a stop above the USB receptacle. The molded collar passes through an 8 mm slot. The 60 mm test is a cut of this same assembly. The original exporter still generates the earlier shell and separate boot.

## Base design (v29)

| | |
|---|---|
| Body | Round tube, 24 mm across, 118 mm long. Fully round, so it works in any orientation: thumb on the key, or turned round for the index finger. |
| Top end | 2 mm chamfer at 45°. The grille is cut straight into the housing as diagonal 45° slits. The mic is on top, so it faces the mouth whichever way the stick is held. |
| Key | Custom low keycap, 14 mm wide × 24 mm long, with a short tapered top and a shallow dish, standing 2.5 mm proud. One full-size MX switch. The cutout has rounded corners. |
| LED | Above the key, between it and the grille, so the fingers don't cover it |
| Cable | Captive. The USB-C plug sits inside, and only the cable leaves through a strain-relief boot at the bottom. |
| Shell | Two halves split front and back, snap together with optional M2 × 14 mm screws on the back |
| Overall | 24 × 27 × 127 mm, including the key and the cable boot |

**Key geometry:**
- **Plate depth:** the key's top is 14.7 mm above the plate. The plate top sits 0.2 mm behind the tube's axis, so the key stands 2.5 mm proud (v27, after the button fit check; it was 3.5 mm).
- **Minimum width:** 13 mm, because the cap has to swallow the top of the switch housing (about 11 × 11 mm) when pressed.
- **Plate size:** 18 mm whatever the cutout size.

**Why 24 mm:** it's the narrowest round tube that fits a full-size MX switch.

## Status

The assembly includes the hollow key, MX switch, board rails, microphone pocket, split boot and optional fasteners. The print exporter uses the assembly key directly. Validate the switch and socket with the [button fit test](../print/README.md#button-fit-on-the-a1-mini) before printing the whole shell.

## Files

| File | What it is |
|---|---|
| `build_models.py` | Parametric model in [build123d](https://github.com/gumyr/build123d). Writes `out/stick.step` and one STL per part. |
| `render.py` | Blender (Cycles) scene: materials, labels, lighting, cameras |
| `preview.sh <label>` | Rebuilds the model, renders low-res previews, and saves a contact sheet as the next version in `renders/history/` |
| `render_all.sh <label>` | Full-quality renders, denoised and archived |
| `render_readme.py` | The images in the main README, written to `docs/images/`. Run it with `blender -b --python cad/render_readme.py`, and add `-- preview` for quick low-resolution versions. |
| `renders/history/` | One contact sheet per design iteration |

Requirements: `pip install build123d==0.14.0 trimesh`, Blender 4.0 or later, and `opencv-python-headless` for denoising the full-quality renders.
