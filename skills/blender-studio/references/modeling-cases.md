# Eight architectural modeling case studies

These cases draw on project revisions, build scripts, and verification records. They show how to infer dimensions, make a targeted change, and check the result. Except where identified as user-supplied dimensions, the values are model parameters, design assumptions, or image measurements. They are unsuitable for construction. Substitute your own dimensions in the example briefs.

| Design problem | Relevant cases |
| --- | --- |
| Clear versus overall dimensions, joint detailing | 1. Open-top wall channel · 2. Walnut kitchen and dining area |
| PDFs and photographs at different scales | 3. Mirrored living room · 4. Bedroom vanity |
| Successive residential revisions | 5. Window desk · 6. Kitchen breakfast nook |
| Retrofitting millwork and refining a marked detail | 7. Shared living room |
| Exploring a project on foot in Blender | 8. Two-story villa |

## 1. Turning a solid ledge into an open-top L-shaped wall channel

The first front view read as a solid ledge. A side sketch showed that the top had to remain open, with the wall forming the inner face of the channel. The user specified a clear width of 100 mm, a 20 mm outer lip, and a clear height of 80 mm. The base thickness was unspecified, so the model used a provisional 20 mm. With the lip at elevation 2500 mm, the channel floor sits at 2420 mm and the underside at 2400 mm. Overall projection is 120 mm and length is 3000 mm.

**Runnable section study.** Paste the code into a new, empty text block in Blender and run it, or save it as `channel.py` and check it with `blender -b --factory-startup --python-exit-code 1 -P channel.py`. The example adds a new collection to the current scene. The background check does not save a file. Use 1 BU = 1 m, with the face of the wall at Y=0, the channel projecting toward −Y, and X running along the wall.

```python
import bpy
import bmesh
from math import isclose

w, rim, h, base, top, length = [n / 1000 for n in (100, 20, 80, 20, 2500, 3000)]
depth, floor, bottom = w + rim, top - h, top - h - base
group = bpy.data.collections.new("Section study")
bpy.context.scene.collection.children.link(group)

def extrude(name, yz, expected):
    n = len(yz)
    vertices = [(x, y, z) for x in (-length/2, length/2) for y, z in yz]
    faces = [list(range(n)), list(reversed(range(n, 2*n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n+i, n+j, j))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        volume = bm.calc_volume(signed=True)
        if not all(e.is_manifold for e in bm.edges) or not isclose(
                volume, expected, rel_tol=1e-5, abs_tol=1e-7):
            raise ValueError((name, volume, expected))
        bm.to_mesh(mesh)
        print(name, "m3", volume)
    finally:
        bm.free()
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    return obj

extrude("Wall", [(0, 0), (0, 3), (.18, 3), (.18, 0)], 3 * .18 * length)
profile = [(0, bottom), (-depth, bottom), (-depth, top),
           (-w, top), (-w, floor), (0, floor)]
channel = extrude("Channel", profile, (depth * base + rim * h) * length)
channel["assumed_base_m"] = base
```

Check an orthographic side view and a high oblique view. Before beveling, the channel alone has a volume of approximately 0.012 m³. Measure the wall separately. Put clear dimensions in a dedicated annotation collection and hide it for final renders. When thickness changes, recalculate from the elevation datum. Scaling the entire section would also change the clear height.

> Revise only the continuous wall channel. Keep the original wall and the top elevation of the outer lip. Follow my side view to build the upward-facing opening. Show how the clear dimensions translate into overall dimensions and list the assumed base thickness separately. Deliver independently selectable wall and channel objects, a dimensioned side view, and an unobstructed oblique view. Verify the section and volume.

## 2. Closing the dark gap between two work surfaces in a walnut kitchen

The finished stone countertop, assumed to be 900 mm high, served as the visual scale reference. The long table measured approximately 2483 × 1177 mm with its top at 780 mm. Initially a thin support was the only element in the dark band below the slim tea counter. The markup called for a continuous wood member spanning the full depth of the joint.

- Model the upper filler as a separate, clearly named part measuring 625 × 805 × 80 mm. Its underside at Z=780 mm bears on the table. Its top at Z=860 mm meets the underside of the light-colored slab. Run the walnut grain horizontally across the width.
- Check below the tabletop separately. Add a packing strip between the top of the low cabinet and the underside of the tabletop, spanning elevations 722–739 mm. Finish the top edge of the doors independently. The two gaps serve different purposes and require separate measurements.
- Use one model for the overall view, dining elevation, high oblique view, and joint detail. Reopen the file and compare object references across all four scenes. Measure the elevation differences where the upper filler meets the adjacent planes. This project used a numerical tolerance of 0.2 mm and also checked for physical contact across the overlapping footprints.

> Keep the countertop height, original camera, and all other materials. Replace the marked dark band with solid, continuous walnut trim that fits the full width and depth of the joint. Run the grain across the front and retain editable bevels. Add a detail camera to show both contact faces and the packing strip above the base cabinet. Include before and after renders from the original camera.

## 3. Matching five views of a living room with a mirrored wall

