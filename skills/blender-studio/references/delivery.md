# From test renders to delivery

Go to [render settings and clay renders](#render), [image sequences and video](#video), [interactive tours](#tour), or [reopening and handoff](#handoff). Run the examples from the skill directory. For production, prefer absolute paths for scripts, projects, and outputs. In PowerShell, use `&` before a quoted executable path containing spaces. Work in a new directory to protect the original.

<a id="render"></a>
## 1. Establish consistent render settings

- Record the render engine, Blender version, focal length, sensor fit, lens shift, exposure, View Transform, Look, resolution percentage, pixel aspect ratio, sample count, random seed, and denoising settings. Lock the cameras, then test bright and dark areas, reflective surfaces, close-ups, and the widest composition. Check form at low resolution and inspect critical details again at final pixel size.
- Review the same composition in three passes. Use a clay render to assess proportions, silhouettes, and how components fit together. Under neutral lighting, inspect wood grain direction, stone texture scale, joints, and roughness. Under the intended lighting, inspect glazing, reflections, dark ceiling corners, and the depth of the exterior view. For bright spots in mirrors, first check the glossy visibility of fill lights without visible fixtures. If the interior renders black, check whether the camera is inside a wall, whether the room is sealed, and whether it has light sources before changing exposure.
- Preserve the original materials when delivering a clay render. Set `material_override` in a separate copy or a dedicated view layer. Reopen the file, clear the override, and test a frame to confirm the materials can be restored. A blanket override can turn glass opaque and remove emission from paper lampshades. Separate surfaces and override them selectively if the view through the windows matters. Ambient lighting can tint a clay render. For a fully monochrome result, neutralize the lights and World first. Desaturate the output if necessary and check for residual color differences.
- If the viewport looks darker than the finished render, check the workspace, active camera, whether the ceiling is open, Local View, shading mode, Use Scene Lights, Use Scene World, hidden collections, and exposure. Material Preview may use studio lighting. A white Solid view leaves the render shaders unchanged. Select the intended mode and reopen the file to verify it. If you cannot capture the viewport, report only the properties you verified.
- In Python, find Principled BSDF nodes with `node.type == "BSDF_PRINCIPLED"` and edit their input sockets. The `diffuse_color` property controls only some viewport display modes. Check RNA properties, enum values, and exceptions across Blender versions. Retain the render engine in an existing project. Before placing imported assets, inspect their world-space bounding boxes, scale, and bottom surfaces. Check for identically named materials, shared meshes, and linked libraries that could spread a local edit to other objects.

### Estimate render time and storage

Render a test frame from each of the most reflective, most geometry-intensive, and darkest views. The first frame can include time for kernel compilation. Record its time separately from the steady-state time per frame. Use `first frame + (frame count − 1) × steady-state time`, then allow for disk writes, retries, and encoding. Multiply the measured average frame size by the frame count and reserve additional space for caches, backups, and the final video. Monitor the system drive, output drive, GPU memory, and committed memory. If space runs low, stop at the last completed frame, keep the logs, and run resource-intensive jobs one at a time.

Put temporary files on a drive with sufficient space. Set `TEMP`, `TMP`, and `TMPDIR` per subprocess. You can also isolate `BLENDER_USER_CONFIG` and `PYTHONPYCACHEPREFIX`. Recheck presets, devices, and add-ons after isolating configuration. Leave the paging file, registry, global environment variables, and global startup file unchanged for a one-off render. Before a long shot, inspect compositor File Output nodes, the Video Sequence Editor (VSE), caches, and absolute paths so a project copy cannot write back to the original directories.

<a id="video"></a>
## 2. Inspect, preview, render, encode, and verify

This example uses the default 13-second [Afternoon Alcove](demo.md) shot at 24 fps. Choose unused output filenames alongside the generated project. A separate background process reads the saved file and cannot see unsaved changes in an open window. The `--disable-autoexec` flag can restrict scripted drivers. If the motion differs from the live session, document the discrepancy and verify the source. Run only trusted scripts.

```sh
blender -b --factory-startup --disable-autoexec ./alcove-v01/studio.blend --python-exit-code 1 -P scripts/inspect_scene.py -- --json ./alcove-v01/check.json --motion
```

[inspect_scene.py](../scripts/inspect_scene.py) reads the project without saving it. It reports the active scene, effective frame rate, frame range, render scale, camera, material overrides, external links, file textures, and unchecked images. For projects with multiple scenes, place `-S "Scene Name"` after the filename and before `-P`. Write a separate report for each scene. Check the exit code even when a report exists. Migrate and verify external sequences, UDIM tiles, caches, fonts, audio, video, and indirect dependencies of linked libraries separately. Add `--motion` for animation. Evaluating every frame can trigger simulations, so estimate the cost first for long sequences.

- `motion.frames` records world-space positions and evaluated rotations. The `distance` field measures travel between successive frames in Blender units. Multiply by `scale_length × fps` for approximate meters per second. The product `angle_deg × fps` gives total angular speed in degrees per second. The `peak_to` field identifies the arrival frame of the largest step. The `cuts` list covers active camera changes only.
- `pose_hold_to` indicates nearly constant position and rotation. Check focal length, lens shift, object motion, and planned holds separately. Follow the [frame-by-frame checks](quality.md) to specify movement intervals and detect camera paths crossing surfaces, subject occlusion, and flashes in the video. The default report applies none of those limits. Replay the half-second before and after each large jump, camera switch, and occlusion.
- The demo project defaults to `//frames/arc_`. Before the first batch render, check for older frames in that directory. The example below overrides the project’s output naming pattern. Put the filename first, then the options, and the render action last. Keep the frame rate consistent, set Frame Step to 1, and use 100% resolution.

```sh
blender -b --factory-startup --disable-autoexec ./alcove-v01/studio.blend -o "//frames/arc_####" -F PNG -s 1 -e 312 -a
ffmpeg -n -framerate 24 -start_number 1 -i "./alcove-v01/frames/arc_%04d.png" -frames:v 312 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -an ./alcove-v01/arc.mp4
python scripts/video_check.py ./alcove-v01/arc.mp4 --size 1280x720 --fps 24 --frames 312 --silent --sheet ./alcove-v01/sheet.jpg
```

- The encoding example produces silent video from standard SDR PNGs with even dimensions and the display transform already applied. For linear EXR files intended for postproduction, preserve the original bit depth and color management information and make a separate review copy. If retaining source audio, omit `-an` and `--silent`. Check start times, time bases, and audio and video durations before explicitly mapping the audio track. Never hide missing frames by retiming or interpolating footage.
- Before resuming an interrupted render, confirm that each existing frame decodes and that dimensions and settings match. Group missing frames into contiguous ranges. Render each range to a new repair directory with `-s START -e END -a`. Check both ends of each repair before merging the sequence, then verify the new encode. For a partial replacement within a continuous shot, check color, noise, speed, pose, and audio across both joins.
- [video_check.py](../scripts/video_check.py) reads timestamps with FFprobe and decodes the entire first video stream with FFmpeg. It checks the requested specifications, identical adjacent decoded frames, and timing drift. Use `--fps` for constant frame rates, including values such as `30000/1001`. The `--silent` flag requires a file with no audio track. Contact sheet indices and the raw list of exact repeats start at 0. The example project starts at frame 1, as do the optional frame checks unless you set `--first-frame`. Treat duplicate frames as leads for review. Lossy compression can introduce pixel differences in a visually static image. Play the video in addition to checking the contact sheet.
- Review the opening, intermediate camera match, final frame, and every edit by eye. At normal speed and in slow motion, inspect foreground objects passing the camera, exposure jumps, denoising flicker, black borders, occlusion, and the completeness of each action. Check for unexpected color in clay renders. In the handoff, distinguish full-stream decoding, visual checks of sampled frames, actual playback, and client approval.

<a id="tour"></a>
## 3. Choose a navigation format

| Client goal | Deliverable | Required checks |
|---|---|---|
| Turn freely and walk through doors in Blender | Project prepared for native Walk Navigation | Enter the viewport, move, and turn. Measure the frame rate and inspect close-up details. |
| Look in any direction at high quality and switch between fixed viewpoints | Prerendered Cycles panoramas in 2:1 equirectangular format and an offline viewer | Check six directions, seams, starting orientation, and routes in both directions at every viewpoint. |
| Follow a planned route | Editable camera animation and video | Check parallax, pacing, motion continuity, and encoding integrity. |

### Walk Navigation in Blender

Preserve the original and save a separate navigation copy. Enter Object Mode, leave Local View, disable Camera to View, and save the starting eye height and direction. Hide distracting overlays if needed. Try Rendered view with scene lighting first. Adjust performance with Material Preview, baked indirect lighting, low-poly proxies, instancing, or different texture resolutions. Preserve important reflections and keep materials recognizable. Check continuity on both sides of doorways and around corners. For blotchy wall and ceiling surfaces at close range, inspect texture seams, bake samples, projection direction, duplicate faces, and normals.

With the default keymap, place the pointer in the 3D Viewport and press Shift plus the grave accent key below Esc, or press F3 and search for Walk Navigation. Move with WASD, steer with the mouse, press Enter to confirm, or Esc to cancel. If the shortcut starts Fly, use search to select Walk. Avoid saving any camera movement from a navigation test in camera view back to the original project. Test routes that include turning in the kitchen, crossing a doorway, walking down a hallway, and passing near glass. Record the hardware, viewport resolution, shading mode, and actual viewport refresh rate in frames per second. Performance varies by device. The [modeling case studies](modeling-cases.md) describe revisions to a two-story villa.

### Whole-home panoramic tour

One whole-home project retained 18 stills and added 16 viewpoints at 8192 × 4096 with 30 directional links. Use its Cycles settings only for budgeting. The project used a maximum of 64 samples, an adaptive threshold of 0.025, consistent denoising, and JPEG quality 96.

1. Plot the viewpoints on a floor plan. Record a unique ID, eye position, initial yaw, image, neighboring viewpoints, and arrow directions for each. Choose actual circulation routes and keep clear of door leaves, glass, and mirrors. Test the horizon and available travel directions with low-resolution previews first.
2. In a project copy, select Cycles and set the panoramic camera to Equirectangular with 360° horizontal and 180° vertical coverage, square pixels, and a 2:1 aspect ratio. Check which properties, including `camera.data.panorama_type`, are available in the installed Blender version. Use a recognizable door frame to align the viewer with Blender and verify each application’s yaw sign convention.
3. If the full-resolution panorama strains memory, test a small image to confirm border crops align with full-frame coordinates. Render 4 strips with the same projection. Preserve the full-frame pixel grid, passes, exposure, and sampling settings. Save raw linear EXRs and denoising passes, join the strips on pixel boundaries, then denoise and apply the display transform to the full image. Inspect each strip boundary and the left-to-right wrap seam. Denoising strips separately can leave visible joins.
4. At every viewpoint, look forward, back, left, right, up, and down. Inspect the starting view and mirror reflections. In this project, a fill light without a visible fixture created a floating white spot in a mirror, an unlit enclosed storage room rendered black, and the balcony opened facing the wrong direction. Correct the first two issues in a copy and render the affected views again. For the balcony, change only the initial yaw in the viewer.
5. Starting at the entrance, follow the links between viewpoints. Check every return route and where each click actually lands. Test relative paths, offline loading, and asset completeness using the intended delivery method. If the browser restricts local files, use a static server bound only to `127.0.0.1` and include instructions for starting and stopping it. A fixed-viewpoint tour cannot fulfill a request for free movement inside Blender.

<a id="handoff"></a>
## 4. Reopen the delivery and prepare for revisions

Keep the editable project, previews, final video, required external assets, and brief instructions separate. Pack supported resources into the delivery copy and retain licensing and source information. Copy the entire package to another location and open it in a fresh process. Check for absolute paths still pointing to the original drive, missing textures and caches, view layer overrides, the active camera, timeline range, frame rate, resolution, and default workspace. Render representative frames again. Document concealed surfaces for which no references were supplied, estimated dimensions, and workflows you could not test in the intended environment.

Use this handoff template.

```text
Current version / source version / superseded versions
Project and preview locations / opening view / shortcuts and material restoration
Changes / elements preserved / estimated dimensions and supporting evidence
Output specifications / audio / special tools and external dependencies
Frames, cameras, dimensions, and files verified / outstanding checks
Collection, parameter, camera, or frame range to edit next
```
