# Six case studies in camera movement and shot revision

These cases draw on earlier project files, camera curves, checks on reopened scenes, and video decoding reports. Each set of parameters belongs to a specific frame format, model, and brief. The sample briefs are adapted for reuse. Remeasure scale and visibility when changing scenes. For calculations and editor controls, see [Interior cinematography and continuous camera moves](camera.md). The [demo scene generator](../scripts/studio_demo.py) demonstrates editable camera position and rotation keys in a separate scene. Case A uses a Follow Path constraint.

## A. A 13-second living room arc through three reference views

> Create a single 9:16 shot in a clay render of the living room, lasting 13 seconds at 30 fps. Open on the mirrored wall and sofa. Keep the camera moving to the right along an arc as it pans right, pass through the view of the display shelves, then pull back and to camera right. Use the second reference only to define the composition as the camera passes through. Preserve the first and last camera positions, their perspective, and the final hold. Deliver a native editable path, three reference markers, an Action Editor view, and a preview video. Check for a stop before the pan, any reversal, and any unintended change in focal length.

**Reason for the revision.** The first pass translated on F1–117, panned in place on F117–186, continued pulling back on F186–363, and held on F363–390. Although the entire shot was continuous, the 69 intervals without translation made the three movements feel separate. The revision treated the three reference views as spatial constraints on a single path and retimed the intermediate view.

**Camera and path.** The shot used vertical sensor fit, a sensor height of about 25.964 mm, a fixed 35.65 mm lens, a vertical field of view of about 40.02°, and a 1080 × 1920 frame. The cubic Bézier solution placed the intermediate view at parameter q = 0.40. The start and end tangents in plan view measured +22° and −123° counterclockwise from world +X. The intermediate view fell at about 39.44% of the actual path length. Speed was mapped by arc length, with separate pan and tilt channels controlling aim. The table gives rounded measurements from the project.

| Frame | Path progress | Camera action |
| --- | --- | --- |
| F1 | 0% | Ease into the move on the mirrored wall and sofa. |
| Around F10.84 | 1.41% | Finish the short acceleration and settle at about 0.758 m/s. |
| F144 | 39.44% | Pass through the second reference composition, matching both position and orientation from the original F186. |
| F349 | 98.00% | Begin decelerating while still panning right. |
| F363–390 | 100% | Hold the final composition for 28 frames, about 0.93 seconds. |

**Verification.** The camera traveled about 8.846 m along the path. The straight-line distance between endpoints was about 5.414 m. Across the original middle section, F117–186, the revised shot combined translation and rightward pan in all 69 of 69 intervals, traveling about 1.743 m and turning about 11.80°. Total rightward pan was about 37.89°, with no reversal or focal length change. New F144 matched old F186. Comparing F186 in both versions would instead show about 1.04 m of positional difference. If a project has locked timecodes, confirm that retiming is allowed before changing the timing.

**Limits of the checks.** Minimum clearance between the camera center and the tested meshes was about 0.613 m. A 13 × 23 ray grid per frame produced 1 miss out of 116,610 samples. It occurred at F359. Adjacent pixels landed near the wall base and floor. Inspect such locations at full render resolution and close any gaps as needed. A sparse grid cannot rule out every seam. Checking the reopened project and decoding all 390 frames of the final video are separate tests.

## B. A 4-second left orbit around a partition with reversible clay shading

> Arc left from the first foreground partition view to the second, gradually revealing the round mirror and upholstered stool. Keep architectural verticals straight and focal length fixed. Move at a constant speed for 4 seconds with no initial hold. Use real foreground occlusion to establish parallax. Deliver a neutral clay render that preserves the mirror reflection and panel joints. Keep the original object materials. Explain how to restore them and list any objects repositioned for the composition.

