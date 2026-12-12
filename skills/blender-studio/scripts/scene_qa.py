"""Optional shot checks. Importable outside Blender for the video range checks."""
import argparse
from math import isfinite


def positive(text):
    value = float(text)
    if not isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("Expected a finite positive number")
    return value


def frame_range(text):
    try:
        a, b = map(int, text.split(":"))
    except ValueError:
        raise argparse.ArgumentTypeError("Expected START:END")
    if b < a:
        raise argparse.ArgumentTypeError("END precedes START")
    return a, b


def add_ranges(parser):
    parser.add_argument("--moving", action="append", type=frame_range, default=[],
                        metavar="START:END", help="Require movement between frames in range (repeatable)")
    parser.add_argument("--allow-hold", action="append", type=frame_range, default=[],
                        metavar="START:END", help="Exempt holds ending in this range (repeatable)")


def check_ranges(args, start, end):
    if args.allow_hold and not args.moving:
        raise ValueError("--allow-hold requires --moving")
    for a, b in args.moving + args.allow_hold:
        if a < start or b > end:
            raise ValueError(f"Range {a}:{b} outside {start}:{end}")
    if any(a == b for a, b in args.moving):
        raise ValueError("--moving requires at least two frames")


def must_move(args, frame):
    return (any(a < frame <= b for a, b in args.moving)
            and not any(a <= frame <= b for a, b in args.allow_hold))


def add_scene_checks(parser):
    add_ranges(parser)
    parser.add_argument("--max-step-m", type=positive, help="Maximum translation per step, metres")
    parser.add_argument("--max-turn-deg", type=positive, help="Maximum rotation per step, degrees")
    parser.add_argument("--clearance-m", type=positive, help="Check eye clearance and segment crossings")
    parser.add_argument("--subject", action="append", default=[], help="Mesh object name (repeatable)")
    parser.add_argument("--min-visible", type=positive, help="Required visible fraction per subject, default 0.5")


def scene_options(args, scene):
    check_ranges(args, scene.frame_start, scene.frame_end)
    if args.min_visible is not None and (not args.subject or args.min_visible > 1):
        raise ValueError("--min-visible requires --subject and a value in (0, 1]")
    for name in args.subject:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "MESH":
            raise ValueError(f"Expected a mesh object in the active scene: {name}")
    if not (args.moving or args.max_step_m or args.max_turn_deg or args.clearance_m or args.subject):
        return None
    return dict(moving=args.moving, allow_hold=args.allow_hold, max_step_m=args.max_step_m,
                max_turn_deg=args.max_turn_deg, clearance_m=args.clearance_m,
                subjects=args.subject, min_visible=(args.min_visible or 0.5) if args.subject else None)


def nearest_surface(dg, eye, radius):
    """Use a world-space BVH only for mesh instances with overlapping bounds."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    best = None
    for inst in dg.object_instances:
        obj = inst.object
        if obj.type != "MESH" or not inst.show_self or not obj.data.polygons:
            continue
        matrix = inst.matrix_world
        corners = [matrix @ Vector(v) for v in obj.bound_box]
        if any(min(c[i] for c in corners) > eye[i] + radius or
               max(c[i] for c in corners) < eye[i] - radius for i in range(3)):
            continue
        tree = BVHTree.FromPolygons([matrix @ v.co for v in obj.data.vertices],
                                    [tuple(p.vertices) for p in obj.data.polygons])
        _, _, _, distance = tree.find_nearest(eye, radius)
        if distance is not None and distance < radius:
            radius = distance
            best = (obj.name, distance)
    return best


def visibility(scene, dg, cam, obj, grid=9):
    """Sample the full projected target, including parts outside the camera gate."""
    from mathutils import Vector

    if cam.data.type != "PERSP":
        raise ValueError("--subject requires a perspective camera")
    pose = cam.matrix_world.normalized()
    to_cam = pose.inverted() @ obj.matrix_world
    corners = [to_cam @ Vector(c) for c in obj.bound_box]
    if any(-c.z <= cam.data.clip_start for c in corners):
        return dict(ratio=0, reason="bounds behind or crossing near clip")
    x, y = zip(*[(p.x / -p.z, p.y / -p.z) for p in corners])
    gx, gy = zip(*[(p.x / -p.z, p.y / -p.z) for p in cam.data.view_frame(scene=scene)])
    inv = obj.matrix_world.inverted()
    seen = hits = 0
    blockers = {}
    for j in range(grid):
        v = min(y) + (max(y)-min(y)) * (j+0.5) / grid
        for i in range(grid):
            u = min(x) + (max(x)-min(x)) * (i+0.5) / grid
            direction = pose.to_3x3() @ Vector((u, v, -1))
            origin = pose.translation + direction * cam.data.clip_start
            hit, point, _, _ = obj.ray_cast(inv @ origin, inv.to_3x3() @ direction)
            if not hit:
                continue
            hits += 1
            if not (min(gx) <= u <= max(gx) and min(gy) <= v <= max(gy)):
                reason = "outside frame"
            elif -(to_cam @ point).z > cam.data.clip_end:
                reason = "beyond far clip"
            else:
                first = scene.ray_cast(dg, origin, direction)[4]
                if first == obj.original:
                    seen += 1
                    continue
                reason = first.name if first else "no scene hit"
            blockers[reason] = blockers.get(reason, 0) + 1
    if not hits:
        return dict(ratio=0, reason="no target samples")
    return dict(ratio=seen/hits, seen=seen, samples=hits, blocked_by=blockers)


def check_frame(scene, dg, cam, row, prev, args, findings):
    def flag(kind, **data):
        findings.append(dict(frame=row["frame"], kind=kind, **data))

    scale = scene.unit_settings.scale_length
    eye = cam.matrix_world.translation.copy()
    same = prev and not row["changed_camera"]
    if same:
        distance = row["distance"] * scale
        if must_move(args, row["frame"]) and distance < 1e-6:
            flag("translation_hold", step_m=distance)
        if args.max_step_m and distance > args.max_step_m:
            flag("step_jump", step_m=distance)
        if args.max_turn_deg and row["angle_deg"] > args.max_turn_deg:
            flag("turn_jump", angle_deg=row["angle_deg"])
    if args.clearance_m:
        near = nearest_surface(dg, eye, args.clearance_m / scale)
        if near:
            flag("low_clearance", object=near[0], distance_m=near[1]*scale)
        if same and row["distance"] > 1e-8:
            delta = eye - prev[0]
            hit, point, _, _, obj, _ = scene.ray_cast(dg, prev[0], delta, distance=delta.length)
            if hit:
                flag("path_crossing", object=obj.name, xyz=list(point))
    if args.subject:
        row["visibility"] = {}
        for name in args.subject:
            sample = visibility(scene, dg, cam, scene.objects[name].evaluated_get(dg))
            row["visibility"][name] = sample
            if sample["ratio"] < (args.min_visible or 0.5):
                flag("subject_visibility", subject=name, **sample)
