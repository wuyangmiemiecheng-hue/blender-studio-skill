"""Add an editable camera and aim target to a fresh scene or a new copy of a .blend."""
import argparse
import json
from math import atan2, degrees, hypot, isfinite
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def read_config(path):
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))

    def integer(n, low, high):
        return type(n) is int and low <= n <= high

    def number(n):
        return type(n) in (float, int) and isfinite(n)

    if not isinstance(cfg, dict) or set(cfg) != {"fps", "resolution", "lens_mm", "end_frame", "waypoints"}:
        raise ValueError("Expected fps, resolution, lens_mm, end_frame and waypoints")
    size = cfg["resolution"]
    if not (isinstance(size, list) and len(size) == 2 and all(integer(n, 4, 65536) for n in size)):
        raise ValueError("resolution must be [width, height] in pixels (4–65536)")
    if not integer(cfg["fps"], 1, 240) or not integer(cfg["end_frame"], 2, 100000):
        raise ValueError("Use 1–240 fps and end_frame in 2–100000")
    if not number(cfg["lens_mm"]) or not 1 <= cfg["lens_mm"] <= 5000:
        raise ValueError("lens_mm must be in 1–5000")
    points = cfg["waypoints"]
    if not isinstance(points, list) or len(points) < 2:
        raise ValueError("Provide at least two waypoints")
    previous = 0
    for point in points:
        if not isinstance(point, dict) or set(point) != {"frame", "eye", "look_at"}:
            raise ValueError("Each waypoint needs frame, eye and look_at")
        if not integer(point["frame"], previous + 1, cfg["end_frame"]):
            raise ValueError("Waypoint frames must increase strictly, up to end_frame")
        previous = point["frame"]
        for key in ("eye", "look_at"):
            xyz = point[key]
            if not (isinstance(xyz, list) and len(xyz) == 3 and all(map(number, xyz))):
                raise ValueError(f"Frame {previous}: {key} must contain three finite coordinates")
    return cfg


def animate(obj, times, positions):
    # Cubic Hermite segments in frame time. Average adjacent directions and use
    # the harmonic mean speed to limit overshoot next to a short or slow leg.
    velocities = [(b-a)/(t1-t0) for a, b, t0, t1 in zip(positions, positions[1:], times, times[1:])]
    tangents = [Vector()]
    for a, b in zip(velocities, velocities[1:]):
        total = a.length + b.length
        tangents.append((a*b.length + b*a.length)/total if total else Vector())
    tangents.append(Vector())
    for frame, pos in zip(times, positions):
        obj.location = pos
        obj.keyframe_insert(data_path="location", frame=frame)
    ad = obj.animation_data
    if getattr(ad, "action_slot", None):
        curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    else:
        curves = ad.action.fcurves
    for curve in curves:
        axis = curve.array_index
        curve.extrapolation = 'CONSTANT'
        for i, key in enumerate(curve.keyframe_points):
            time, value, slope = times[i], positions[i][axis], tangents[i][axis]
            left = (time - times[i-1])/3 if i else 1
            right = (times[i+1] - time)/3 if i+1 < len(times) else 1
            key.interpolation = 'BEZIER'
            key.handle_left_type = key.handle_right_type = 'FREE'
            key.handle_left = (time-left, value-left*slope)
            key.handle_right = (time+right, value+right*slope)
        curve.update()