The catalog supplied two landscape images, two portrait details, a plan, and an axonometric view. Establish the two adjacent primary walls first. In each image, mark the center of the mirror, wall panel joints, shelf ends, bookcase uprights, and baseboard. Assuming a clear height of 2.80 m, the reconstructed mirror wall measured approximately 7.07 m long and the room approximately 8.90 m deep. The principal panels were about 936 mm wide, with a shorter panel at the corner. On the adjacent wall, a 2.49 m central wood panel and four display bays distributed across the two sides established the rhythm.

Project the front and back edges of the shelf independently. In this case the resulting footprint was approximately 3.47 × 0.41 m. The round mirror measured about 1.48 m across the outside of its frame. Separate the shelves, uprights, shadow gaps, aluminum channels, light strips, and mirror backing. Use actual scene reflections and extend the architectural shell beyond the frame wherever the mirror can see it.

**Two exceptions for stills.** Movable furniture changed position between photographs. The stills project keyed each furniture arrangement by frame while sharing the fixed millwork. One detail camera also used an adjusted near clipping plane to see past a foreground sofa. Before animating a continuous move, choose a single furniture layout, clear camera-cut markers, and restore normal clipping. Check the physical clearance between camera and sofa. Move the camera or revise the route first if the view no longer works.

Reopen the file and confirm that the scenes reference the same shelving. Measuring the evaluated child objects gave the L-shaped sofa an overall envelope of approximately 4.82 × 4.42 × 0.74 m. Control the visibility of both walls and the ceiling separately for the cutaway axonometric view so the main scene remains intact.

## 4. Building one set of bedroom millwork for three photographs

The visual scale references were a 4.25 m vanity wall, a 2.91 m ceiling height, and a round mirror approximately 904 mm in outside diameter. The front view established panel joints and the mirror center. The wardrobe side view established cabinet depth and corner geometry. The portrait view behind the partition established the floating cabinet, headboard, and partition thickness. Preserve each original aspect ratio and match the three views individually.

1. Separate the wood paneling, three base cabinet bays, vertical panels, drawer reveals, thin stone slab, lower metal trim, and solid-wood desk edge. Revolve a profile to vary the mirror frame thickness. Add piping and stitching for close views.
2. Divide each wardrobe front into a lower panel, a pull strip, and an upper panel. Parent all three to one hinge axis per leaf. The example used eight independent hinge axes. Give the display niche visible depth at the oak sides, back, recessed toe kick, and overhead light cove.
3. Model both faces of the partition. Locate the wall-mounted cabinet and light cove from the same wall. Save a separate copy before preparing the clay render. Retain the wood, mirror, and light-strip materials. Spot-check all three cameras for gaps in side views and verify that the textures are packed.

> Reconstruct the vanity front, wardrobe side, and back of the partition in one bedroom. Match the cameras using wall width, mirror diameter, and door divisions. Then detail panel thickness, the leather frame, floating cabinet, and light cove for close inspection. Give every door its own hinge axis. Save a separate clay render version for an orbit shot and explain how to restore the original materials.

## 5. Tracing an oversized desk back to a change in the wall line

The four views showed a bedroom desk, a two-person window seat, a stair-side display niche, and a kitchen island. The last two shared a kitchen and dining set. Without a complete plan, the bedroom and living room remained independent sets. Switch between the kitchen cameras and confirm that the island slab, faucet, and drawers are the same objects. A downward ray through the sink opening hit the basin at 701 mm above the floor. The adjacent stone surface was at 900 mm. A horizontal probe 500 mm above the floor confirmed a 360 mm recess on the seating side.

In V01 the clear width beneath the bedroom desk was 1227 mm. V02 reduced it to 749 mm. The ratio of projected desk width to projected narrow-window width reached approximately 1.65, close to the reference estimate of 1.7. A conspicuous wall return remained. Following the baseboard beside the curtain revealed the problem. V03 removed a separate projection about 93 mm wide and replaced it with a continuous angled wall containing the window opening. The ends of the angled segment differed by 260 mm laterally and 415 mm in depth. The baseboard was mitered at the corner. The wall above, curtain track, and cabinet trim extended to meet the new line.

In V03 the sill and desktop formed one 30 mm slab. The top was at 753 mm and the underside at 723 mm, with about 787 mm clear between the wall corner and the drawer unit side. Check the window wall for nonmanifold edges. Lock the other three cameras for low-resolution regression renders. Even independent sets can affect one another through bounced light. If necessary, assign background collections by camera and document their visibility rules.

## 6. Revising a kitchen window nook without carrying over a discarded design

