# Afternoon Alcove

Use this original scene to test modeling, lighting, camera animation, and preview rendering offline. The [scene generator](../scripts/studio_demo.py) builds the geometry, wood grain, paper pendant, and framed artwork using only Blender’s bundled Python and Cycles. The set covers the camera’s field of view and leaves an opening behind the camera for fill light. Complete the remaining walls and the view outside the window before planning a walkthrough or panorama.

## Run the demo

Run these commands from the directory containing `SKILL.md`. If Blender is missing from PATH, replace the first `blender` in each command with the executable path you verified. In PowerShell, use `& "full path"`. To keep the output in your project, run the commands from your project directory and use the absolute path to the script.

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/studio_demo.py -- --out ./alcove-v01 --preview
blender -b --factory-startup --python-exit-code 1 -P scripts/studio_demo.py -- --out ./alcove-v02 --portrait --clay --preview --seconds 13 --fps 24
```

Each command builds a separate scene. Give `--out` a directory that **does not yet exist** and increment the version number for each run. Use a separate background process. Never paste the script into an open project or run it through MCP. The script exits if a file is already open, the scene has unsaved changes, or the output directory exists.

For a quick check, try this tested two-second portrait shot. It renders 432 × 768 previews at frames 1, 13, and 24 and saves an editable 720 × 1280 project. Compressing the full path into two seconds makes the move fast, with possible slight speed variations near the first and last keyframes. Adjust the curve handles and framing for the intended running time before production.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./alcove-v03 --portrait --clay --preview --seconds 2 --fps 12
```

| Option | Effect |
|---|---|
| `--out` | Saves `studio.blend` in the specified directory. The file opens in the active camera view. Press Spacebar to preview the move or F12 to inspect materials and lighting. |
| `--preview` | After saving the project, renders `start.png`, `middle.png`, and `end.png` at 60% resolution and 16 samples. The saved project retains 100% resolution and 36 samples. |
| `--seconds`, `--fps` | Defaults to 13 seconds at 24 fps. The frame count is `round(seconds * fps)`. The first frame is 1 and the last equals the frame count. At 4 seconds, the camera travels the same path 3.25 times as fast. |
| `--portrait` | Switches from 1280 × 720 landscape at 24 mm to 720 × 1280 portrait at 31 mm. Reduces the lateral travel of the camera target to emphasize the alcove and foreground. |
| `--clay` | Sets the view layer’s material override to `Clay • override` for a clay render. To restore the original materials, clear View Layer Properties → Overrides → Material Override and render a test frame. If Solid mode still looks white, open Viewport Shading and change Color from Single to Material. |
| `--gpu` | Tries to select an available Cycles GPU backend for this process. If none is available, rendering stays on the CPU. If GPU rendering fails, omit the flag and use a new output directory. Check the local device settings when you reopen the project. |

If you only need the opening, middle, and closing frames, stop here. To render the full animation, first check the output directory for any existing sequence you want to keep. This command uses the default landscape settings and writes `frames/arc_0001.png` through `arc_0312.png` alongside the project.

```sh
blender -b --factory-startup ./alcove-v01/studio.blend -a
```

## Adapt the shot

1. **Establish scale.** The `shell()` function uses meters. The alcove has a clear width of 2.80 m, a spring line at 1.38 m, and a crown at 2.78 m. The 16 panels have a face width of 172 mm and a center-to-center spacing of 175 mm, with dark backing behind the joints. If you change the opening width, recalculate the side walls, panel widths, seat, and drawer fronts. Check the minimum gaps on both sides. The wood shader stretches noise in local coordinates, with separate scale settings for horizontal grain on cabinet doors and vertical grain on the back panels.
2. **Check depth and parallax.** The round table is closest to the camera, the bench and paper pendant occupy the middle ground, and the framed print stays fixed in the background. Hide collection `04` to compare parallax, then show it again to check whether the tabletop obscures the drawer fronts. The clay override removes emission from the paper shade. The Sun and Area lights by the window remain active, so you can still judge silhouettes and shadows.
3. **Control position and aim separately.** The `shot()` function centers the path at `(0, 1.22)` in plan. The angle sweeps from −25° to +26°, the radius decreases from 4.29 m to 3.77 m, and the camera height drops from 1.39 m to 1.155 m. In landscape orientation, the target’s X coordinate moves from −0.48 m to +0.36 m. The camera travels right along the arc while panning left to keep the subject in frame. The focal length stays fixed.
4. **Refine the timing.** For normalized time `u`, the script uses `s = u − 0.48 sin(2πu)/(2π)` to advance both position and aim. By default, Blender interpolates between 17 editable sets of location and Euler rotation keyframes using Bézier curves. Select `Arc • camera` and edit its keys in the Graph Editor. The script computes the target point internally, so there is no separate tracking object to adjust.

| Default marker and frame | What to check | First adjustment |
|---|---|---|
| Reveal · 1 | The vase and foliage lead the eye into the shot. The full pendant is visible in landscape. | If the pendant clips the edge, adjust the opening camera angle before changing focal length. |
| Niche · 157 | Leave space above the arch. The tabletop passes through the lower part of the frame. | Check camera height and tilt. Leave the model at its original elevation. |
| Settle · 312 | The oblique view shows the depth of the back panels and reveals the shelving in landscape. | If the pendant just touches the arch in projection, adjust the final camera position and aim. |

Sampling all 312 frames of the landscape shot in Blender 5.2.4 gave approximately 3.63 m of camera travel and 36.6° of pan. Compare these values with the size of your space and the duration of your shot. Three stills are enough to assess framing. Play through the intervening frames to judge continuity.

## Sample revision request

> Create a 13-second landscape shot of Afternoon Alcove. Give me a clay render and a fully shaded version using the same camera move and frame rate. Minimize obstruction from the tabletop midway through the shot. Keep the sense of depth between the vase on the left and the pendant on the right, and keep the focal length fixed. Show both versions side by side at frames 1, 157, and 312. Check the half-second on either side of each reference frame, where available, for unintended pauses. Deliver an editable project, tell me whether you changed the camera position, aim, or furniture placement, and explain how to restore the original materials.
