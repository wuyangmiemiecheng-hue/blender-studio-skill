# Interior cinematography and continuous camera moves

Use [camera matching](alignment.md) when you have known 3D landmarks. When you know the start, intermediate, and end positions, use the [custom camera path generator](camera-path.md), then [inspect the motion and geometry frame by frame](quality.md).

Start with the composition. Choose a path, set the speed profile and viewing direction, and verify the result in both the reopened project and the decoded video. The [camera movement case studies](motion-cases.md) include reusable shot briefs and measurements from completed projects.

## 1. Turn the brief into a shot you can verify

Keep the client's original wording in the shot list. Add **timing, camera position, point of interest, occlusion, and the parameters you can change**. Distinguish a composition the camera should pass through from a pose it should hold at a specific time. For a local revision, sample the current approved version frame by frame. Discard coordinates from superseded previews.

| Direction | Camera controls | What to look for |
| --- | --- | --- |
| Truck right or move laterally | Translate the camera center along the camera's right axis. Lock orientation as requested. | Foreground objects shift relative to the background. |
| Pan right | Rotate the viewing direction to the right, independently of translation. | The original composition exits on the left as new elements enter from the right. |
| Move and pan through the second reference view | Follow a continuous arc. Animate orientation separately and maintain a nonzero tangent velocity through the intermediate point. | Position and orientation change together on every step through the middle section. |
| Pull back while keeping the display in view | Move backward along the negative forward axis, adding lateral travel and tracking the display. | The display becomes smaller as more of the room comes into view and foreground relationships change. |
| Arc around the left side of the partition | Follow a circular or near-circular path around a pivot. | The partition edge moves across the frame, gradually revealing the entire round mirror beyond. |
| Look farther left on entry, then resume the original shot | Blend in a local pan along the original path. Advance the camera along the path locally if necessary. | The specified window, cabinet door, or opening is clearly visible before the shot rejoins the original move. |
| Show the path and keyframes in Blender | Set up the path, object motion path display, and Action Editor. | On reopening, you can select and move controls, recalculate the motion path, and verify the trajectory. |

For a continuous take, check the active camera at every frame, timeline markers bound to cameras, the Video Sequence Editor (VSE), the compositor, and any cuts made outside Blender. Even a single camera can jump between positions. For a requested hard cut, identify the two frames on either side and assess them against the editorial intent.

### First-pass brief

> Build a continuous take in a copy of the approved project. Identify the target scene, active camera, frame rate, lens settings, and animated objects. Preserve everything outside the authorized scope. Label the references A, B, and C. For each, record which objects must appear in full, the left and right margins, foreground occlusion, and horizon height. Specify the start, intermediate, and end positions and the speed of each segment. Render three views at the delivery aspect ratio, then include frames on either side of the turn and the frame with the greatest occlusion. Check parallax and collisions before creating a continuous low-resolution preview. Keep the camera, markers, and curves editable, and identify estimates at handoff.

## 2. Lock perspective and framing

1. **Define the frame.** Record final width and height, pixel aspect ratio, resolution percentage, render region and crop, scene units, focal length, sensor fit, lens shift, near and far clipping distances, and depth of field. Match the final aspect ratio first. Zooming the camera view in the viewport leaves the rendered frame unchanged.
2. **Define the axes.** In Blender camera space, local `-Z` points forward, `+Y` points up, and `+X` points right. Given the evaluated world rotation `q`, compute the right axis in world space as `q @ Vector((1,0,0))` and the forward axis as `q @ Vector((0,0,-1))`. Recompute both for every frame of a rotating camera. For a move back and to camera right, the step vector should have a positive dot product with the right axis and a negative dot product with the forward axis. Increasing world X alone does not establish screen direction.
3. **Calibrate a fixed focal length.** For a perspective camera with square pixels and an explicit sensor fit axis, use `focal length = sensor dimension on the fit axis / (2 tan(field of view on that axis / 2))`. For example, vertical fit with a 25.964 mm sensor height and a 40.019° vertical field of view gives about 35.65 mm. Switching to horizontal fit at the same focal length changes portrait framing. For AUTO fit, nonsquare pixels, or lens shift, verify the result with `camera.data.view_frame(scene=scene)` and point projections in the actual scene.
4. **Solve for eye position.** Choose fixed landmarks in the foreground, middle distance, and background of each image. Column bases, cabinet corners, window frame intersections, and stool feet work well. Use scale and vanishing lines to set the primary viewing direction and camera height. Adjust depth and lateral position, then refine lens shift and focal length. For architectural views with parallel verticals, keep the camera close to level and use lens shift to adjust headroom and the lower margin. A few parallel lines can admit multiple combinations of focal length and distance. Reject inconsistent solutions using foreground occlusion.
5. **Measure framing error.** Project a world point with `bpy_extras.object_utils.world_to_camera_view(scene, cam, P)`. Convert normalized coordinates with a bottom-left origin to top-left pixel coordinates using `(x·W, (1−y)·H)`. Check positive depth, clipping limits, frame bounds, and the first object hit by the ray. When matching multiple views, keep the model and shared lens parameters consistent. Compare pixel errors weighted by landmark importance and report the largest error separately. A column can still hide a point that projects inside the frame.
6. **Set depth of field separately.** For a fixed world target `T`, the axial focus distance is `(T−eye)·forward`. The target must be in front of the camera. Assign a focus object or calculate and verify the distance at every frame. Focal length controls the field of view, while focus distance sets the plane of sharp focus. Disable depth of field and motion blur for early low-resolution previews. Restore the intended settings and recheck occlusion before final output.

