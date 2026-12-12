# Recreate the 13-second living room arc from Case A

[arc_replay.py](../scripts/arc_replay.py) reconstructs the camera move using parameters from a finished clay render. It creates a three-point Bézier path, the camera, three reference poses, and timeline markers. The file excludes the original walls, furniture, lights, and textures. Rendering the empty scene will produce no interior view. For a furnished practice scene, use the separate [studio_demo.py](../scripts/studio_demo.py) script.

## Run the script

Run the command from the skill root. If Blender is outside your PATH, replace `blender` with the detected executable path. In PowerShell, use `& "full path"` for a path containing spaces. This demo requires a separate background process, factory startup settings, no input project, and an output directory that does not yet exist. Never run it in a live Blender window connected to MCP.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/arc_replay.py -- --out ./arc-take-01
```

| Output | How to read it |
| --- | --- |
| `arc-replay.blend` | The file opens at F144. The `01 - Arc rig` collection contains the editable camera and path. Three arrows in `02 - Original poses (viewport only)` preserve the original viewing directions for comparison after edits. |
| `arc-map.svg` | Open in a browser. In plan view, +Y points up and each grid square measures 1 m across. Green shows the camera path, orange shows viewing directions, and the lower-right plot shows speed by frame. |
| `arc-report.json` | The `summary` section gives total distance, cruising speed, the number of moving intervals, and the largest single step during the hold. The `frames` array records eye position, unit forward vector, focal length, step length, and speed for all 390 frames. |

## Compare the reconstruction with the final shot

The original project and the generated file were reopened separately in Blender 5.2.4 LTS in background mode. The comparison sampled the evaluated world matrix from the dependency graph, focal length, sensor height, horizontal and vertical lens shift, and speed calculated from consecutive positions at every integer frame. In this environment, the maximum absolute difference was 0 for each quantity across all 390 frames. Occlusion and collision checks still require the actual scene geometry.

| Frame | Eye position XYZ (m) | Heading | Speed from the previous frame |
| --- | --- | --- | --- |
| 1 | −3.2962, −6.0034, 1.3053 | −0.14° | Start |
| 144 | −0.0035, −5.9796, 1.2889 | +24.34° | 0.75804 m/s |
| 363 | −1.0705, −10.9384, 1.2707 | +37.74° | 0.02707 m/s |
| 390 | Same as F363 | +37.74° | 0 m/s |

Heading increases from world +Y toward +X. The camera travels continuously for about 8.846 m from the start through F363. Its mean speed over the 69 intervals from F117 to F186 is 0.75803 m/s. It reaches the end at F363, and the displacement between frames is zero starting at F364. The shot uses a 1080 × 1920 portrait frame at 30 fps, a fixed focal length of approximately 35.649 mm, and a vertical sensor height of approximately 25.964 mm.

## Adapt the rig to another room

1. Work in a copy of the destination project. Check for existing camera bindings on timeline markers. Choose File → Append, open the Collection folder in `arc-replay.blend`, and select `01 - Arc rig`. Set `Arc - 13s` as the active camera. Appending a collection leaves behind the source scene's duration, frame rate, frame dimensions, and timeline markers. Restore these separately as needed.
2. Select `Rail - edit in Tab` and press Tab to adjust the start, intermediate point, end, and handles. The path controls position. Separate channels control orientation. After editing the path, check that the target stays in frame, particularly as the camera passes columns or pulls back.
3. Select the camera in the Action Editor or Graph Editor. Five keys under `Travel` control Follow Path progress. Under `View`, ten X rotation keys control tilt and ten Z rotation keys control pan. After changing the arc length, check that the camera still passes through the intended composition at F144 with nonzero speed. If you retime the end of the translation, review the viewing direction and the final hold together.
4. The three arrows, SVG, and JSON capture the original move at generation time. Manual edits do not update them. Save a new version, rerun [inspect_scene.py](../scripts/inspect_scene.py) with `--motion`, and follow the [camera review procedure](camera.md) to inspect keyframes, doorway clearance, and rendered frames. [Case A](motion-cases.md) explains the decision to move the intermediate composition forward to F144.