def build(scene, cfg):
    rig = bpy.data.collections.new("Studio - Camera path")
    scene.collection.children.link(rig)
    cam = bpy.data.objects.new("Path - Camera", bpy.data.cameras.new("Path - Lens"))
    cam.data.lens = cfg["lens_mm"]
    cam.data.clip_start = .04
    cam.data.display_size = .35
    target = bpy.data.objects.new("Path - Look at", None)
    target.empty_display_type = 'SPHERE'
    target.empty_display_size = .12
    target.show_in_front = True
    points = cfg["waypoints"]
    times = [point["frame"] for point in points]
    for obj, key in ((cam, "eye"), (target, "look_at")):
        rig.objects.link(obj)
        animate(obj, times, [Vector(p[key]) for p in points])
    track = cam.constraints.new('TRACK_TO')
    track.target, track.track_axis, track.up_axis = target, 'TRACK_NEGATIVE_Z', 'UP_Y'
    # Keep old cameras and markers in the copy, but do not let cuts override the shot.
    unbound = []
    for marker in scene.timeline_markers:
        if marker.camera:
            unbound.append(dict(frame=marker.frame, marker=marker.name, camera=marker.camera.name))
            marker.camera = None
    for frame in times:
        scene.timeline_markers.new(f"Path F{frame}", frame=frame)
    scene.camera = cam
    # The timeline otherwise opens on the previous camera's animation channels.
    bpy.context.view_layer.update()
    for selected in list(bpy.context.selected_objects):
        selected.select_set(False)
    bpy.context.view_layer.objects.active = cam
    cam.select_set(True)
    scene.use_preview_range = False
    scene.frame_start, scene.frame_end, scene.frame_step = 1, cfg["end_frame"], 1
    render = scene.render
    render.fps, render.fps_base = cfg["fps"], 1
    render.frame_map_old = render.frame_map_new = 100
    render.resolution_x, render.resolution_y = cfg["resolution"]
    render.resolution_percentage = 100
    render.pixel_aspect_x = render.pixel_aspect_y = 1
    render.use_border = render.use_sequencer = render.use_compositing = False
    render.filepath = "//frames/path_"
    return cam, target, unbound


def sample(scene, cam, target, cfg):
    keys = {p["frame"]: p for p in cfg["waypoints"]}
    frames = []
    for frame in range(1, cfg["end_frame"] + 1):
        scene.frame_set(frame)
        if scene.camera != cam:
            raise RuntimeError(f"Frame {frame}: unexpected camera switch")
        graph = bpy.context.evaluated_depsgraph_get()
        eye, rotation, _ = cam.evaluated_get(graph).matrix_world.decompose()
        aim = target.evaluated_get(graph).matrix_world.translation.copy()
        direction = aim-eye
        if direction.length < 1e-6 or abs(direction.normalized().z) > .99999:
            raise ValueError(f"Frame {frame}: coincident or vertical aim. Adjust eye or look_at.")
        forward = rotation @ Vector((0, 0, -1))
        if (forward-direction.normalized()).length > 1e-4:
            raise RuntimeError(f"Frame {frame}: camera missed target")
        if frame in keys:
            for key, value in (("eye", eye), ("look_at", aim)):
                if (value-Vector(keys[frame][key])).length > 1e-5:
                    raise RuntimeError(f"Frame {frame}: {key} did not reach waypoint")
        step = turn = 0.0
        if frames:
            step = (eye-prev_eye).length
            delta = prev_rotation.rotation_difference(rotation)
            turn = degrees(2*atan2(hypot(delta.x, delta.y, delta.z), abs(delta.w)))
        frames.append(dict(frame=frame, eye=list(eye), look_at=list(aim), forward=list(forward),
                           step=step, speed=step*cfg["fps"], turn_deg=turn))
        prev_eye, prev_rotation = eye, rotation
    scene.frame_set(1)
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--config", type=Path, required=True, help="JSON waypoint configuration")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not bpy.app.background or not bpy.app.factory_startup or bpy.data.is_dirty:
        parser.error("Use a separate background process with --factory-startup")
    cfg = read_config(args.config.expanduser())
    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=False)
    if not bpy.data.filepath:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    cam, target, unbound = build(scene, cfg)
    frames = sample(scene, cam, target, cfg)
    summary = dict(camera=cam.name, target=target.name, unbound_markers=unbound,
                   length=sum(r["step"] for r in frames), peak_speed=max(r["speed"] for r in frames),
                   peak_turn_deg=max(r["turn_deg"] for r in frames),
                   hold_frames=cfg["end_frame"]-cfg["waypoints"][-1]["frame"])
    report = json.dumps(dict(config=cfg, summary=summary, frames=frames), indent=2,
                        ensure_ascii=False, allow_nan=False)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(out / "camera-path.blend"), copy=True,
                                        relative_remap=True, compress=True)
    if 'FINISHED' not in result:
        raise RuntimeError("Unable to save camera path copy")
    (out / "camera-path.json").write_text(report + "\n", encoding="utf-8")
    print("CAMERA PATH", summary)


if __name__ == "__main__":
    main()