- **Camera matching.** The reference was 1152 × 2048 with horizontal sensor fit and a 36 mm sensor width. The fitted horizontal focal length was about 2444.68 px, equivalent to 76.40 mm. Camera height fell from about 1.380 m to 1.320 m, and `shift_y` changed from −0.2235 to −0.2288. Recalibrate these values for other portrait shots.
- **Path.** Solve for the circle center from the chord between the endpoints and the change in heading. The parent Empty rotated about 9.32° at constant angular speed, while the camera's local height changed linearly. At 30 fps, 120 frames gave 119 moving intervals over approximately 1.3855 m, or about 11.64 mm per step. The foreground partition moving to screen right confirms the leftward orbit. A pan from a fixed position rarely reproduces the same foreground and background relationships.
- **Occlusion.** At 0%, 25%, 50%, 75%, and 100% of the path, cast rays from the camera center to 16 silhouette points each on the mirror rim and stool seat. Record the first obstruction. Check the projections for cropping, then inspect glass, reflections, and shadows in rendered frames. If only camera adjustments are authorized, change the arc or lens shift to resolve occlusion and leave the objects in place.
- **Reversible clay render.** Preserve the material slots and apply a neutral view layer material override. This example used the Color output of Object Info to vary grayscale values and Object Index to isolate the mirror shader branch. Confirm that the index is free before assigning it. Record original object colors, indices, lighting, and changes to the composition. Clearing the view layer override restores the materials assigned to the slots. Restore the lighting and the poses of the mirror and stool separately, or reopen the original copy.
- **Verification.** All 120 decoded frames at 1080 × 1920 differed. A tracked edge on the partition moved from approximately x=731 px to x=1002 px, a total of about 271 px, in the expected direction on every frame. Track the same identifiable edge throughout. Repeating slats can cause a tracker to jump to an adjacent strip.

## C. A 7-second kitchen dolly with separate wall and framing revisions

> Create a 7-second clay render of a straight dolly from the kitchen toward the window banquette. Hold for about 2 seconds at the start for a title. Let the tall cabinets pass naturally in the foreground. Finish with the tabletop, both seats, and all three pendant lights fully framed. The first frame should clearly establish the kitchen. Preserve all physical cabinetry, the final camera position, orientation, and focal length. First compare the opening frame, temporal midpoint, distance midpoint, and final frame. Determine whether the dark strip at the start comes from lighting or a gap in the wall.

**First revision, geometry only.** Rays through the dark strip in the screenshot hit a wall about 2.01 m behind it. A gap of about 865 mm separated the original entrance wall from the side wall. Once closure was confirmed, the fix involved moving the 4 outer vertices of the entrance wall to meet the side wall in the clay render copy. This preserved the 1840 mm clear doorway width, wall thickness, and bevels. All 55 verification rays then hit the same front face. Median grayscale in the affected crop rose from 30 to 127, compared with 128 on the adjacent wall. Correct the underlying geometry before considering fill lights or patch surfaces.

**Second revision, camera only.** With the endpoint fixed, the start moved 250 mm toward the island and 440 mm backward. The camera used a height of 1.575 m, a 36 mm vertical sensor, a 24.15 mm lens at f/8, a fixed horizontal offset angle of 17.9°, and vertical shift of −0.030. Focus followed the changing distance, at about 7.848, 6.528, and 3.888 m at the start, middle, and end. World lighting, exposure, and all other cameras remained unchanged.

| 210 frames at 30 fps | Motion | What to verify |
| --- | --- | --- |
| F1–61 | Hold until movement begins | Check island thickness, panel joints, cooktop, and the depth of the banquette. |
| F61–79 | Accelerate | Make sure foreground motion starts naturally. |
| F79–169 | Cruise at about 1.118 m/s | F106 is the temporal midpoint, about 1/3 of the way along the path. The camera reaches half the distance at F124. |
| F169–187 | Decelerate | Keep the joint between the tabletop and windowsill legible. |
| F187–210 | Hold | Compare the endpoint with the same frame in the previous version and check for drift. |

The 4.0253 m path used two 18-interval linear speed ramps and 90 constant-speed intervals. This equals 108 intervals at cruising speed, or 3.6 seconds. A frame-by-frame comparison after reopening the project showed that only the shot camera changed among 813 objects. A 540 × 960 ray grid on the opening frame, ignoring glass, estimated a drop in tall cabinet side-panel coverage from 20.63% to 11.04%. Island cabinetry increased from 1.11% to 7.61%, while the visible banquette area fell from 10.81% to 7.88%. Report both the gains and the lost coverage when widening an opening composition.

**Clearance and caching.** On each of 210 frames, downward floor rays were cast at the center and 180 mm to each side, for 630 rays total. A separate scan checked the walking corridor from near the floor to about 1.95 m. The camera center came within about 573 mm of the tall cabinet side panel. Reuse a still frame only where lighting, objects, depth of field, materials, exposure, and compositing all remain static. Once the opening changes, keep the old cache separate.

## D. Enter through a glass door and leave time for the subject to move

> At adult eye level, walk around the outward-opening glass door into the living room. First reveal the sidelight from the window and the sofa, then tilt up to the two steps. During the climb, keep the takeoff and landing points together in frame. Slow the camera's turn and wait for the subject to settle before panning right to the entire wall-mounted scratching pad and the shelf above. Keep verticals stable, with no hands in frame or random shake. Deliver a continuous 16.5-second version and retain an unfaded ending for editing.