## 3. Match the path and timing

### Frame numbers and duration

The effective frame rate is `r = fps / fps_base`. Rendering every frame from `F0` to `F1` inclusive produces `N = F1−F0+1` frames, with a duration of `N/r` seconds. Frame `F` begins at `(F−F0)/r` seconds. At 30 fps, F1 through F390 run for 13 seconds, and F390 starts at 12.9667 seconds. If the camera arrives at F363, the end contains 28 stationary frames. The last step is F362→363. A nonunit frame step, external frame interpolation, or retiming during editing changes this correspondence.

### Three ways to build the move

**Straight dolly.** Use `P = A + s(B−A)`. Drive X, Y, and Z with the same normalized progress parameter `s` and lock camera height if needed. The camera can look obliquely across the direction of travel. Measure each position's perpendicular distance from the line. For lateral drift, check the Bézier handles on each channel, parent transforms, and constraints.

**Circular arc at constant angular speed.** Given planar endpoints A and B and a signed central angle θ in radians, take counterclockwise rotation about world +Z as positive. Set `d=B−A` and `n=(-d.y,d.x)/|d|`. The center is `O=(A+B)/2+n·|d|/(2 tan(θ/2))`. Create an Empty at O with unit scale. Parent a new camera to it at local offset `A−O`. Rotate the parent linearly about Z from 0 to θ and interpolate camera height separately. For independent aim, compensate for the parent's rotation or use a separate orientation control. Use a straight line when θ approaches zero. For coincident endpoints or a full revolution, specify the center and radius directly. Verify the direction of rotation and the lateral movement of foreground occluders.

**A 3D arc through three reference views.** Start at A, pass through B, and end at C. In plan view, choose unit tangent vectors `d0,d1` at the start and end. Pick an interior parameter `0<q<1` and set `v=1−q`. Use cubic Bézier control points `A,A+h·d0,C−j·d1,C`. Solve the following equation for h and j.

```text
[3v²q·d0, −3vq²·d1] [h,j]ᵀ = B − (v³+3v²q)A − (3vq²+q³)C
```

Solve XY first. A quadratic through the three heights can supply Z. If the tangents are parallel, the solution gives negative lengths, or the path loops, adjust q and the tangents or use two curves with a shared tangent. B is a point on the path. A curve will rarely pass through B if you use it directly as a control handle. To make B editable in Blender, split the curve at q using de Casteljau's algorithm. Interpolate successive pairs of adjacent control points to obtain Q0..2, then R0..1, then B. Use R0 and R1 as the handles of the intermediate knot. This preserves the original tangent through the split.

### Map curve position to time

Sample the curve densely and accumulate chord lengths to create a monotonic lookup table `u → L(u)`. Given progress `s(t)`, invert `L(u)=s·total_length` to sample the position directly. Increase the sampling density until the camera position error is within tolerance for the intended output. The fraction of the path traveled at B is `L(q)/total_length`, which usually differs from q. With Follow Path, first compare Blender's evaluated positions with the target table. If the constraint already samples by distance, drive `offset_factor=s` directly to avoid reparameterizing the path twice.

