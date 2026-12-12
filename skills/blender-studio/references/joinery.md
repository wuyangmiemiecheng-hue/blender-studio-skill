# Build editable millwork from millimeter dimensions

> Fit out a 3.6 m wall around a 2.4 m clear window opening. Leave 600 mm on each side for full-height bookcases. Give the base cabinet four equal doors with 3 mm reveals around the perimeter and between doors. Align the countertop with the sill and add a continuous upward-opening channel above the window.

Run [joinery.py](../scripts/joinery.py) from the skill root with the sample [window-seat.json](../assets/window-seat.json). All lengths are in millimeters, with coordinates in X, Y, Z order. Choose a new output directory.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/joinery.py -- --config assets/window-seat.json --out ./wall-v01 --preview
blender -b --factory-startup --disable-autoexec ./wall-v01/assembly.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./wall-v01/check.json
```

Expand the Joinery collection in `assembly.blend`. In the example, six Empty objects let you move each assembly as a unit. Each child mesh remains independently editable, and the bevels remain live modifiers. The `parts.json` file records the input and each part's nominal dimensions, parent origin, rotation, local minimum corner, and actual object name. The `--preview` option renders an axonometric view in Cycles.

## Configure the assembly

The top-level `components` array contains one entry per assembly. Each has a unique `id`, a type in `kind`, and a world position in `at`. The optional `yaw` angle rotates the assembly about its local origin in degrees, counterclockwise when viewed from +Z. Local X runs right, Y runs front to back, and Z runs up. Most components use the lower front-left corner as their origin. The `size` array lists width, depth, and height. Use `finish` to assign a schematic color from `lime`, `oak`, `stone`, `shadow`, or `sage`.

| `kind` | Parameters | Construction |
| --- | --- | --- |
| `wall` | `size`, optional `opening = [left offset, sill height, opening width, opening height]` | One rectangular opening with separate wall solids at the sides, head, and sill. Set sill height to 0 for a doorway. Divide walls with multiple openings into sections at solid piers. |
| `cabinet` | `size`, defaults of `bays = 1`, `shelves = 0`, `panel = 18`, `doors = false`, `gap = 3` | Equal-width bays with the same number of intermediate shelves in each. Overall depth includes the back and optional doors. The sides, back, dividers, top, bottom, shelves, and doors share one thickness. |
| `panel` | `size` | A single countertop, shim, edge trim, or filler panel. |
| `channel` | `length`, `clearance = [clear width, clear height]`, `rim`, `base` | Place the origin at the left end of the line where the underside of the base meets the wall face. The channel projects toward −Y. The wall forms its inner face. The base and outer lip are separate pieces. Subtract the clear height and base thickness from the top of the lip to find the origin's Z coordinate. |

## Verify the dimensions

- **Wall and countertop.** The wall is 2800 mm high. The opening starts at 900 mm and rises 1550 mm to a head elevation of 2450 mm. A 40 mm countertop sits on a base cabinet 860 mm high. The bookcases are 365 mm deep, the base cabinet 520 mm, and the countertop 550 mm, leaving a 30 mm front overhang.
- **Doors and bays.** Four doors require five reveals. Each door measures (2400 − 5 × 3) ÷ 4 = 596.25 mm wide. The cabinet has five vertical panels, each 18 mm thick, giving a clear bay width of (2400 − 5 × 18) ÷ 4 = 577.5 mm. Calculate door widths and interior clearances separately.
- **Channel.** The channel runs 2400 mm, with a clear width of 100 mm and a clear height of 80 mm. Both the 20 mm lip and the 20 mm base contribute to the outer profile. Overall projection is 120 mm, overall height is 100 mm, and the underside elevation is 2540 mm. The base spans the full projection. The lip starts at the top of the base, so the two solids share no volume.
- **Revision check.** The example produces 51 meshes. To switch to three doors, change only `bays` on Base to 3 and regenerate in a new directory. Each door now measures 796 mm wide. The wall opening and countertop retain their original widths. If you change the overall opening width, recalculate the flanking bookcases, base cabinet, and countertop. Dimensions across components are independent.

## Add millwork to an existing project

```sh
blender -b --factory-startup --disable-autoexec ./room.blend --python-exit-code 1 -P scripts/joinery.py -- --config ./my-wall.json --out ./room-v02
```

The script adds the components to a copy, converts dimensions using the scene's `scale_length`, and preserves existing cameras and lights. Omit `--preview` in this mode. The script appends new objects each time. Regenerate from the original baseline for each iteration to avoid overlapping assemblies. Parameters live in the JSON file, so edits require another run.

Use the parts list for design development and visualization only. It excludes hardware, deductions for edge banding, machining allowances, structural checks, and installation clearances.
