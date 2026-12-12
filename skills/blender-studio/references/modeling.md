# Reconstruct an editable interior from references

Use the [parametric millwork components](joinery.md) for dimensioned cabinets, panels, rectangular door and window openings, and wall channels. If you can pair 3D landmarks with image pixels, use [camera matching and edge comparison](alignment.md) to check the view.

For a new build, work through the sections in order. For a revision, start with section 5 and return to the relevant steps. The [modeling case studies](modeling-cases.md) include construction details, a runnable L-shaped channel example, and revision histories with alternate designs.

## 1. Separate measurements from assumptions

| Source | Extract first | Common errors |
| --- | --- | --- |
| Dimensioned sketches and sections | Clear dimensions, finished faces, structural thicknesses, opening direction, elevation datum | Reading clear channel width as overall projection, or sill elevation as the underside of the slab |
| PDF floor plans, axonometric views, and photographs | File order and printed page numbers, adjacent walls, door swings, joint counts, corresponding corners on the same object | Selecting the wrong room, interpreting a reflection as a second room, or shifting the principal point by cropping |
| A single photograph or screenshot | Vertical edges, horizon, occlusion order, recognizable dimensions | Inferring a unique depth from one perspective view or mistaking a picture frame for a window |
| Existing Blender project | Units, active scene, shared objects, local coordinates, cameras, frames, visibility, drivers | Editing a shared mesh after copying a scene, or treating a furniture position keyed at one frame as permanent |

1. Preserve the original framing. Index the pages and review each full sheet before examining details. Check vector dimensions separately from embedded images. Record the crop rectangle when removing collage margins, titles, or phone UI. Number reference image revisions separately from project revisions.
2. Make a dimension schedule with at least the object, measurement endpoints, value and units, source, and affected elements. Distinguish explicit dimensions, calculated values, image estimates, and geometry inferred beyond the frame. Resolve conflicts by checking revisions, units, and clear versus rough dimensions. Ask for clarification only when an unresolved discrepancy affects the layout or required accuracy.
3. For new projects, a useful convention is metric units with 1 BU = 1 m, Z up, finished floor at Z=0, and a fixed wall corner as the local origin. For existing work, inspect `scene.unit_settings` and verify the scale against a known dimension. With a scale of `s` meters per Blender unit, convert millimeters using `mm / (1000*s)`. Displaying millimeters changes the readout only. Preserve the transform from room-local to world coordinates.
4. Without dimensions, choose a provisional scale reference such as floor-to-floor height and keep it adjustable. Cross-check it against independent clues such as door height, repeated panel widths, and seat height. For a plan, divide a known length by its pixel span. Check distances in two additional directions for resizing or scan distortion. A perspective image has different pixel scales at different depths.
5. For partial views, identify what the camera sees directly and what appears in reflections. Build independent sets if the evidence does not establish connections between rooms. For a continuous walk through doorways, confirm those connections and corridor dimensions before assembling the entire building.

## 2. Check the blockout through the camera

Build a continuous floor, the shell, actual openings, wall returns, and the bounding volumes of major furniture. Test front, oblique, and overhead views with neutral materials. Align wall bases, window frames, column corners, and cabinet reveals before adjusting pillows, props, or lighting.

### Match the camera

1. Mark corresponding points across the width and height of each reference and on several depth planes. Give fixed walls more weight than movable furniture. Reserve several clear corners for independent checks. When only one wall is visible, focal length and camera distance can compensate for each other. Record the range of plausible solutions.
2. If the verticals in the reference are parallel, start with a level camera. Set eye height, heading, focal length, and position, then recover the framing with `shift_y`. If the camera was actually pitched, preserve the corresponding vanishing point. Lock `sensor_fit`, sensor dimensions, pixel aspect ratio, and frame dimensions. Recalculate when switching between landscape and portrait.
3. For a custom fit, use least squares in an external Python environment. With a level camera, resolve the vector from the camera to a world point along the right, forward, and up unit vectors to obtain `r, d, z`. Use only points with `d > 0`. With square pixels and a top-left origin, approximate the projection as `u = cx + f_px*r/d` and `v = cy - f_px*z/d`. Lock scale and optimize position, yaw, focal length in pixels, and principal-point offset. A robust loss reduces the influence of indistinct edges. Reproject in Blender and convert the focal length to millimeters before entering it in the camera settings.
4. Compare same-size overlays and check an independent view. If all landmarks drift in one direction, check crop and lens shift. If the foreground aligns and the background drifts, revisit focal length and camera distance. For errors confined to one side, check wall corners and depth. Adjust furniture placement only when the discrepancy is confined to furnishings. Record the typical error for reliable points, the worst point, and its likely cause.