**Identify the right version.** Earlier treatments of the same composition included a 12-second interior start, a version with 3 seconds of exterior footage and a hard cut at F73, a 15-second walk in from outside, and a continuous 16.5-second entry. Before revising, verify the actual project camera, duration, frame rate, and approved opening. The measurements below come from the continuous version and its derivatives.

| 396 frames at 24 fps | Action and camera technique |
| --- | --- |
| F1–43 | Continue the approved exterior approach. At the join, use small finite differences around the splice to estimate first derivatives of position and viewing angles. Use those derivatives as interpolation tangents for the next segment. |
| F44–117 | Clear the door leaf. The view reaches its rightmost heading around F54, then turns left. Subframe measurements place the threshold crossing around F116.14. F117 is the first integer frame inside, about 4.83 seconds in. Check continuity across the former hard cut at F72→73. |
| F117–220 | As the wall return clears the frame, look toward the window-side armrest, then tilt up across the seat toward the steps while decelerating to a stop. In this example the lens changes smoothly from 24 to 28 mm over F116–211. Recalculate the move for a fixed-lens brief. |
| F224–268 | Hold both steps in frame. The mean turn rate falls to about 1.2°/s from about 13.7°/s in the preceding segment. Allow enough time for the front and hind paws to bear weight. |
| F273–343 | Once the subject settles, pan right at an average of about 17.1°/s. End with the three-tier scratching pad, cantilevered shelf, and gap beside the armrest visible. |
| F344–396 | Hold the camera steady for about 2.21 seconds. The unfaded version retains full brightness to the end. The alternate version fades to black on F375–396. Follow the current brief for branding and audio. |

The original route measured about 7.80 m, with an eye height of approximately 1.587–1.604 m. Around the doorway, check the door leaf, handle, threshold, post, coffee table, and sofa. Inspect the near clip rectangle, floor underfoot, and walking clearance. The project review sampled the camera every quarter frame at 1,581 points in time. A continuous move through a porch needs actual doorframe parallax. A crossfade between exterior and interior stills cannot reproduce it.

### Subject variants and revision briefs

**Natural motion**

> Keep the camera unchanged. Have the cat turn its ears and nose toward the entrance, pause briefly, then rise and look toward the next step. Place the front paws one at a time. Let the hind legs drive the hips upward and the hind paws follow. After settling, tuck the chin and give a subtle glance back. Provide a real-time preview at the delivery aspect ratio and close-ups to check for sliding support paws, intersections with the round rail, and the neck and shoulder silhouette.

The front paws made contact at F244 and F248, followed by the hind paws at F263 and F268. Inspect the front paw clearing the board at F238 and the far elbow at F244. At F275 and F283, check for a narrow vertical shape between the jaw and the shoulder or chest. Test the rail and board against the final deformed mesh, fur, whiskers, and actual bevels. Distinguish soft compression under load from hard intersections. The nose and rail nearly touch in projection from the original view, which alone does not establish a physical intersection. Geometric clearance alone cannot establish natural motion either.

**Proxy animation**

> Keep only a spherical head, horizontal cylindrical torso, four fixed straight legs, and a segmented tail. Move the entire assembly up the step. Keep all four legs rigid relative to the torso and lock the camera. Report when the feet touch the board and when they are airborne.

Each leg measured 100 mm long and 20 mm in diameter. A common parent drove all four. The proxy was supported on F1–239, airborne on F240–253, and settled from F254 onward. Compare local leg matrices and meshes and check edge collisions between frames. In a nonsequential render, the torso suddenly darkened at F268. A comparison from the same camera restored its appearance after disabling Persistent Data while keeping motion blur enabled. To reproduce the issue, render several consecutive frames around it in a fresh process. Toggle one setting at a time before considering global exposure changes.

**Remove the subject**

> Save a clean version of the specified project. Remove the proxy and its dedicated actions and markers. Preserve the wall-mounted scratching pad, steps, and camera timing. Check glass reflections, mirrors, contact shadows, and old caches. Remove any text cues for the action.

Remove only collections, meshes, materials, and actions confirmed to belong exclusively to the subject. Inspect children and shared data users first. A bulk deletion based on names containing “cat” can remove furniture. For a video-only clean version, exclude the subject in a separate render layer. In this project, 1,188 camera samples checked after removal showed zero differences in matrices, focal length, and depth of field. A glass door can show the subject in reflection before it enters the frame directly and after it leaves. Compare native renders with and without the subject frame by frame, especially along both edges, in the door glass, and in shadows. Validate regional rerenders against full frames. Expand the region or rerender the full frame if reflections or indirect light extend beyond it.