For a short acceleration, a long cruise, and a short deceleration, let D be the total number of moving intervals. Allocate a intervals to acceleration and b to deceleration, with `a,b>0` and `a+b≤D`. Set `t=current_frame−start_frame` and `E=D−(a+b)/2`. With linear speed ramps, normalized displacement follows this piecewise function.

```text
t ≤ 0          0
0 < t < a      t² / (2aE)
a ≤ t ≤ D−b    (t−a/2) / E
D−b < t < D    1 − (D−t)² / (2bE)
t ≥ D          1
```

Cruising speed is `total_length·r/E`. For constant speed from start to finish, interpolate linearly. To blend in a local turn, clamp x to [0,1] and use `S(x)=6x⁵−15x⁴+10x³`. A full ease-in and ease-out at each intermediate waypoint brings the camera to a stop at every point.

### Control aim independently of position

- To look at a fixed target, start with `(target - eye).to_track_quat('-Z','Y')`. Specify a stable up direction for a near-vertical overhead shot. When crossing ±180°, unwrap the angles or keep adjacent quaternions in the same hemisphere.
- A linear target move from a near object to a distant object can produce a sudden pan near the camera. At each frame, calculate both targets' azimuth and elevation relative to the current camera position. Blend over time along the shortest angular difference. Control roll, inspect verticals in still frames, and assess turning speed in a low-resolution preview. If the camera move competes with the subject's action, bring the camera to a stop, slow its pan, and wait for the subject to settle before looking elsewhere.
- For a handheld shot at adult eye level, first build a stable path without vertical oscillation. Ease in a few millimeters of vertical motion in time with the gait, ease it out, and return to zero when walking stops. Avoid adding unrequested random roll, lens breathing, or shake. Follow the brief on zooming.

## 4. Keep the shot editable in Blender

1. In a project copy, keep positioning Empties, the animated camera, editable curves, and markers separate. Before reusing a camera, check its parent, parent inverse matrix, drivers, constraints, NLA tracks, and shared camera data. Duplicate the data-block before adjusting focal length independently. In older catalog projects, extending the timeline may trigger animation that rearranges furniture. Freeze the approved layout only in the new scene and retain the original actions.
2. For a 3D Bézier path, check both viewport and render resolution. Give a new, unparented camera a Follow Path constraint targeting the path. Enable Fixed Position and disable Follow Curve if you control aim separately. Zero any extra local offsets and check F1. Keep the path object at unit scale where possible to prevent compounded scaling. Keyframe the constraint's `offset_factor`, the camera's pan and tilt, and any required properties on the camera data-block.
3. Sparse keys can maintain continuous speed. For a Bézier key at frame f with value y and slope m per frame, set both handle types to FREE. Let `l,r` be one-third of the frame intervals to the preceding and following keys, respectively. Place the handles at `(f−l,y−ml)` and `(f+r,y+mr)`. Match slopes on either side of a pass-through point and set the slope to zero at both ends of a hold. Call `fc.update()` after editing. If orientation is a function of distance, the slope of an angular key per frame is `dangle/ds × ds/df`. Write angles in radians.
4. Inspect `owner.animation_data` first. With layered actions in the tested Blender 5.2 build, visit each layer and strip. Find the channel bag for `ad.action_slot` using `strip.channelbag(ad.action_slot)`, skip unsupported strips or empty results, and inspect `bag.fcurves`. Build the constraint data path with `constraint.path_from_id('offset_factor')`. Older versions may expose `action.fcurves`. Path progress usually belongs to the camera object. Focal length and focus distance usually belong to the camera data-block. An orbit may be animated on a parent Empty.
5. **Show the camera path.** Confirm the requested file, window, and scene. Preserve any unsaved work in other windows. Use an oblique overhead orthographic view in the upper 3D Viewport. Select the active camera and enable Overlays, Extras, and Motion Paths. Choose Object → Motion Paths → Calculate and use the scene frame range. For a crowded view, isolate the camera and reference walls or furniture in Local View, or enable In Front on the camera. Preserve final render visibility settings.
6. Open the Dope Sheet in the lower area and switch to the Action Editor. Expand the travel and orientation channels and press Home to frame the full range. Use the Graph Editor for speed and tangent adjustments. If keys are missing, check Only Show Selected, the current action slot, the camera data-block for lens keys, and the parent for inherited motion. Press Numpad 0 for camera view and disable Camera to View to avoid accidental changes. Motion paths are cached, so update them after edits. Edit path control points to change the route and F-curves to adjust timing.
7. For MCP interface operations, target the correct `window/screen/area/region` and use `bpy.context.temp_override` for operators. Reacquire editor areas after rearranging the layout. Background mode can prepare project data and instructions. To promise a ready-to-view workspace, save a copy, reopen it, and verify Load UI and the actual window. A temporary layout in a live session gives no assurance that the delivered file preserves it.