### Estimate a local move from a screenshot

Run this function in Blender with a world-space point, the configured scene, and a fixed camera. It returns continuous pixel coordinates in the full frame, measured from the top left. It supports standard perspective and orthographic cameras. It does not account for postproduction lens distortion or a cropped render region.

```python
from bpy_extras.object_utils import world_to_camera_view

def pixel(scene, camera, point):
    p = world_to_camera_view(scene, camera, point)
    if not camera.data.clip_start <= p.z <= camera.data.clip_end:
        return None
    render = scene.render
    scale = render.resolution_percentage / 100
    return (p.x * int(render.resolution_x * scale),
            (1 - p.y) * int(render.resolution_y * scale))
```

Convert the marked screenshot position to an output coordinate with `(x_mark - x_crop_left) / crop_width × output_width`. Let `u0` be the projected center of the subject's visible silhouette. Move the sample point a trial distance `h` along the wall and call the new projection `u1`. Estimate the required displacement as `h × (u_target - u0) / (u1 - u0)`. If the denominator is near zero, try another direction or check the camera. For larger moves, resample and iterate.

A projected point inside the frame can still be occluded. Verify the first surface hit with a render or a ray from the camera. For orthographic views, start each parallel ray at the position corresponding to its pixel.

## 3. Detail the assemblies

| Assembly | Modeling approach | Verification |
| --- | --- | --- |
| Shell, windows, stairs | Extrude the wall profile through each change of direction. Cut the openings and add returns, glazing beads, liners, frames, and glass. Leave the stairwell open in the floor slab. | Check thickness from the side and outside the doorway. Trace the wall line along the baseboard. Cast a ray down at each step to confirm a walking surface. |
| Millwork and stone | Establish sections and panel thicknesses before setting door reveals, toe kicks, trim, concealed supports, and light coves. Extrude continuous L- and T-shaped slabs from a single outline. | Cut sections through joints to check top and bottom elevations, contact area, and seams. Cut through the countertop before adding a sink basin with real depth. |
| Cabinet doors and drawers | Pivot each door at its hinge edge. Parent the front, pull, and trim to the same object. Keep liners and shelves with the cabinet body. Move drawers along the local depth axis. | Inspect the closed, half-open, and fully open positions. Check the swept volume and confirm that opposite-handed doors swing correctly. |
| Sofas and textiles | Loft rounded sections for seats and backs. Separate cushions, piping, and feet. Relate compression and sag to the supporting structure. Choose geometry or texture for fabric detail based on its size in the image. | Check low and backlit views for floating parts, intersections, hard creases, and repeated folds. Verify that moving the root carries seams, feet, and cushions together. |
| Exterior views and reflections | Use low-detail walls, trees, and sky to establish foreground, middle distance, and background. Extend the model to cover the mirror's field of view. Check the outlines of fixtures. | Check parallax and reflections from a second camera. Toggle light and glass visibility to isolate bright spots. Restore final settings before rendering again. |

**Keep revisions manageable.** Organize collections by room and system. Give furniture an independent root object and name each part by function. Parameterize panel thickness, bay count, clear gaps, and elevations. Calculate adjacent endpoints from the same datum. Build new meshes to their target dimensions and set bevel widths in real units. Nonuniform scaling can distort bevels.

