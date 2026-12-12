# Project briefs and revision requests

Replace bracketed text with project details. Use information already present in the brief or reference files so the client can avoid filling out the same form twice. Start with a complete brief, then choose a focused revision request. These prompts draw on the [modeling case studies](modeling-cases.md), [camera moves](motion-cases.md), and [delivery checks](delivery.md).

## Choose tools for the job

| Task | Essential tools | Optional support |
|---|---|---|
| Write a brief or storyboard | The current conversation and supplied references | If available, use `video-shotcraft` to translate shot descriptions into focal lengths, camera positions, timing, and occlusion requirements. |
| Read dimensions and reconstruct a space | An agent that can inspect images, plus Blender and `bpy` | Use the `pdf` skill to extract page numbers, dimensions, and images, or render individual pages with PyMuPDF. Verify page scale and dimension annotations. Check OCR results against the originals. |
| Work in an open Blender session | A connected [MCP installation from the designated repository](setup.md#mcp) or a verified local MCP server and add-on pair | Without MCP, work in a background process using a saved copy. Consider desktop automation only when the client requests a specific interface layout and the API lacks the necessary controls. |
| Render sequences and review animation | Blender CLI, FFmpeg, and FFprobe | If available, use `general-video`, `video-understanding`, or `media-use` to review pacing and footage or select clips. Still reopen the project, check every frame, and inspect the imagery visually. |
| Add titles, graphics, compositing, or an editable timeline | The client’s preferred application or a local encoder | Choose `hyperframes`, `remotion`, or `capcut-mate` to suit the deliverable. Keep a clean master. Get approval before adding subtitles, music, or an end card to a clay render. |
| Source additional assets | Parametric modeling, client-supplied assets, or licensed assets available for the project | Check provenance and licensing when using MCP’s `search_assets` and `import_asset`. Tools such as `generate_3d` may upload material or incur charges. Obtain authorization first and use them only for individual standalone objects. |

The named skills are examples. Check the tools and permissions available to the agent handling the task. There is no need to install every option. For confidential material, start with a local workflow and explain how any missing capability affects the result. Gathering references alone does not require going online or sending files elsewhere.

## A. Take over a live session and select the baseline

> Use $blender-studio to take over my current Blender session. Start with read-only checks of Blender, the add-on, and the client. Confirm the running versions, protocol, target file, scene, active camera, current frame, and any unsaved changes. If the build from the designated repository is unavailable, first check the existing local MCP installation. Leave the scene, view, and file untouched. Report separately on background processing and live access.

> Continue from the last [version or screenshot] I approved. Compare the earlier and later versions, return to [specified layout], and bring back only [details approved since then]. Record the parameters, source version, and reasons for each change in the new revision. Preserve the baseline and keep any unapproved branches separate.

## B. Reconstruct an interior

> Use $blender-studio to build an editable 3D interior from [PDF, floor plans, and numbered photographs]. The model must support [a specified view / orbiting the space / walking behind objects]. Map wall corners, openings, cabinet divisions, floor joints, and fixed furnishings across the references by page and figure number. Start with units, scale, and camera matching. Give priority to [known dimensions]. For missing dimensions and concealed areas, identify the reference used for each estimate and state your confidence. Explain the impact of conflicting references and keep the affected parameters editable.
>
> Organize the building shell, doors and windows, wall and ceiling trim, millwork, furniture, soft furnishings, lights, and cameras into separate collections. At [closest viewing distance], check straight edges, thicknesses, reveals, bevels, floor contact, grain direction, and reflections in mirrors. All numbered cameras must share the same geometry. Match the reference compositions and provide a neutral clay render, a fully shaded and lit render, and comparisons at the same aspect ratio. If views disagree, use a second camera to isolate the cause before changing the model. Deliver the .blend file, assets with documented sources, and a report from reopening the project.

**Internal project notes.** Record specific decisions and how to test them. This example shows the level of detail to keep.

| Element | Evidence | Decision and status | How to test the decision |
|---|---|---|---|
| Kitchen countertop | Two photographs, no site measurement | Provisional height of 900 mm to establish scale | Check whether the doorway and dining table both align. Recalculate when the site measurement arrives. |
| Recessed channel | Dimensioned section supplied later | Clear width 100 mm, clear height 80 mm, rim thickness 20 mm. Base thickness provisionally set to 20 mm. | Measure the clear opening in side view. Check from above that the rim sits on the outside. |
| Camera match | Reference image 2 | Pass through the matching composition at frame 144 without stopping | Compare world-space travel and pan across frames 143–145. Check all four edges of the frame. |

## C. Match one view or refine a detail

> Match my current viewport for a [2160 × 3840] render. Preserve the full image height, verticals, foreground occlusion, and perspective. First read the view and projection matrices, camera or free-view state, usable viewport bounds, and lens shift. If the aspect ratios differ, [extend the sides first / crop around the center] and report the extent of the change before proceeding. Compare the door frame, table corner, and cabinet top in a test render. Deliver the matched image with a description of any residual error. Leave all other cameras unchanged.

> Correct only the circled junction between the dining table and stone surface. Determine whether the issue comes from a missing panel, a gap, a reflection, or a texture. If millwork is missing, add a separate full-length trim piece and check that its top is flush and both ends meet cleanly. Keep the existing exposure, materials, and camera positions. Show matched before-and-after views from the front, from above, and from the closest viewing position.

## D. Animate a clay render and revise the move

> Use the latest project to create a 13-second portrait clay render at 30 fps and 9:16. Start on reference 1, pass through the composition in reference 2 at frame 144, and finish on reference 3. Move the camera along one continuous arc while slowly panning right. Keep moving through the middle without sharp right-angle turns, hard cuts, or zooms. The shot can settle at frame 363. Show me the three matched views and a low-resolution preview of the entire move first. Check travel, direction, and occlusion on every frame of the turn. Deliver a silent 390-frame video, a .blend file with an editable camera path, and instructions for restoring the original materials.

> Keep the original opening and closing shots intact. Only during [start frame through end frame], pan farther left as the camera enters to reveal [the window, cabinet with circular openings, and low pet bed]. Keep [the column and sofa arm] in view on the opposite side. Blend the additional pan into the existing path, then return smoothly to the original speed and framing. Remove the specified placeholder model, its reflections, cast shadows, instances, and obsolete caches. Inspect the half-second on either side of the rejoin. Identify the affected frame range and show a comparison with the original.

> Continue working with the current camera animation. In the target window, show a scene overview and the orange camera motion path above the Action Editor. Select the active camera, show its transform channels and keyframes, and leave the playhead on the intermediate reference frame. Explain how to play from the start, switch to camera view, and recalculate the path. Preserve the camera move and leave the global workspace defaults unchanged.

## E. Finish an approved clay render

> Use the approved [project, shot, and frame range] as the baseline. Restore only materials and lighting. Compare subject coverage, door and window reflections, and the visibility of fine detail at matching frames. Confirm the camera, frame rate, aspect ratio, time remapping, and cuts are unchanged. Render representative frames to estimate time and disk requirements, then produce [PNG or EXR sequence] and [MP4 specifications]. Decode the entire video. Verify frame count and timestamps, check for unexpected pauses, clipping through geometry, and flicker, and review the ending. Deliver a project that reopens correctly, a preview, the final video, and a list of anything still unverified.

## F. Choose a walkthrough or a panoramic tour

> I want to walk through the space myself in Blender. Save a separate version optimized for smooth navigation. Keep the materials recognizable and preserve the daylight. Start at eye level in [the dining room]. Check doorway clearance, turns, and wall-to-ceiling joints at close range. Report the hardware and actual viewport performance. Explain how to enter Walk Navigation, restore the starting view, and exit. Include the navigable project even if you supply a video.

> My priority is high-quality offline viewing, and I’m comfortable clicking between fixed viewpoints. Mark the viewpoints, initial viewing directions, and connections on a floor plan. Use small previews to inspect all six directions, mirrors, and seams at every point. Then render 2:1 panoramas at the target resolution. Provide a way to launch the tour offline and directional links between viewpoints. Verify that every space is reachable and has a working return path. Keep the Blender render project.