## 5. Inspect each frame and review the encoded shot

For routine checks, run [inspect_scene.py](../scripts/inspect_scene.py) with `--motion`. Inspect the frame poses, camera switches, possible holds, and peak values. To distinguish left and right pans or measure very small rotations, run the following code on a copy opened in background mode. It assumes an active scene with a perspective camera and consecutive frames. Each row gives the frame number, camera name, speed from the preceding frame in m/s, total angular speed and signed rightward pan rate in °/s, and focal length in mm. When the camera points nearly straight up or down, heading becomes unstable. Use screen landmarks and total angular speed in that case.

```python
import bpy, math
from mathutils import Vector

s = bpy.context.scene
fps = s.render.fps / s.render.fps_base
scale = s.unit_settings.scale_length  # Verify the real-world length of 1 BU in this file.
saved = (s.frame_current, s.frame_subframe)
prev = None
try:
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        assert s.camera is not None, f
        c = s.camera.evaluated_get(dg)
        M = c.matrix_world.copy()
        p = M.translation.copy() * scale
        q = M.to_quaternion().normalized()
        axis = q @ Vector((0, 0, -1))
        yaw = math.atan2(axis.x, axis.y)  # Positive from world +Y toward +X.
        if prev:
            p0, q0, y0 = prev
            dist = (p - p0).length
            u = tuple(float(x) for x in q)
            v = tuple(float(x) for x in q0)
            sign = 1 if sum(a*b for a,b in zip(u,v)) >= 0 else -1
            chord = math.sqrt(sum((a - sign*b)**2 for a,b in zip(u,v)))
            angle = 4 * math.asin(min(1, chord/2))
            pan = math.atan2(math.sin(yaw-y0), math.cos(yaw-y0))
            print(f, c.name, round(dist*fps,5), round(math.degrees(angle)*fps,4),
                  round(math.degrees(pan)*fps,4), round(c.data.lens,4))
        prev = (p, q, yaw)
finally:
    s.frame_set(saved[0], subframe=saved[1])
```

- **Discontinuities.** Plot linear and angular speed, focal length, and the subject's screen coordinates. Flag unexpected stops, reversals, spikes, and drift during holds. With a path constraint, `cam.location` can remain zero throughout the shot. Inspect the evaluated world matrix. Use `frame_set(integer_frame, subframe=fraction)` for finer samples around edits, thresholds, fast action, and the motion blur exposure interval.
- **Collisions.** Check the evaluated geometry using nearest-distance queries or a bounding volume hierarchy (BVH). Include the camera center and the corners and edges of the near clip rectangle. For a conservative test, enclose the rectangle in a sphere. For walking routes, scan vertically from near the floor to head height and cast downward floor rays along the centerline and on both sides. Reevaluate animated objects, instances, and modifiers as they change. Collision-free samples cannot rule out every collision between samples.
- **Visibility.** Cast a grid of rays from the near clip plane across the camera frame. Estimate coverage by the first visible surface and sample the silhouettes of important objects more densely. Record whether glass counts as an obstruction. Verify transmission, mirror reflections, transparency nodes, shadows, and depth of field in actual renders. If a ray misses on a sparse grid, inspect adjacent pixels and the corresponding frames.
- **Video.** Watch a low-resolution preview at the final aspect ratio and normal speed to judge the entire shot's pacing. Review the start and end, intermediate views, tightest passages, changes in occlusion, edits, and peaks of action. Fully decode the final encode and check duration, frame count, timestamps, audio tracks, color shifts, unexpected repeats during motion, drift during holds, and brightness jumps between adjacent frames. Evaluate intended holds and fades separately. For partial rerenders, cover the shutter interval and the full range affected by interpolation. Check adjacent-frame differences and continuous playback across both joins with the original footage.
