# One residential blockout, four camera views

Four residential photographs formed the brief. The first delivery included one editable project and four 4:5 portrait renders. The next two rounds focused on the bedroom. The dimensions and camera settings below come from versioned projects, build scripts, and checks made after reopening the files. The references lacked a complete floor plan and construction dimensions, so the measurements describe relationships within the model. Recalibrate scale, axes, and lighting against your own references.

## 1. Map four photographs to three sets

View 01 looks toward the foot of the bed, a narrow window, and a built-in desk. View 02 shows a garden window with a seat for two. View 03 looks from the stairs toward a niche at the end of a tall cabinet run. View 04 looks back at the island from the opposite side.

**Views 03 and 04 share the same island, faucet, drawers, tall cabinets, and overhead beam.** Match both cameras in a single kitchen and dining set. Keep the bedroom and living room separate until references establish how the rooms connect.

1. Create a metric scene with 1 BU = 1 m and the finished floor at Z=0. Give the bedroom, living room, and kitchen and dining area separate root collections. Within each, group architecture, fixed millwork, movable furniture, soft furnishings, exterior scenery, lights, and cameras into subcollections.
2. Build each room in local coordinates. In the original project, each room's top-level objects, cameras, and lights were parented to an Empty. The three roots sat at world X positions of 0, 60, and 120 m. This spacing simply kept the sets separate for editing. If you change the layout, apply the corresponding root transform once to the local coordinates in the tables.
3. Block out the shell, actual openings, and furniture envelopes first. Set up all four views to check occlusion. Assess 03 and 04 together before committing to the niche end panel and the long axis of the island. Test at low resolution with simple materials. Add panel construction, trim profiles, and textiles once the framing works.

## 2. Build V01 around the four views

All dimensions in the table are in millimeters. Clear heights come from rays cast up and down at each camera position to locate the ceiling and floor.

| View | Key dimensions in V01 | What to check in frame |
| --- | --- | --- |
| 01 · Bedroom | Clear height 2850. Desktop height 753, depth 581, thickness 31. Clear width below desk 1227. | The drape and sheer on the left occupy distinct depth planes. The desktop below the central narrow window meets the cabinet on the right. These dimensions document the proportions before correction. |
| 02 · Living room | Clear height 2800. Window opening width 1862, sill and head elevations 445 and 2319. Seat slab 1768 × 575 × 36, seat height 446. | Both end supports and the front edge of the window seat are legible. The tall door on the right stays in frame. The foreground sofa on the left and ottoman on the right leave a clear central aisle. |
| 03 · Stair-side niche | Clear height at camera 2840. Stair width 1220, 16 steps with 175.5 rise and 268 run. Niche clear width about 753, depth about 330. Shelf thickness 25, top elevation 921. | The handrail and treads on the left establish the change in level. On the right, the vase rests on the stone shelf at the end of the cabinet. The cabinet body continues behind the niche. |
| 04 · Island | Clear height at camera 2840. Countertop 3140 × 1080, top elevation 900, thickness 28. Seating length about 1100, recess about 340–360, stool height about 639, work aisle about 1460. | Show the seating recess at the near end. At the far end, make the relative positions of the sink, faucet, cooktop, hood, and rear work surface clear. |

**01 · Build the window before the desk.** Model the full depth of the opening, frame, sash, and wall piers. Extend the sill profile into the room and turn it along the right wall to form one continuous L-shaped slab. Add a narrow four-drawer unit and shelves on the right. Build the stool's woven seat, legs, and stretchers separately. Let the bedding and throw enter from the lower left and place a closed laptop on the desktop. In the first camera check, inspect the three intersections defined by the desk edge, sill, and curtain edge.

**02 · Give the window seat usable depth.** Position the front and back edges at local Y=−0.532 and 0.043 m. Add end supports, a rear cleat, and a lower stretcher, leaving an open space beneath the seat. Extend a narrow sill back to the glass. Add a center mullion, glazing beads, and handles to the double-sash window. Place a picture book at the right end of the seat. Layer foliage and a garden wall outside. Model the silhouettes of the reading lamp and ceiling fan and bring daylight in from the garden.

**03 · Locate the cabinet end from the stair profile.** Draw the stepped side profile and extrude the stair body. Model the treads, risers, landing, and handrail separately. Step 16 reaches an elevation of 2808 mm. Leave an open volume above the upper flight. The tall cabinet turns from the recessed niche on the end to doors facing the island. The overhead beam and air vent span both views. Set the bottom of the vase flush with the top of the stone shelf. Leave the niche free of strip lighting.

