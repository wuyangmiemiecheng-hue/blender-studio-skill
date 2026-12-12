"""Use with blender -b --factory-startup --disable-autoexec FILE --python-exit-code 1 -P inspect_scene.py -- --json OUT [--motion]."""
import argparse
from collections import Counter
import json
from math import atan2, degrees
from pathlib import Path
import statistics
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene_qa


def motion(scene, args, options):
    """Evaluate parents/constraints. A cut and a held frame both require editorial context."""
    frames = []
    findings = []
    old_frame, subframe, old_camera = scene.frame_current, scene.frame_subframe, scene.camera
    prev = None
    try:
        for frame in range(scene.frame_start, scene.frame_end + 1):
            scene.frame_set(frame)
            if not scene.camera:
                raise RuntimeError(f"No camera at frame {frame}")
            dg = bpy.context.evaluated_depsgraph_get()
            cam = scene.camera.evaluated_get(dg)
            mat = cam.matrix_world.copy()
            point, rot, _ = mat.decompose()
            lens = cam.data.lens
            row = dict(frame=frame, camera=scene.camera.name, xyz=list(point), quaternion=list(rot),
                       focal_mm=lens, shift=[cam.data.shift_x, cam.data.shift_y])
            if prev:
                delta = prev[1].rotation_difference(rot)
                angle = degrees(2 * atan2((delta.x**2 + delta.y**2 + delta.z**2)**0.5, abs(delta.w)))
                row.update(distance=(point - prev[0]).length, angle_deg=angle,
                           changed_camera=scene.camera.name != prev[2])
            if options:
                scene_qa.check_frame(scene, dg, cam, row, prev, args, findings)
            frames.append(row)
            prev = (point, rot, scene.camera.name)
    finally:
        scene.frame_set(old_frame, subframe=subframe)
        scene.camera = old_camera
    steps = [r for r in frames[1:] if not r["changed_camera"]]
    summary = dict(cuts=[r["frame"] for r in frames[1:] if r["changed_camera"]],
                   pose_hold_to=[r["frame"] for r in steps if r["distance"] < 1e-6 and r["angle_deg"] < 1e-4])
    for field in ("distance", "angle_deg"):
        if steps:
            peak = max(steps, key=lambda s: s[field])
            summary[field] = dict(median=statistics.median(r[field] for r in steps),
                                  peak=peak[field], peak_to=peak["frame"])
    result = {"summary": summary, "frames": frames}
    if options:
        result["qa"] = dict(options=options, findings=findings, passed=not findings)
    return result


def inspect(scene):
    r = scene.render
    missing = []
    unchecked = []
    for img in bpy.data.images:
        if img.packed_file or img.source in {"GENERATED", "VIEWER"}:
            continue
        if img.source != "FILE" or not img.filepath:
            unchecked.append(img.name)
        elif not Path(bpy.path.abspath(img.filepath, library=img.library)).is_file():
            missing.append(img.name)
    return dict(blender=bpy.app.version_string, scene=scene.name, scenes=list(bpy.data.scenes.keys()),
                engine=r.engine, scale_length=scene.unit_settings.scale_length,
                objects=dict(Counter(o.type for o in scene.objects)),
                camera=scene.camera.name if scene.camera else None, fps=r.fps / r.fps_base,
                frame_range=[scene.frame_start, scene.frame_end], step=scene.frame_step,
                resolution=[r.resolution_x, r.resolution_y], percentage=r.resolution_percentage,
                view_transform=scene.view_settings.view_transform,
                layers={v.name: v.material_override.name if v.material_override else None for v in scene.view_layers},
                packed_images=sum(bool(i.packed_file) for i in bpy.data.images),
                missing_file_images=missing, unchecked_images=unchecked,
                missing_libraries=[lib.name for lib in bpy.data.libraries if not lib.packed_file and
                                   not Path(bpy.path.abspath(lib.filepath, library=lib.parent)).exists()])


def main():
    if not bpy.app.background:
        raise SystemExit("Background only. Never run this through a live MCP session.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--motion", action="store_true", help="Evaluate every integer frame. May be slow with simulations.")
    scene_qa.add_scene_checks(parser)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.json.exists():
        raise FileExistsError(args.json)
    result = inspect(bpy.context.scene)
    options = scene_qa.scene_options(args, bpy.context.scene)
    if args.motion or options:
        result["motion"] = motion(bpy.context.scene, args, options)
        print("MOTION", result["motion"]["summary"])
    with args.json.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
    print("REPORT", args.json.resolve())
    if result["missing_file_images"] or result["missing_libraries"]:
        raise RuntimeError("Missing external files. See report.")
    if options and not result["motion"]["qa"]["passed"]:
        raise RuntimeError("Shot checks failed. See motion.qa.findings in report.")


if __name__ == "__main__":
    main()