Before applying scale, assess the impact on existing rigs, drivers, and shared meshes. Repeated hardware can use linked meshes. Check `obj.data.users` before changing one side. If scenes share the object itself, make the object independent and restore local references first. Duplicate its data and materials as needed.

## 4. Develop finishes and retain the clay render

- **Clay render.** Check massing, shadow gaps, and contact shadows. Use `material_override` on a separate view layer to preserve the source materials. Test windows, mirrors, and emissive surfaces first. A global override can make glass opaque gray. If necessary, replace only opaque surfaces in a separate copy or use dedicated layers. Document how to restore the finishes.
- **Materials.** Establish the veneer grain direction in panel-local space and set the real-world repeat length. Check end grain, long edges, corners, and adjacent doors separately. Tune large stone veining independently of surface microroughness. Keep photographed lighting and shadows out of the base color to avoid lighting them twice. Test textures at preview size, then check scale at the hero camera and in close-up.
- **Lighting.** Establish the main daylight openings and surfaces that return bounced light before adding local fixtures. Lock exposure and the view transform. Toggle one light at a time from the same camera to trace bright bands. For a quantitative comparison, select two regions of the same material in a linear EXR. Verify first hits, normals, and occlusion. Take median luminances `A, B > 0` and report local contrast as `log2(A/B)` stops. Record the sample locations. Two image regions cannot establish room-wide illuminance.

## 5. Revise a detail and reopen the project

1. Identify the revision and camera shown in the user's markup. If thumbnails are inconclusive, render candidate versions at the same aspect ratio and compare fixed corners, occlusions, and light bands. Record the source file, scene, frame, and target objects. Save a new version.
2. Separate permitted changes from elements that must remain fixed. Shared parents, modifiers, drivers, materials, lights, and scene visibility can propagate changes. Render before and after from a locked camera. Add a dedicated front or section view when useful.
3. Evaluate the frame with `scene.frame_set(frame)` and obtain the dependency graph for the relevant scene and view layer. For modified objects, measure evaluated geometry using `evaluated_get`, `to_mesh()`, and `matrix_world @ vertex.co`. Release it with `to_mesh_clear()`. Use bounding boxes for initial screening only. At close interfaces, check multiple sections, bidirectional rays, triangle intersections, and interior points. Record designed embedment, face contact, and unintended overlaps separately.
4. For closed solids, check for degenerate faces, nonmanifold edges, incorrect normals, and signed volume. Evaluate open surfaces such as curtains or thin sheets according to their intended use. Reopen the file and check the active camera, units, material links, external dependencies, and output scale. For unchanged views, lock the engine, device, version, samples, and random seed for a low-resolution comparison. Where devices produce numerical differences, review geometry and imagery together. Pixel identity across devices is not guaranteed.

## Example briefs

**Reconstruct from drawings and photographs**

> Build one editable living room from the attached PDF plan, axonometric view, and two site photographs. First list the page numbers, corresponding fixed edges, and inferred dimensions. Use the plan for layout and both photographs for camera matching and millwork details. If measurements are unavailable, use a provisional clear height of 2.80 m with a single scale control. Model walls with thickness, corners, mirror backing, light coves, cabinet doors, baseboards, freestanding furniture, and geometry visible in reflections. Match both views with neutral materials before developing finishes and lighting. Deliver a project verified after reopening, matched-view comparisons, a cutaway axonometric view, and a list of unresolved assumptions. If the photographs show different furniture layouts, explain how you preserved each one.

**Revise only the marked detail**

> Use the revision and oblique view in my markup. Preserve the camera, lighting, exposure, furniture, and other rooms. Extend only the inside edge of the right wall base up to the header. Align the back edge with the wood paneling and eliminate the ledge at seat height. Reopen the file and measure at the platform, above and below the seat, and under the header. Deliver a same-camera comparison and a front inspection view. List the objects that changed, the areas left untouched, and the clearances. Flag any conflict with the existing seat before making the change.
