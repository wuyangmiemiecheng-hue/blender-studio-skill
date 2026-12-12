# Build an editable camera move from waypoints

Choose where the camera should travel and where it should look at each waypoint. Enter the world coordinates in a copy of [camera-path.json](../assets/camera-path.json). In a separate background process, [camera_path.py](../scripts/camera_path.py) creates a camera and tracking target and logs each frame. The sample shot for [Afternoon Alcove](demo.md) uses a 24 mm lens. Over 8 seconds, the camera trucks right while gradually panning left.

## Try the shot in a furnished room

Run these commands from the skill root. They build the demo room, add a camera move to a copy of the scene, reopen the copy for inspection, and plot the results. To use an existing project, skip the first command and replace `./room/studio.blend` in the second command with your file. Choose output directories that do not already exist.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./room
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./take-01
blender -b --factory-startup --disable-autoexec ./take-01/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./take-01/check.json --motion --moving 1:192 --allow-hold 176:192 --max-step-m 0.03 --max-turn-deg 0.3 --clearance-m 0.05 --subject Paper --min-visible 0.5
python scripts/plot_report.py ./take-01/camera-path.json --svg ./take-01/chart.svg
```

The third command uses the `Paper` object, frame ranges, and thresholds for this shot. Adapt them to your scene using the [shot inspection guide](quality.md).

The fourth command runs the [path and speed plotter](../scripts/plot_report.py) with your system Python. On the left, the camera and target share a coordinate system. On the right, the charts show linear and angular speeds, calculated by multiplying each frame's displacement and rotation by the frame rate. The default scale is 1 meter per Blender unit. For other scales, pass the actual value with `--metres-per-unit`. Where camera positions overlap in plan view, look up the 3D coordinates by frame number in the JSON file. The SVG captures the data at the time of generation.

To generate only the camera and tracking target, omit the input project. The resulting scene has no furniture or lights.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./rig-01
```

## Design your own shot

| Parameter | How to set it |
| --- | --- |
| `fps` and `end_frame` | Playback starts at frame 1. Use an integer frame rate of 1–240 and an integer end frame of 2–100000. In the example, 192 frames ÷ 24 fps = 8 seconds. |
| `resolution` and `lens_mm` | Set each dimension to 4–65536 pixels. The output uses square pixels at 100% scale. Choose a fixed focal length of 1–5000 mm. The camera uses Blender's default sensor and automatic sensor fit. For portrait delivery, try `[720, 1280]` and recheck the framing. |
| `waypoints` | Specify at least two points, each with `frame`, `eye`, and `look_at`. Frame numbers must be strictly increasing integers within the playback range. Enter world X, Y, Z coordinates in the project's internal units. The example uses 1 meter per unit. |
| Starts, stops, and intermediate holds | The camera holds its pose before the first waypoint and after the last. For a 10-frame pause, duplicate the complete F85 pose and insert it at F95. For a pan in place, repeat only `eye` and change `look_at`. |

The sample shot starts at F1, passes through the center at F85, arrives at F175, and holds on F176–192. For an orbit around a single piece of furniture, set every `look_at` to its center. When changing the duration, retime the waypoints as well. Increasing only the end frame extends the final hold.

## Edit and verify the shot

The new camera is selected when you reopen the copy. Follow the timeline markers `Path F1`, `Path F85`, and `Path F175`. The original alcove markers `Niche` and `Settle` remain in the scene. `Settle` falls outside the new playback range.

- **Edit the rig.** Open `camera-path.blend` and find the `Studio - Camera path` collection. Select `Path - Camera` to change the camera position or `Path - Look at` to redirect its view. A Track To constraint aims the camera at the target. Edit both sets of location channels in the Graph Editor. Each waypoint has a set of Bézier keys with matching slopes on the left and right handles. Speed may drop to zero at reversals or repeated positions. Recheck both handles after moving a key.
- **Check the measurements.** The file `camera-path.json` records the input, the actual object names, and Blender's evaluated camera and target positions for every frame. It also records the viewing direction `forward`, displacement since the previous frame `step`, speed per second `speed`, and change in orientation `turn_deg`. The sample travels about 3.605 m at a peak speed of about 0.694 m/s. In `check.json` from the reopened project, `motion.summary.cuts` should be empty and `pose_hold_to` should list only F176–192. After manual edits, save a new version and rerun the checks with a new report filename.
- **Review changes to the copy.** The script reads only the version saved on disk. It retains the original cameras and timeline markers but removes existing camera bindings from markers in the active scene. See `summary.unbound_markers`. The copy uses the new frame dimensions, playback range, frame rate, and output prefix `//frames/path_`. It resets time remapping and disables the preview range, render region, Video Sequencer output, and compositor output. Check the relevant nodes and output paths before restoring any original postproduction effects. Keep all external assets available.
- **Review the move in context.** Smooth interpolation produces speeds that vary with waypoint spacing and timing. Curves can overshoot the span between two points. The script checks the viewing direction at integer frames and reports an error if the camera coincides with its target or looks almost straight up or down. It provides no automatic collision avoidance or guarantee of stable orientation between frames. At a minimum, inspect the start, turns, end, and any close passes by furniture. Frame-by-frame evaluation can be slow in scenes with simulations.
