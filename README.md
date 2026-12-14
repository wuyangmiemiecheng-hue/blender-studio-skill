# Blender Studio

[![Code license: MIT](https://img.shields.io/badge/Code_license-MIT-0F766E)](LICENSE)
[![Blender 5.2.4 LTS tested](https://img.shields.io/badge/Blender-5.2.4_LTS-B74B16?logo=blender&logoColor=white)](#validation)
[![System Python 3.10 or later](https://img.shields.io/badge/Python-3.10%2B-356B95?logo=python&logoColor=white)](#start)
[![Version 1.1.2](https://img.shields.io/badge/Version-v1.1.2-394B61)](https://github.com/wuyangmiemiecheng-hue/blender-studio-skill/tree/v1.1.2)

**Architectural visualization and camera animation for Codex and other AI agents.** Reconstruct interiors from drawings and photographs, match a camera to a reference image, and animate a walkthrough in Blender. The scene stays editable, with separate geometry, materials, cameras, and keyframes. Dimension schedules distinguish measured values from estimates.

[Quick start](#start) · [Millwork](#millwork) · [Camera matching](#match) · [Camera paths](#path) · [Motion review](#revision) · [Living room arc](#arc) · [Residential interiors](#home) · [Licensing](#licensing)

![Afternoon light falls across the wood paneling, built-in bench, and round table in the alcove.](examples/studio.jpg)

**Afternoon Alcove** · [Watch the 13-second shot](examples/studio-arc.mp4?raw=true) · [Compare the clay render](examples/clay.jpg) · [Build the scene from scratch](skills/blender-studio/references/demo.md)

Watch the round table at the bottom of the frame. As the camera tracks right and pans left, the table crosses the foreground from right to left. The framed print stays centered in the alcove. That difference in apparent motion is parallax.

A local Blender script builds the room and furniture, generates the wood grain, and sets up the paper lantern and lighting. The same scene serves as a test for camera matching and the setting for a second shot lasting eight seconds.

## Choose a workflow

| Starting point | First review | Deliverables |
|---|---|---|
| Dimensioned drawings, plans, or PDFs | Measured and estimated dimensions, plus a clay render from the reference viewpoint | [Editable architecture and millwork](skills/blender-studio/references/modeling.md), axonometric views, and detail drawings |
| Reference photo and 3D model | Reprojection errors and an edge overlay | [Matched Blender camera](skills/blender-studio/references/alignment.md), image overlays, and an error report |
| Saved `.blend` file | Opening, intermediate, and final compositions with a speed plot | [Animated camera and tracking target](skills/blender-studio/references/camera-path.md), a project copy, and per-frame measurements |
| Camera animation or MP4 for review | Frames with unplanned holds, jumps, occlusions, or flashes | [Scene and video reports](skills/blender-studio/references/quality.md) with a list of frames to inspect |
| Interactive walkthrough | An eye-level view from the requested room | [A scene set up for Blender Walk Navigation or an offline panorama tour](skills/blender-studio/references/delivery.md#tour) |

A single photograph can establish perspective, but it rarely gives you reliable dimensions at every depth. Start with a feature of known size and trace the perspective lines. Document inferred dimensions separately, flag discrepancies between drawings, and explain any assumptions about hidden surfaces or lighting.

<a id="millwork"></a>
## 01 · Aligning built-in cabinetry with a window sill

> Fit a 2.4 m clear window opening into a 3.6 m wall. Add open shelving on both sides and four equal cabinet doors below the window, with 3 mm reveals throughout. Above the window, run a continuous light cove that opens upward. Use the wall as its inner face.

![Window wall elevation and enlarged section A showing a 2400 mm opening, a 100 mm clear channel, and a 120 mm overall projection.](examples/window-detail.svg)

**Section A** shows how the cove fits together. It needs **100 mm of clear width and 80 mm of clear height**. The 20 mm outer lip and 20 mm base bring the overall projection to 120 mm and the height to 100 mm. The base extends under the lip, which sits on top of it. Modeling the two pieces separately makes the opening direction easy to verify in section.

**The elevation** places a 40 mm countertop on an 860 mm cabinet, flush with the sill at 900 mm. Four doors need five reveals, three between doors and one at each end. Each door is **(2400 − 5 × 3) ÷ 4 = 596.25 mm** wide. Inside the cabinet, five 18 mm vertical panels leave a clear width of 577.5 mm per bay.

<details>
<summary><strong>View the axonometric render and switch to three doors</strong></summary>

![Axonometric render of the wall, flanking bookcases, four-door cabinet, stone countertop, and upward-facing light cove.](examples/joinery.png)

Six assemblies produce 51 individually editable meshes. In the [dimension file](skills/blender-studio/assets/window-seat.json), set `bays` to `3` on the `Base` component and rebuild. Each door is now 796 mm wide. The window opening and countertop stay in place.

The script records nominal dimensions in `parts.json`. Use the schedule for design review. A fabrication cut list also needs to account for edge banding, hardware, and machining allowances.

</details>

[Build the millwork](skills/blender-studio/references/joinery.md) · [Inspect the geometry script](skills/blender-studio/scripts/joinery.py) · [Explore eight modeling case studies](skills/blender-studio/references/modeling-cases.md)

<a id="match"></a>
## 02 · Matching a camera with an unknown focal length

> Match the front view of the alcove. Line up the arch, picture frame, and bench, then check the corner of the book in the foreground. Keep the furniture fixed and adjust only the camera.

For this blind test, we withheld the camera settings from frame 157 of the original shot. We projected 15 known 3D landmarks onto the image and rounded their coordinates to the nearest pixel. We used 12 to solve for camera position, orientation, and focal length. The remaining three served as independent checks.

The sun in the print, the baseboard, and the corner of the book sit at different depths. The book can reveal a perspective error even when the back wall appears to line up.

![Reprojection errors for 12 landmarks used in the camera solve, shown in green, and three held-out landmarks, shown in orange.](examples/calibration.svg)

| Original opening frame vs. reference | Matched camera vs. reference |
|---|---|
| ![Cyan reference edges and orange render edges are visibly offset.](examples/edges-before.png) | ![Most edges overlap in white after camera matching.](examples/edges-matched.png) |
| Reference edge coverage **25.36%** | Reference edge coverage **99.06%** |

Cyan traces the reference, orange traces the render, and white marks overlap. **Edge coverage** is the percentage of reference edge pixels within 2 pixels of a rendered edge. Reversing the comparison helps identify extra edges in the render. After matching, that reverse coverage was **97.79%**.

At 768 × 432 pixels, the solver recovered a focal length of **23.835 mm** for a 24 mm lens. The largest error across the three held-out landmarks was **0.754 px**. This synthetic test used the same geometry for both views. Photographs introduce additional sources of error, including lens distortion, cropping, lens shift, and differences between the model and the built space.

[Reproduce the camera solve](skills/blender-studio/references/alignment.md) · [Inspect the 15 landmarks](skills/blender-studio/assets/calibration.json) · [Generate overlays, edge maps, and difference heatmaps](skills/blender-studio/scripts/compare_views.py)

<a id="path"></a>
## 03 · Connecting three compositions in one eight-second shot

> Open on the vase. As the camera passes the center of the alcove, center the print in the frame. Keep moving right to reveal the bookcase, then hold the final composition long enough to take in the room.

| F1 · Opening | F85 · Passing the alcove | F175 · Final composition |
|---|---|---|
| ![The vase frames the left side of the shot.](examples/take-0001.jpg) | ![The print is centered as the camera passes the alcove.](examples/take-0085.jpg) | ![The final view reveals the bookcase and side wall.](examples/take-0175.jpg) |

The second shot adds a camera and a separate tracking target to a copy of *Afternoon Alcove*. Each waypoint specifies a frame number, a camera position (`eye`), and a target position (`look_at`). Edit the target to change the framing or move the camera to change the path. Both sets of keyframes remain editable in Blender.

![Plan view of the camera path and tracking target beside plots of linear and angular speed over eight seconds.](examples/path-analysis.svg)

In plan view, green traces the camera’s **3.605 m** path. Orange shows the viewing direction and target. The plots on the right separate linear speed from angular speed. At F85, the camera slows to about 0.490 m/s while continuing to move and pan. It reaches the final composition at F175 and holds for the remaining 17 frame intervals.

**To adapt the shot to your scene**, edit the [waypoint file](skills/blender-studio/assets/camera-path.json). Use your scene’s world coordinates, add or remove waypoints, and adjust their timing. The script preserves your original camera in the new project copy. For portrait output, check foreground occlusion and the edges of the frame again.

[Watch the eight-second shot](examples/take-8s.mp4?raw=true) · [Animate an existing scene](skills/blender-studio/references/camera-path.md) · [Inspect the interpolation code](skills/blender-studio/scripts/camera_path.py) · [Plot the motion data](skills/blender-studio/scripts/plot_report.py)

<a id="revision"></a>
## 04 · Finding an unintended pause between keyframes

> All three stills look right, but the camera hesitates as it passes the center of the room. Find the pause and keep the timing of the three approved compositions.

We reproduced the problem by copying the camera and target positions from F85 to F95. The frame count, image dimensions, focal length, and arrival time stayed the same. We reopened both scene files and sampled the camera’s world position at every frame.

![The orange speed curve drops to zero from F86 through F95. The corrected green curve stays above zero until the planned hold at the end.](examples/motion-review.svg)

The orange curve drops to zero for **10 consecutive intervals, from F85 to F95**. The report flags F86–95, the last frame of each interval. At 24 fps, the pause lasts about 0.42 seconds. Removing the duplicate waypoint restores continuous motion, shown in green. Both curves reach zero at the end because the shot calls for a hold on F176–192. With the same inspection settings, the count of unexpected stationary intervals fell from **10 to 0**.

| Check | Method | What to inspect |
|---|---|---|
| Camera motion | Define the moving sections, allowed holds, and maximum displacement and rotation per frame. | Compare movement and rotation on either side of the flagged frame. |
| Clearance and wall crossings | Measure the distance from the camera center to nearby surfaces. Cast a ray along each segment between successive positions. | Locate the first object hit, the intersection coordinates, and the surrounding frames. |
| Subject visibility | Sample a 9 × 9 grid over the projected area of the paper in the picture frame. | Review the list of occluders. In this scene, the sun and linework are separate objects that obscure parts of the paper. |
| Encoded video | Decode the full file and check frame count, timestamps, repeated frames, and single-frame changes in brightness. | Replay the flagged section to distinguish a render fault from a cut or a deliberate flash. |

[Reproduce the pause](skills/blender-studio/references/quality.md) · [Review passing and failing tests](tests/qa_checks.py) · [Check the final render](skills/blender-studio/references/delivery.md)

<a id="arc"></a>
## 05 · A 13-second pullback with a continuous pan

![Opening, intermediate, and final compositions from the living room clay animation.](examples/arc.jpg)

> Shoot a 13-second vertical walkthrough. Keep moving through the middle composition as you pan right. Round the turn in one sweep and finish with a steady view of the display shelves.

In the first cut, the camera pivoted in place from F117 to F186. The revision put the second reference viewpoint directly on the path and moved the matching composition to **F144**. Across all 69 intervals in the original problem area, the camera now travels and pans simultaneously, covering about 1.743 m while turning 11.80° to the right. It settles at F363.

![Plan of the living room camera path with three viewing directions, arrival times, and a speed plot showing the constant-speed section.](examples/arc-map.svg)

The original shot runs **390 frames at 30 fps, 1080 × 1920**. A Follow Path constraint controls camera travel independently of orientation. The replay script reconstructs the camera, editable path, three direction markers, and timeline from the production shot. The reconstruction excludes the original furniture and textures. For a furnished scene you can render immediately, start with [Afternoon Alcove](skills/blender-studio/references/demo.md).

[Rebuild the camera rig](skills/blender-studio/references/arc-replay.md) · [Calculate timing and speed](skills/blender-studio/references/camera.md) · [Study an orbit, a kitchen push-in, and an entrance pan](skills/blender-studio/references/motion-cases.md)

<a id="home"></a>
## 06 · Reconstructing three interiors from four views

| Bedroom desk | Living room window seat | Staircase display niche | Kitchen island |
|---|---|---|---|
| ![Built-in desk beside a narrow bedroom window.](examples/home-1.jpg) | ![Two-person window seat facing the garden.](examples/home-2.jpg) | ![Display niche at the end of the tall cabinets by the stairs.](examples/home-3.jpg) | ![Reverse view across the kitchen island.](examples/home-4.jpg) |

> The desk looks too wide. Adjust it while preserving the relationship between the wall return, curtain, and cabinetry. Use the same kitchen and dining model for both views of the island.

The third and fourth views look across the same kitchen and dining space from opposite directions. The stairs, tall cabinets, and faucet establish how the two views fit together. In the bedroom, the key to the desk width was the geometry of the wall return and curtain pocket. We corrected those before refining the desktop and camera. The three renders below show how each revision affected the composition.

| Initial model | Revised curtain and wall | Narrower desk and revised framing |
|---|---|---|
| ![First render of the bedroom desk.](examples/desk-v1.jpg) | ![Second render with corrected curtain placement and wall geometry.](examples/desk-v2.jpg) | ![Final view with the desktop fitted to the wall return.](examples/home-1.jpg) |

[Inspect the four camera setups, three project briefs, and verification results](skills/blender-studio/references/residence.md)

<details>
<summary><strong>More studies, from countertop details to a two-story walkthrough</strong></summary>

| Continuous walnut trim at the countertop | Vanity and reverse side of the partition |
|---|---|
| ![Walnut trim along the countertop joint.](examples/trim.jpg) | ![Bedroom vanity seen from behind the partition.](examples/vanity.jpg) |
| **Cutaway axonometric of a living room with a mirrored wall** | **Courtyard and entrance of a two-story villa** |
| ![Cutaway showing the living room layout.](examples/living.jpg) | ![Villa entrance viewed from the courtyard.](examples/villa.jpg) |

The [modeling case studies](skills/blender-studio/references/modeling-cases.md) trace a dark seam to possible gaps in the geometry, missing trim, or lighting. They also show how to check side views and reflections. The [walkthrough guide](skills/blender-studio/references/delivery.md#tour) covers Blender Walk Navigation and an offline tour with 16 panoramic viewpoints at 8K and 30 directional links.

</details>

<a id="start"></a>
## Quick start

Send this brief to an agent that can run local commands. If you already have Blender Studio, check the installed version first to avoid duplicate installations.

> Install `skills/blender-studio` from https://github.com/wuyangmiemiecheng-hue/blender-studio-skill. Check my existing skills and Blender installation first. Preserve my open projects and MCP configuration. Build the editable Afternoon Alcove scene and apply the eight-second camera path. Render frames 1, 85, and 175, plot the camera speed, then reopen the project and report the inspection results.

**Already installed?** Start your request with `$blender-studio`. The [sample briefs](skills/blender-studio/references/prompts.md) cover targeted revisions, restoring materials after a clay render, and interactive walkthroughs.

| Task | Local requirements |
|---|---|
| Modeling, camera animation, and scene inspection | Blender and its bundled Python interpreter. The examples use Blender 5.2.4 LTS. |
| Environment checks and SVG plots | System Python 3.10 or later with the standard library |
| Camera matching and image comparison | System Python with NumPy, SciPy, and OpenCV. See the [isolated setup instructions](skills/blender-studio/references/alignment.md). |
| MP4 inspection | System Python, FFmpeg, and ffprobe |
| Control of a running Blender session | A [Blender MCP connection](skills/blender-studio/references/setup.md#mcp). Background jobs can run independently. |

<details>
<summary><strong>Manual installation on Windows, macOS, or Linux</strong></summary>

Download the repository as a ZIP or use one of the command blocks below. Keep the entire `skills/blender-studio` directory together, including `LICENSE`, `SKILL.md`, `agents`, `assets`, `references`, and `scripts`. Check any custom skill directories for an existing copy. The repository’s `examples` and `tests` directories are optional for a standalone installation.

**Windows PowerShell**

```powershell
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
$Skills = Join-Path $HOME '.agents/skills'
$Legacy = Join-Path $HOME '.codex/skills/blender-studio'
if ((Test-Path "$Skills/blender-studio") -or (Test-Path $Legacy)) {
    Write-Output 'Blender Studio is already installed. Check the existing version before proceeding.'
} else {
    New-Item -ItemType Directory -Force -Path $Skills | Out-Null
    Copy-Item -LiteralPath ./blender-studio-skill/skills/blender-studio -Destination $Skills -Recurse
}
```

**macOS and Linux**

```sh
git clone https://github.com/wuyangmiemiecheng-hue/blender-studio-skill.git
if test -e "$HOME/.agents/skills/blender-studio" || test -e "$HOME/.codex/skills/blender-studio"; then
    echo 'Blender Studio is already installed. Check the existing version before proceeding.'
else
    mkdir -p "$HOME/.agents/skills" && cp -R blender-studio-skill/skills/blender-studio "$HOME/.agents/skills/"
fi
```

Reload your skills or start a new session. Other agents can read [SKILL.md](skills/blender-studio/SKILL.md) directly and resolve paths relative to the skill directory.

</details>

<details>
<summary><strong>Run the demo from the command line</strong></summary>

Run these commands from `skills/blender-studio`. Choose new output directories for `room` and `take`. If `blender` is missing from `PATH`, use the full executable path reported by the environment check. In PowerShell, put `&` before a quoted executable path. If you have several Blender installations, pass a trusted path to `doctor.py` with `--blender`.

```sh
python scripts/doctor.py
python scripts/doctor.py --probe
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/studio_demo.py -- --out ./room
blender -b --factory-startup --disable-autoexec ./room/studio.blend --python-exit-code 1 -P scripts/camera_path.py -- --config assets/camera-path.json --out ./take
blender -b --factory-startup --disable-autoexec ./take/camera-path.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./take/check.json --moving 1:192 --allow-hold 176:192 --clearance-m 0.05 --subject Paper --min-visible 0.5
python scripts/plot_report.py ./take/camera-path.json --svg ./take/shot.svg
blender -b --factory-startup --disable-autoexec ./take/camera-path.blend -o "//frames/view_####" -F PNG -f 1,85,175
```

Open `take/camera-path.blend` to edit the new camera and target. Inspect the path in `take/shot.svg` and review the frame numbers and object names in `take/check.json`. After manual changes, save a new version and run the checks again. The reports capture the scene at the time of inspection.

</details>

<a id="validation"></a>
### Version and validation

**v1.1.2** adds the MIT License to the repository and standalone skill package, documents media rights, and identifies third-party licenses. The tools are unchanged from v1.1.1.

Tests on Windows with Blender 5.2.4 LTS covered parametric modeling, camera matching, edge comparison, camera animation after reopening the project, geometry checks, and video decoding.

Both *Afternoon Alcove* videos run at 768 × 432 and 24 fps. The original 13-second shot contains 312 frames. The eight-second shot contains 192 frames, with the last rendered frame, F175, held through F192. Both videos passed a full decode.

The [MCP setup script](skills/blender-studio/scripts/setup_mcp.py) builds a matched server and add-on in an isolated directory from a [pinned revision of mcp-blender](https://github.com/wuyangmiemiecheng-hue/mcp-blender/tree/f95d76b431b63e06cb727fbf532544109b654be7). It removes the add-on’s independent upstream update option. Verification covered the build, byte-for-byte checks of the add-on files, and registration and unregistration in background mode. Verify the live connection on the target machine. Updating the skill leaves installed add-ons and client settings intact.

[Environment setup and troubleshooting](skills/blender-studio/references/setup.md) · [Regression tests](tests)

We have yet to test macOS, Linux, clean installations, or lens distortion correction on real photographs. Client PDFs, original project files, private textures, and personal settings remain outside the repository.

<a id="licensing"></a>
## License and media rights

**Software and documentation.** The [MIT License](LICENSE) covers the original skill instructions, scripts, configuration files, tests, and written documentation. Keep the copyright and permission notices with copies or substantial portions of the software. The [standalone skill](skills/blender-studio/LICENSE) includes the same license.

**Example media.** The renders, comparison images, diagrams, and videos in `examples/` are excluded from the MIT grant. All rights reserved for the original media. See the [media rights notice](examples/README.md) for reuse details.

**Third-party software.** Blender and external dependencies retain their own licenses. The optional setup script downloads [mcp-blender](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/NOTICE.md) separately. The pinned version declares [GPL-3.0-or-later](https://github.com/wuyangmiemiecheng-hue/mcp-blender/blob/f95d76b431b63e06cb727fbf532544109b654be7/pyproject.toml).