**04 · Check the same furniture from the reverse angle.** In the kitchen's local coordinates, the island spans X=−0.54 to 0.54 m and Y=−0.275 to 2.865 m. Build the top, underside, and inner and outer sidewalls from the rounded perimeter and the sink cutout profile. Model the basin separately. Locate the work-side drawers and seating-side cabinet body independently. Line the recessed area. Keep the objects, lighting, and exposure from view 03. Match the reverse camera before adding tableware, woven stools, and the hood filter.

## 3. Reconstruct the four cameras

V01 used perspective cameras with vertical sensor fit, a 36 mm sensor height, a level optical axis, and zero horizontal shift. Positions are in meters. Directions are rounded unit vectors along the optical axis in each room's local coordinates. Set the local rotation with `Vector(direction).to_track_quat('-Z', 'Y')`. Check the negative Y direction of the reverse angle in view 04.

| Frame | Local position XYZ | Optical axis XYZ | Lens / aperture | Vertical shift | Focus distance and target |
| --- | --- | --- | --- | --- | --- |
| 1 | (−0.669, −2.850, 1.300) | (0.1892, 0.9819, 0) | 35 mm / f/7.1 | +0.012 | 3.849 m · desk front edge and right-hand corner |
| 2 | (−0.626, −4.680, 1.250) | (0.1619, 0.9868, 0) | 35 mm / f/8 | −0.007 | 4.264 m · front edge of the window seat |
| 3 | (−2.290, −5.400, 1.400) | (0.3464, 0.9381, 0) | 38 mm / f/8 | −0.005 | 4.600 m · stone shelf and vase |
| 4 | (−2.200, 5.150, 1.380) | (0.5240, −0.8517, 0) | 32 mm / f/8 | −0.093 | 3.760 m · long edge of the island |

Place one timeline marker at each of frames 1–4 and bind the corresponding camera. In bpy, set `marker.camera = camera` after creating each marker. Call `scene.frame_set(i)` for every frame and read back `scene.camera`. Give each still a distinct output filename and return to frame 1 before saving. For a continuous animation, remove the camera bindings in a separate copy first and review any existing room visibility keyframes.

## 4. Keep materials legible in a clay render

Set grayscale values in the shader nodes. V01 used linear gray values of 0.65, 0.42, 0.55, 0.27, and 0.51 for walls, millwork, travertine, metal, and textiles respectively. Corresponding roughness values were 0.83, 0.55, 0.46, 0.37, and 0.91. For glass, use Fresnel to blend transparency with a soft reflection. This retains exterior depth, metal edges, and fabric detail. If you use a global gray material override, first check that the glazing still admits light.

- **Bedroom and living room.** In the first bedroom version, most light entered through the left window and sheer curtain, with weak fill from the narrow window. The living room used a 2.55 × 1.30 m area light at 2260 W aimed obliquely from the garden side, outside the frame. A second large exterior area light supplied 760 W.
- **Shared kitchen and dining set.** Four area lights served both cameras. The side window used 510 W, the far end 75 W, the entrance garden 90 W, and the narrow entrance window 145 W. The visible sconce remained off. Review both 03 and 04 after adjusting any light. An improvement in one view can flatten the shading inside the niche in the other.
- **Output.** Previews used 30% resolution and 14 samples. Finals were 1600 × 2000 RGB PNGs rendered in Cycles with a maximum of 128 samples, an adaptive threshold of 0.023, denoising, AgX Medium High Contrast, and exposure at 0 EV. Transfer light powers only to scenes with comparable scale, openings, glass, and materials.

## 5. Two rounds of bedroom revisions

Register the photograph and test render using the head and sill of the narrow window. Then inspect the desk corner and baseboard. Comparing the outer edges of the frame can be misleading when the original landscape photograph has been cropped to portrait.

| Revision | Evidence that changed the diagnosis | Model changes |
| --- | --- | --- |
| V01 → V02 | The desk area looked too wide, the window recess too shallow, and nearby branches filled the narrow window. | Shorten the front of the desktop from 1566 to 1036 mm. Embed 28 mm in the wall, leaving 1008 mm exposed. Reduce the clear width below from 1227 to 749 mm. Make the large left opening 1625 mm wide with a depth of 1279 mm to the rear glazing. Close the tall cabinet on the right with doors. Place a street backdrop about 28 m beyond the narrow window. |
| V02 → V03 | The desk width was close, but a 93 mm wall projection remained beside the curtain. In the reference, the baseboard ran diagonally to the desk corner and then horizontally behind the stool. | Build one continuous solid wall with the narrow window cut into it. In local plan coordinates, run the angled segment from (−460, 1640) to (−200, 1225) mm and continue straight. Miter the baseboard at the turn, using a height of about 44 mm and thickness of 7.5 mm. Raise the underside of the dropped ceiling above the window head from 2789 to 3119 mm. Adjust the curtain track, upper cabinet, and wall to match. |