| Revision | Starting point and change | Verification |
| --- | --- | --- |
| V02 | Create a separate shot scene from the original kitchen. Add a raised platform, a continuous T-shaped sill and table, and cantilevered seats on both sides. | Table and seat heights above the platform are 735 and 450 mm respectively. The cup rests on a solid surface. The table's rear edge stops 30 mm short of the glass. |
| V03 | Unify the white side walls and header. Set the clear opening to 2020 mm wide and 275 mm deep. Raise the platform to 160 mm. | Raise the table and seats with it. Check elevations from the front and the wood panel setback from an angle. Retain the niche on one side. |
| V04 | Test projecting piers and a recessed step with a clear width of 1900 mm. | Use this branch only to assess occlusion at the wall base. Later versions discard this outline. |
| V05 | **Return to V03, the version shown in the user's markup.** Extend only the area below the right seat inward by 90 mm, from the platform at 160 mm to the seat underside at 548 mm. | In the same camera view, the wall base shifts approximately 34 px. The head of the opening and the opposite side stay fixed. |
| V06 | Carry the new right-hand line continuously up to the header. | Confirm there is no horizontal ledge at seat height. Check the gaps from the rear edge of the wall to the paneling and the end of the seat. |
| V07 | Mirror the right side across the centerline to form the left side. | Each side is 920 mm from center. Clear width is 1840 mm, consistent with 2020 − 2 × 90. |

The near side naturally appears larger in an oblique view. Check symmetry in section, level lines in a front view, and occlusion from the original oblique camera. Preserve the near-side dimensions when the apparent difference is consistent with perspective. If a bright rectangle appears outside the window, identify the screenshot revision first. Switch off individual lights and trace the affected pixels to the first surface beyond the glass. In this case the outline came from an area light in an earlier version.

> Find the baseline that matches my latest markup. Mirror the full-height white wall on the right to the left, keeping the original one-sided niche, table, seats, exterior view, and camera push-in. Deliver four images covering the front view, the original oblique view, and the first and last frames of the move. Report the distance from each side to center, the clear opening width, and how the wall bases meet the step. Keep unrequested design experiments separate.

## 7. Retrofitting a shared living room and checking spacing in two views

The original cabinet had doors with circular and arched openings. Model the actual cutouts, compartments behind them, shelves, and hinges separately. Drive six doors with a single 0–1 control. Verify near-zero angles in the closed view. In the open view, inspect evaluated door angles and any obstruction of the openings.

A later revision returned the cat hideaway to the full-height cabinet by the window. Keep the divider between the enclosed compartment with a round entrance and the adjacent open bay. Remove the extra low cabinet. Attach the four steps directly to the flat wall and preserve the original side table and vase.

The close-up and wide view share one three-tier wall-mounted scratching board. Use the image markup to solve for displacement along the wall. With the wide camera locked, shift the whole assembly 176 mm to the right. Keep its height and dimensions and the previous sofa length. Fine-tune the close-up camera for composition. In the two finished images, each 2160 px wide, the projected gap from the right edge of the armrest to the left edge of the board measured approximately 279 px and 61 px respectively. The different amounts of negative space come from two views of the same geometry. See the [projection adjustment method](modeling.md).

## 8. Delivering a two-story villa for first-person navigation in Blender

Clarify how the user wants to explore the model. For someone who wants to stop and turn freely inside Blender, deliver a perspective viewport saved at the intended starting position. Keep preset cameras for reviewing compositions. Save a separate walkable copy to protect the original project.

1. **Check the route.** Compare exterior walls, stair openings, double-height spaces, and the courtyard against both floor plans. Open doors along the route and check the space occupied by leaves, handles, and furniture. For a preliminary check, project each floor and its obstacles onto a grid. Shrink the usable area by the proposed walking radius and test connectivity between rooms. This case used 50 cells per meter and a 0.20 m radius for virtual navigation screening only. Cast downward rays to measure each tread and check the floor opening independently.
2. **Set the starting view.** Set the viewport to `PERSP`, unlock the camera, and define the eye point and a unit forward vector. Blender stores the viewport orbit center. Use `view_rotation = forward.to_track_quat('-Z', 'Y')`, `view_distance = 1.0`, and `view_location = eye + forward * view_distance`. Reopen the file and extract the eye point from the inverse view matrix. A background window may have zero dimensions. Maximize the viewport in the live interface.
3. **Test viewport performance.** For speed, combine Solid shading, Flat lighting, and Texture color with baked textures. For close inspection, use Material Preview with Scene Lights and Scene World enabled. Refine cabinet edges, upholstery, and floor joints. Assess initial shader compilation, movement after warm-up, quick turns, and close approaches to the kitchen separately. Script callback frequency does not measure displayed frame rate.
4. **Walk the route.** Open the project, move the cursor over the 3D Viewport, and choose **View → Navigation → Walk Navigation** or search for **Walk Navigation** with F3. With the default keymap, use WASD to move, the mouse to turn, Enter to confirm the position, and Esc to return to the start. Follow the active keymap hints for gravity and vertical movement. Test crossing the threshold, entering the kitchen, turning, canceling, and confirming. Check the stairs and second floor separately. If you could verify only geometry or the starting view, say so explicitly.

> I want to walk from outside the entrance through the living room and kitchen and up the stairs in Blender. Preserve the high-quality original and save a separate interactive copy. Prioritize clear routes and usable stairs while retaining cabinet fronts, countertop edges, and baseboards for close inspection. Save the entrance as the default perspective view. Explain how to start and exit Walk Navigation. Distinguish routes you actually walked from areas checked only in geometry and finishes inferred from the references.
