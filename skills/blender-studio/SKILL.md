---
name: blender-studio
license: MIT
description: Use Blender for architectural visualization, from reconstructing interiors, buildings, furniture, and millwork from drawings, PDFs, photos, or existing scenes to matching cameras and animating walkthroughs. Use for parametric cabinetry, clay renders, materials and lighting, editable camera paths, interactive tours, panoramas, and frame-by-frame checks for collisions, occlusion, or video defects. Also covers Blender installation and Blender MCP troubleshooting.
---

# Blender Studio

Respond in the user’s language. Identify the requested deliverable and carry forward the latest approved revision and constraints. Ask only about unresolved choices that affect the result. If the user requests a prompt, a diagnosis, or help with the interface, keep the work within that scope. Resolve links and script paths relative to this file. Write outputs to a new versioned project directory.

## Choose the execution environment

1. **First production run or setup issue.** Run `python scripts/doctor.py` to list installations, then `python scripts/doctor.py --probe` to test a trusted executable. Use `--blender` to select a specific installation. Follow the [setup guide](references/setup.md) if system Python or Blender is missing, the user has requested installation, or MCP needs configuration. If Blender is missing and installation is authorized, try `--install` once. If it fails, provide manual steps for the operating system and continue any independent work. Loading the skill alone runs no commands.
2. **Live Blender session.** Check existing services first. For a new installation, prefer the [companion mcp-blender repository](https://github.com/wuyangmiemiecheng-hue/mcp-blender), [setup script](scripts/setup_mcp.py), and [connection guide](references/setup.md#mcp). If that build is unavailable, use an existing paired local MCP installation. For a read-only check, call `get_addon_status`, `get_scene_info`, then `execute_blender_code` to verify versions, protocol, file path, scene, frame, and unsaved changes. Use `look` when a visual check is necessary. Tool names vary by host. Verify server startup, background execution, and the live handshake separately.
3. **Existing projects.** Check for multiple windows and files with identical names. Verify the target before switching scenes, changing the selection, or saving. To preserve unsaved changes with permission to write the project, use `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)` with a new path. Check the return status and reopen the copy. Without permission, leave the live session untouched. Run long renders, new scenes, and batch scripts in separate background processes. Never clear or reset the active project over MCP. After a timeout, read back the current state before retrying.
4. **Standalone work.** Use Blender’s command line when a live connection is unnecessary or unavailable. The [Afternoon Alcove demo](references/demo.md) builds a furnished scene locally without client assets, additional skills, or cloud services.

## Select a guide by deliverable

| Task | Guide and first checks |
|---|---|
| Turn a brief into a shot list, prompt, or tool choice | Start with [sample briefs and collaboration tools](references/prompts.md). Record the input revision, fixed constraints, estimates, and acceptance criteria. |
| Reconstruct a space from plans, PDFs, multiple photographs, a ZIP archive, or a model | Use the [modeling guide](references/modeling.md) and [eight case studies](references/modeling-cases.md). Establish scale from fixed features. Resolve the shell, sections, and cameras before detailing millwork, furnishings, materials, and lighting. |
| Model wall openings, cabinet bays, countertops, or L-shaped channels | Follow [parametric millwork](references/joinery.md) to edit the dimensions in millimeters. Review sections, clearances, reveals, and the parts schedule before adding geometry to a project copy. |
| Recover a camera from an image or check edge alignment | Follow [camera matching and overlays](references/alignment.md). Use at least six 3D-to-2D correspondences whose 3D points do not all lie in one plane. Reserve separate landmarks for validation. Build a scaled blockout first if 3D landmarks are missing. |
| Render a specific view, animate an arc, orbit, entrance, or pan, or revise part of a move | Use [camera animation](references/camera.md) and [six motion studies](references/motion-cases.md). Design travel, aim, and timing separately. Review the opening, middle, ending, and turns before checking every frame. |
| Animate multiple waypoints with specific arrival times and targets | Use [custom camera paths](references/camera-path.md) to add a camera to a copy. Adapt the coordinates in the eight-second landscape example to the scene’s scale and framing. Generate a plan view and speed plots. |
| Locate unintended holds, wall crossings, occlusions, or flashes | Use [frame-by-frame inspection](references/quality.md). Specify moving sections, intended holds, camera clearance, and the subject. Investigate flagged frames and rerun the checks after corrections. Keep the agreed thresholds in place. |
| Render, encode, restore materials, prepare a walkthrough or panorama tour, or deliver files | Follow [rendering and delivery](references/delivery.md). Choose the navigation mode, then check external dependencies, visual quality, resource limits, and the reopened file against the requested output. |

The [four-view residential study](references/residence.md) follows a multiroom reconstruction through three revisions. The [13-second living room replay](references/arc-replay.md) reconstructs an editable camera rig, a path diagram, and a speed report from a production shot. The replay contains the rig only. *Afternoon Alcove* is a separate example with renderable geometry.

## Production and review

- **Establish a baseline.** Check the latest corrections against the source files. Track the sources of dimensions, diagrams, perspective cues, and finish references separately. Mark inferred measurements and map discrepancies between drawings. Establish the aspect ratio, key silhouettes, openings, and occlusions early. State the achievable accuracy even when the brief calls for a 1:1 reconstruction.
- **Review a representative sample.** Compare the reference, clay render, and detail views from the same camera. Isolate whether the issue lies in the geometry, framing, lighting, or timing and change only the relevant factors. Preserve recoverable materials and animation for clay deliveries. For interactive projects, test eye height, viewport performance, and navigation in the scene.
- **Produce and verify.** Proceed through delivery when authorized and no critical decision remains open. Estimate time and disk usage from representative frames before an expensive render. Reopen the delivery copy and run the [scene inspector](scripts/inspect_scene.py). [Decode the video](scripts/video_check.py) frame by frame as described in the delivery guide. Inspect the images, play back the shot, compare revisions, and identify anything that remains untested.
- **Hand off the work.** Link to the project, previews, final video, or tour entry point as appropriate. Explain how to restore materials, play the animation, and switch cameras. Report the actual specifications, scope of changes, basis for estimates, test results, and unresolved issues. Publish project assets, upload to external services, or change global preferences only when requested.
