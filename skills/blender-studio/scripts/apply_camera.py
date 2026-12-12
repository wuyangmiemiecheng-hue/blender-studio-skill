"""Attach a fitted perspective camera to a new copy and verify Blender reprojection."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector


def verify(scene, camera, fit):
    width, height = fit["size"]
    drift = []
    for row in fit["points"]:
        q = world_to_camera_view(scene, camera, Vector(row["xyz"]))
        if not camera.data.clip_start <= q.z <= camera.data.clip_end:
            raise ValueError(f"Anchor outside camera clip range: {row['name']}")
        drift.append(math.dist([width*q.x, height*(1-q.y)], row["projected_uv"]))
    if not all(math.isfinite(e) for e in drift) or max(drift) > .05:
        raise ValueError("Blender reprojection differs by more than 0.05 px. Verify scene coordinates.")
    print("Maximum Blender projection drift (px)", max(drift))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not (bpy.app.background and bpy.app.factory_startup and bpy.data.filepath):
        parser.error("Use --background --factory-startup --disable-autoexec INPUT.blend")
    fit = json.loads(args.fit.read_text(encoding="utf-8-sig"))
    scene = bpy.context.scene
    if any(m.camera for m in scene.timeline_markers):
        parser.error("A timeline marker overrides the camera. Choose an unbound scene in a working copy.")
    camera = bpy.data.objects.new("Matched camera", bpy.data.cameras.new("Matched lens"))
    scene.collection.objects.link(camera)
    camera.data.sensor_fit = fit["sensor_fit"]
    camera.data.sensor_width = fit["sensor_width_mm"]
    camera.data.lens = fit["lens_mm"]
    camera.matrix_world = Matrix(fit["matrix_world"])
    scene.camera = camera
    r = scene.render
    r.resolution_x, r.resolution_y = fit["size"]
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.use_border = False
    r.use_crop_to_border = False
    bpy.context.view_layer.update()
    for selected in list(bpy.context.selected_objects):
        selected.select_set(False)
    bpy.context.view_layer.objects.active = camera
    camera.select_set(True)
    verify(scene, camera, fit)
    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=False)
    r.filepath = str(out / "frames" / "matched_")
    path = out / "aligned.blend"
    result = bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=True)
    if "FINISHED" not in result or not path.is_file():
        raise RuntimeError("Failed to save matching copy")


if __name__ == "__main__":
    main()