## E. Look farther left along the original route and rejoin it smoothly

> In the previous subject-free version, adjust only the entry into the living room. Show the left window, blinds, and round openings in the cabinet doors more clearly while keeping the sofa and column on the right. Follow the same path. Preserve eye height, focal length, lens shift, duration, and the second half of the shot. Provide matching frames from both versions and identify when the camera has fully rejoined the original move.

**Before editing.** Identify the first leftward turn and the timing of the screenshot. The original camera pointed farthest right at F54 and began turning left at F55. The screenshot corresponded to about F136, so the pan needed to begin well before that frame.

**Reusable method.** Sample the untouched source curves. Let `S` denote the quintic smoothstep function with its input clamped to [0,1], and let f be the frame number.

```text
g(f) = S((f−98)/59) · [1−S((f−163)/45)]
v(f) = S((f−114)/49) · [1−S((f−167)/41)]
m    = f + 9·g(f)
new XY    = original XY(m)         new Z = original Z(f)
new yaw   = original yaw(m) + 19°·v(f)      Positive is left in this example
new pitch = original pitch(m) + 3.7°·v(f)   Using this shot's Euler convention
```

Read all original values before writing keys. Reading curves as you edit them can compound the timing advance. Confirm the camera rotation convention. With the positive-right convention in the [inspection code](camera.md), use a negative value for the added left pan. Check that `m` increases monotonically so the camera never travels backward as the weight falls off. For sparse keys, add transition points and adjust their handles.

**Measured changes.** The camera advanced by up to 9 frames along the path, with an additional 19° left pan. At matching times, the largest total heading difference was about 23.2°. At F164, first-visible-surface estimates put cabinet coverage at about 6.7%, up from 0.6%. All 17 sample points on each of the three left openings were visible, and the sofa still occupied about 11.4% of the frame. The move matched the original again after F210. Shutter subframes extended the affected range beyond the integer frames. The rerender covered F84–216, with specific checks at the F83→84 and F216→217 joins and the black frame at F396. Derive this range from the interpolation and shutter settings of each shot.

## F. A still sequence that establishes the room and shows how each feature works

> Create six 9:16 clay renders using the same living room and direction of window light. Establish the space in the first image. In images two through five, show how one feature works in each view. Return to a wide view with room for copy in the last image. Deliver a camera list and text-free images from the same project version. For local revisions, identify which views share the object and rerender only the affected images.

The first pass used a 36 mm vertical sensor and a 2160 × 3840 frame. Camera height is measured from the finished floor, downward tilt from horizontal, and focus distance along the optical axis. The settings below belong to that version.

| View | Focal length / aperture | Camera height / downward tilt | Focus distance | Composition |
| --- | --- | --- | --- | --- |
| Living room cover | 37 mm / f/8 | 1.43 m / 0.3° | 6.14 m | Feature the sofa and use the side column and steps to establish depth. |
| Four steps | 51 mm / f/8 | 1.69 m / 2.1° | 2.56 m | Show the projection of the rounded ends and keep the highest and lowest steps legible. |
| Elevated perch | 37.5 mm / f/7.1 | 2.40 m / 16.6° | 2.54 m | Show the cushion and curved edge, with the sofa back below as a height reference. |
| Woven rattan hideaway | 54 mm / f/9 | 0.91 m / 4.1° | 2.51 m | Include the circular opening, woven surface, and inside wall in the same frame. |
| Layered scratching pad | 44 mm / f/8 | 1.48 m / 18.4° | 1.70 m | Use the armrest for scale and show the layered edges and woven surface. |
| Closing wide view | 43 mm / f/9 | 2.05 m / 5.8° | 6.24 m | Include both upper and lower seating areas with a vertical shift of +0.010. |

A later local revision kept the sixth camera fixed. Map the center of the screenshot annotation to the active image area, project the actual outline of the three-tier scratching pad, and calculate the midpoint of its left and right bounds. Test a 100 mm move to measure the response in screen space. Solve for the required displacement, then project again to verify it. Here a move of about 176 mm to the right shifted the marked center from approximately 597 to 618 reference pixels. The fifth close-up camera followed slightly, and the wall joint was rechecked. The other four views stayed unchanged. If perspective produces a nonlinear response, iterate the solution. Screen pixels cannot be converted directly to world millimeters.