In V02, the projected width of the desk front including the drawer unit divided by the projected width of the narrow opening was about 1.65. The reference estimate was 1.7. The two elements sit at different distances from the camera, so their physical width ratio would give a misleading result.

In V03, recut the single slab to follow the wall corner. Its top was at 753 mm, underside at 723 mm, overall front length 1054 mm, exposed depth 538 mm, and maximum sill depth 898 mm. Clearance from the wall corner to the side of the narrow drawer unit was approximately 787 mm. Move the stool 160 mm farther under the desk. Preserve the front line of the drawers and trim only the back of the cabinet to fit the new wall.

**Rematch camera 01.** V02 used position (−0.11, −3.45, 1.295) m, a 31 mm lens, and vertical shift −0.015. V03 used position (−0.20, −3.46, 1.33) m, direction (0.01494, 0.99989, 0), a 34.5 mm lens at f/7.1, vertical shift −0.013, and focus distance 4.155 m. Revise light transmission through the sheer. Set the key light behind the window to 2.60 × 2.75 m at 1950 W, with 520 W of side light and 45 W of secondary light at the narrow window. The old bedroom served as distant bounce geometry for the other cameras. Key its visibility by frame so it never appears alongside the revised geometry at frame 1.

## 6. Verify the revisions after reopening

| Check | Recorded result and scope |
| --- | --- |
| Floor beneath the camera | Downward rays from all four V01 camera positions hit the floor. In V03 the bedroom eye point was 1.33 m above the floor. This verifies only the sampled positions. |
| Sink | Cast downward from kitchen-local Z=0.96 m. At XY=(0.30, 1.035), the ray hit stone at Z=0.90 m. At XY=(0.11, 1.035), it hit the basin bottom at Z≈0.701 m. If both elevations match, check that the sink cutout passes through the slab. |
| Seating | At 0.50 m above the floor and Y=2.20 m, a ray from the edge at X=−0.54 m along +X hit the liner after 0.36 m. A second ray cast vertically down beneath the overhang hit the floor first. |
| Bedroom wall and light | The V03 wall mesh containing the window had zero nonmanifold edges. On a 512 × 640 linear EXR, rays identified the desktop and the wall below it. Median luminances from two 5 × 5 patches were 0.933 and 0.209, a local difference of about 2.16 EV. This result applies only to those two patches. |
| Unchanged areas | Compare V02 and V03 hierarchies, transforms, source meshes, evaluated geometry, materials, cameras, and lights across 192 living room objects and 555 kitchen and dining objects. Reopen both versions and render frames 2–4 at 256 × 320 on the CPU with 24 samples, seed 0, adaptive sampling off, and denoising off. Each of the three image pairs had zero differing pixels. Separate checksum comparisons confirmed that the earlier full-size images were intact. |

The checks cover only the documented geometry, images, and files. With no measured survey of the home, these three independent sets cannot establish the actual floor plan. Verify room connections before planning a continuous walkthrough. The briefs below apply to similar projects. Reproducing the original compositions requires the corresponding reference images.

## 7. Three production briefs

**Initial model**

> Build one editable Blender residential model for clay renders from the four photographs. Use frame 1 for the desk at the narrow bedroom window, frame 2 for the two-person window seat, frame 3 for the stair-side niche, and frame 4 for the reverse view of the island. Identify shared objects first. Use the same cabinet run, island, faucet, and window light for the last two cameras. Give each of the three sets its own local coordinates. Keep unverified room connections separate. Build the sill and corner desk as a single slab. Give the end niche real depth and support, cut the sink through the countertop, and leave knee clearance under the seating overhang. Retain distinct gray values for wood, stone, metal, and fabric and keep the glazing transparent. Test all four cameras, then deliver a project verified after reopening, four clean 1600 × 2000 PNGs without text, and a schedule of camera settings and inferred dimensions.

**First revision**

> Save a copy of the first version and revise only the bedroom. Align the reference at the narrow window. Shorten the desk area, deepen the left window recess, and complete the curtain track return, tall cabinet doors, and distant exterior view. Aim for a projected desk-front to narrow-window width ratio of about 1.7. Report the actual clear width under the desk separately. Keep the other three cameras and their lighting fixed. Provide matched detail crops at the same scale before and after the revision.

**Second revision**

> Continue from the previous version. Trace the baseboard beside the heavy drape to verify the wall line. Remove the separate projection and turn the angled wall under the desk. Cut the window into the same solid wall. Recut the desktop at the corner, keeping the top at 753 mm and the slab 30 mm thick. Resolve the concealed support and the back of the drawer unit. Check the ceiling clearance above the narrow window and coordinate the curtains, cabinet top, and daylight. Reopen the project to check the corner, desk underside, and window opening. Render low-resolution comparisons from the other three cameras with fixed settings and report the extent of the changes.
