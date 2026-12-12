"""Deliberately flawed shot for qa_checks.py. Never open an input .blend."""
import math
from pathlib import Path
import sys

import bpy

if (not bpy.app.background or not bpy.app.factory_startup
        or bpy.data.filepath or bpy.data.is_dirty):
    raise RuntimeError("Requires a fresh factory background session")
out = Path(sys.argv[sys.argv.index("--") + 1])
if out.exists():
    raise FileExistsError(out)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 4
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
for frame, x in enumerate((-.08, -.08, .35, .35), 1):
    cam.location = (x, 0, 2)
    cam.rotation_euler.z = math.radians(30 if frame >= 3 else 0)
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
for name, z, scale in [("Product", 0, (.25,.25,.1)), ("Screen", 1, (1,1,.1)),
                       ("Wall", 2, (.05,.5,.3))]:
    bpy.ops.mesh.primitive_cube_add(location=(0,0,z))
    block = bpy.context.object
    block.name, block.scale = name, scale
bpy.ops.wm.save_as_mainfile(filepath=str(out))
