# Detect unintended holds, jumps, collisions, occlusion, and flashes

Identify the frames that require continuous motion, the subject mesh, and the maximum distance the camera may travel in a single frame. Enable only the checks relevant to the shot. Without these options, the [standard reports](delivery.md#video) still list possible camera holds and repeated video frames for review. Run the commands from `skills/blender-studio`. The inspection script opens saved projects read-only. Choose unused names for output directories and report files.

## Start with a known shot

These commands create an editable [Afternoon Alcove](demo.md) scene, inspect all 312 frames, and decode the video included in the repository. The standalone skill omits the `examples` folder. If you installed only the skill, substitute your own video and delivery specifications in the last command.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./qa-alcove
blender -b --factory-startup --disable-autoexec ./qa-alcove/studio.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./qa-alcove/shot.json --motion --moving 1:312 --max-step-m 0.05 --max-turn-deg 2 --clearance-m 0.05 --subject "Paper" --min-visible 0.25
python scripts/video_check.py ../../examples/studio-arc.mp4 --size 768x432 --fps 24 --frames 312 --silent --moving 1:312 --flash-threshold 24 --json ./qa-alcove/video.json
```

In a test on Windows with Blender 5.2.4, peak travel was approximately 0.0173 m per frame, peak rotation was approximately 0.1725° per frame, and the lowest estimated visible fraction of the paper mesh was about 75%. The thresholds above leave some margin for this shot. Set new thresholds for each shot based on camera speed, framing, and frame rate. For a maximum speed of 1.2 m/s at 24 fps, a useful starting limit is 1.2 ÷ 24 = 0.05 m per step.

**Why only three-quarters of the paper is visible.** In the [8-second alcove shot](camera-path.md), `Paper` is the paper surface of the framed artwork. Check `blocked_by`. Many rays hit the sun and linework on the paper first. The objects named `Ocher sun` and `Contour` have physical thickness. To determine whether furniture obscures the artwork, check the names of the objects blocking the rays and inspect a rendered frame.

## Set frame ranges

- Scene checks use Blender frame numbers. The first decoded video frame defaults to 1. If it corresponds to F101 in the project, pass `--first-frame 101`. This mapping requires one video frame per scene frame. The original `adjacent_exact_repeats_to_zero_based` field and contact sheet indices still start at 0.
- `--moving A:B` tests steps from A→A+1 through B−1→B. Specify multiple ranges to skip cuts. For scene checks, the camera center must translate by at least 0.000001 m per step. Omit this option for a pure pan, a zoom, or a locked-off shot. For video checks, each pair of consecutive decoded frames must differ by at least one pixel. The scene check measures camera motion. The video check measures image changes.
- `--allow-hold A:B` exempts holds or repeated frames when the step ends on a frame from A through B, inclusive. Use it with `--moving` and repeat it as needed. It permits a hold without requiring one. Jump, collision, occlusion, and flash checks remain active. All specified ranges must lie within the file's frame range.
- The [reconstructed arc shot](arc-replay.md) settles at F363. The commands below allow 27 stationary intervals starting with F363→364. To reproduce a failed check, run the inspection again with a new report filename and omit `--allow-hold 364:390`.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/arc_replay.py -- --out ./qa-arc
blender -b --factory-startup --disable-autoexec ./qa-arc/arc-replay.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./qa-arc/shot.json --motion --moving 1:390 --allow-hold 364:390 --max-step-m 0.05 --max-turn-deg 2
```

## Interpret reports and verify the shot

When an enabled check detects a problem, the script writes JSON before returning a nonzero exit code. In Blender commands, keep `--python-exit-code 1` before `-P`. Invalid arguments, file access errors, and decoding failures may prevent report creation. Both scripts require `scene_qa.py` in the same directory.

| Check | Report fields and interpretation |
| --- | --- |
| Camera motion | In `motion.qa.findings`, `translation_hold` marks a pause in camera translation. `step_jump` and `turn_jump` flag a step distance or rotation above its respective limit. Jump checks cover the entire shot and skip the transition between different active cameras. Review intentional hard cuts made with a single camera in separate segments. |
| Camera clearance and geometry | `--clearance-m` checks the distance from the camera center to evaluated mesh surfaces at each frame. `low_clearance` flags insufficient clearance. The script casts a ray along the segment between consecutive camera positions using the scene at the arrival frame. `path_crossing` identifies the first object hit and the world coordinates of the intersection. Distances use the scene's unit scale to convert to meters. |
| Subject visibility | Repeat `--subject` for individual meshes, using exact object names. `--min-visible` applies to each subject on each frame and defaults to 0.5. For a perspective camera, the script casts a 9 × 9 grid of rays across the projected bounding box. The denominator counts samples that hit the isolated subject. The numerator counts samples inside the frame and clipping range that hit the subject first. See `ratio` and `blocked_by` under `motion.frames[].visibility`. A ratio below the threshold triggers `subject_visibility`. If the bounds intersect or fall behind the near clip plane, or no samples hit the subject, the script reports a ratio of 0 and gives a reason. |
| Encoded video | `qa.unexpected_repeats_to` lists the second frame of each unexpected pair of identical frames. Compression noise can make a visually static shot differ at the pixel level. `qa.flash_candidates` lists each suspect frame and the mean gray levels of the previous, current, and following frames. The script downsamples to 32 × 18 in 8-bit grayscale. A flash requires a reversal in brightness with both changes at least as large as `--flash-threshold`. The check spans the video except the first and last frames, which lack neighbors on both sides. Intentional flashes and fast cuts can trigger a flag. Local flicker or exposure changes lasting several frames may go undetected. |

**Limits of geometric checks.** The evaluated geometry in the active view layer may differ from what appears in the final render. Glass may block rays. Check thin lines, open frames, instances, transparent materials, reflected subjects, and depth of field in rendered images. Clearance checks cover only the camera center. They cannot establish clearance for the corners of the near clip plane or a person's body, detect every point inside a solid, or account for the exact path between frames and fast-moving obstacles. For large scenes, test a shorter range in a copy first. Even after a pass, play back the turns, tightest clearances, and changes in occlusion.

## Compare speeds before and after a revision

Complete the [8-second demonstration](camera-path.md) to generate `room/studio.blend` and `take-01/check.json`. Copy [camera-path.json](../assets/camera-path.json) to `pause.json`. Duplicate the entire F85 entry and insert the duplicate between F85 and F175. Change only the new entry's `frame` value to 95. The identical camera and target positions create 10 stationary intervals.

```sh
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config ./pause.json --out ./pause
blender -b --factory-startup --disable-autoexec ./pause/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./pause/check.json --moving 1:192 --allow-hold 176:192
```

The second command should return exit code 1. Confirm that the report flags `translation_hold` on F86–95. Then compare the reports.

```sh
python scripts/plot_report.py ./take-01/check.json --before ./pause/check.json --svg ./revision.svg
```

The [plotting script](../scripts/plot_report.py) reads measured step lengths, unit scales, frame rates, and unexpected holds from the two reopened scene reports. Both shots must use the same frame range, frame rate, motion ranges, and permitted holds. If the active camera changes, split the shots before comparing them. Orange shows the earlier version and green shows the revision. The legend counts only unapproved stationary intervals. Refer to the original reports for jumps and occlusion.

## Run the passing and failing test cases

From the repository root, run `python -B tests/qa_checks.py`. You need Python 3.10+, FFmpeg, FFprobe, and Blender. If Blender is outside your PATH, set `$env:BLENDER = 'D:\Blender\blender.exe'` in the current PowerShell session, substituting the actual executable path. The tests create isolated scenes and lossless video in the system's temporary directory. They verify success and failure exit codes, flagged frame numbers, permitted holds, and the original behavior without optional checks. They leave the current Blender window untouched.
