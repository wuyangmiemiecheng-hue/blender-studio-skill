"""Millimetre assembly planner, also runnable in factory-background Blender."""
import argparse
import json
from math import isfinite, radians
from pathlib import Path
import sys

COLORS = {"lime": (.78, .73, .64), "oak": (.38, .19, .085), "stone": (.60, .53, .43),
          "shadow": (.085, .048, .026), "sage": (.20, .32, .285)}
FIELDS = {"wall": {"size", "opening"}, "panel": {"size"},
          "channel": {"length", "clearance", "rim", "base"},
          "cabinet": {"size", "bays", "panel", "shelves", "doors", "gap"}}


def numbers(values, count, positive=True):
    if not isinstance(values, list) or len(values) != count or any(
            type(v) not in (int, float) or not isfinite(v) or (positive and v <= 0) for v in values):
        raise ValueError(f"Invalid dimensions or coordinates: {values}")
    return values


def parts(c):
    """Boxes use the minimum XYZ corner in local space. Y is positive into the wall."""
    kind = c["kind"]
    unknown = c.keys() - FIELDS[kind] - {"id", "kind", "at", "yaw", "finish"}
    if unknown:
        raise ValueError(f"Unknown {kind} keys: {unknown}")
    if kind == "channel":
        length, rim, base = numbers([c["length"], c["rim"], c["base"]], 3)
        width, height = numbers(c["clearance"], 2)
        yield "Bottom", [0,-width-rim,0], [length,width+rim,base], "oak"
        yield "Lip", [0,-width-rim,base], [length,rim,height], "oak"
        return
    w, d, h = numbers(c["size"], 3)
    if kind == "panel" or (kind == "wall" and "opening" not in c):
        yield "Solid", [0,0,0], [w,d,h], "lime" if kind == "wall" else "oak"
    elif kind == "wall":
        x, z, a, b = numbers(c["opening"], 4, False)
        if min(x,z) < 0 or min(a,b) <= 0 or x+a > w or z+b > h or (a == w and b == h):
            raise ValueError("opening [left, sill, width, height] must leave some wall")
        if x:
            yield "Left", [0,0,0], [x,d,h], "lime"
        if x+a < w:
            yield "Right", [x+a,0,0], [w-x-a,d,h], "lime"
        if z:
            yield "Apron", [x,0,0], [a,d,z], "lime"
        if z+b < h:
            yield "Head", [x,0,z+b], [a,d,h-z-b], "lime"
    else:
        bays, shelves, doors = c.get("bays",1), c.get("shelves",0), c.get("doors",False)
        if (type(bays) != int or not 1 <= bays <= 64 or type(shelves) != int or
                not 0 <= shelves <= 64 or type(doors) != bool):
            raise ValueError("Use 1–64 bays, 0–64 shelves and a boolean doors")
        t, gap = numbers([c.get("panel",18), c.get("gap",3)], 2)
        front = t if doors else 0
        depth = d-front-t
        inner = (w-(bays+1)*t)/bays
        clear = (h-(shelves+2)*t)/(shelves+1)
        face = (w-(bays+1)*gap)/bays
        if min(depth,inner,clear) <= 0 or (doors and min(face,h-2*gap) <= 0):
            raise ValueError("Insufficient room for panels or gaps")
        yield "Back", [0,d-t,0], [w,t,h], "shadow"
        for i in range(bays+1):
            yield f"Side.{i}", [i*(inner+t),front,0], [t,depth,h], "oak"
        for i in range(bays):
            for j in range(shelves+2):
                yield f"Deck.{i}.{j}", [t+i*(inner+t),front,j*(clear+t)], [inner,depth,t], "oak"
            if doors:
                yield f"Door.{i}", [gap+i*(face+gap),0,gap], [face,t,h-2*gap], "sage"


def plan(spec):
    if not isinstance(spec, dict) or set(spec) != {"components"} or not isinstance(spec["components"],list):
        raise ValueError("Expected components array")
    items, names = [], set()
    for c in spec["components"]:
        name = c["id"]
        if not isinstance(name,str) or not name.strip() or name in names or len(name.encode()) > 40:
            raise ValueError("Use short, unique component names")
        names.add(name)
        numbers(c["at"],3,False)
        numbers([c.get("yaw",0)],1,False)
        for label, pos, dims, finish in parts(c):
            finish = c.get("finish",finish)
            if finish not in COLORS:
                raise ValueError(f"Unknown finish {finish}")
            items.append(dict(component=name, part=label, origin_mm=c["at"], yaw=c.get("yaw",0),
                              corner_mm=pos, size_mm=dims, finish=finish))
    if not items:
        raise ValueError("Empty assembly")
    return items


def build(scene, items):
    import bpy
    root = bpy.data.collections.new("Joinery")
    scene.collection.children.link(root)
    mats, groups = {}, {}
    unit = .001 / scene.unit_settings.scale_length
    for row in items:
        key, finish = row["component"], row["finish"]
        if key not in groups:
            parent = bpy.data.objects.new(key, None)
            root.objects.link(parent)
            parent.location = [v*unit for v in row["origin_mm"]]
            parent.rotation_euler.z = radians(row["yaw"])
            parent.empty_display_size = 70*unit
            groups[key] = parent
        if finish not in mats:
            mat = bpy.data.materials.new("Joinery / " + finish)
            mat.diffuse_color = (*COLORS[finish],1)
            if bpy.app.version < (5,0,0):
                mat.use_nodes = True
            shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .58
            mats[finish] = mat
        name = key + "." + row["part"]
        data = bpy.data.meshes.new(name)
        x,y,z = [v*unit/2 for v in row["size_mm"]]
        corners = [(a,b,k) for k in (-z,z) for a,b in ((-x,-y),(x,-y),(x,y),(-x,y))]
        data.from_pydata(corners, [], [(3,2,1,0),(4,5,6,7)] +
                         [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
        data.update()
        data.materials.append(mats[finish])
        obj = bpy.data.objects.new(name,data)
        root.objects.link(obj)
        obj.parent = groups[key]
        obj.location = [p*unit+a for p,a in zip(row["corner_mm"],(x,y,z))]
        obj["nominal_size_mm"] = row["size_mm"]
        bevel = obj.modifiers.new("Edge radius", "BEVEL")
        bevel.width = min(1.2*unit, min(x,y,z)*.25)
        bevel.segments = 3
        bevel.harden_normals = True
        row["object"] = obj.name
    return root


def plate(scene, root):
    """Frame the generated assembly, leaving real materials and bevels editable."""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    bounds = [o.matrix_world @ Vector(c) for o in root.objects if o.type=='MESH' for c in o.bound_box]
    lo, hi = (Vector(fn(axis) for axis in zip(*bounds)) for fn in (min,max))
    center = (lo+hi)/2
    span = (hi-lo).length
    cam = bpy.data.objects.new("Axonometric",bpy.data.cameras.new("Survey"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.clip_start = span/1000
    cam.data.clip_end = span*10
    cam.location = center + Vector((.50,-1,.36))*span
    cam.rotation_euler = (center-cam.location).to_track_quat('-Z','Y').to_euler()
    local = [cam.rotation_euler.to_matrix().transposed() @ (p-center) for p in bounds]
    cam.data.ortho_scale = 2.22*max(max(abs(p.x),1.5*abs(p.y)) for p in local)
    for i, (offset,power) in enumerate([((-.55,-.6,1), 46), ((.6,-.25,.32),10)]):
        data = bpy.data.lights.new("Softbox",'AREA')
        data.energy = span**2*power
        data.size = span*.68
        light = bpy.data.objects.new(f"Softbox {i+1}",data)
        scene.collection.objects.link(light)
        light.location = center + Vector(offset)*span
        light.rotation_euler = (center-light.location).to_track_quat('-Z','Y').to_euler()
    scene.world = bpy.data.worlds.new("Daylight")
    if bpy.app.version < (5,0,0):
        scene.world.use_nodes = True
    background = next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND')
    background.inputs["Color"].default_value = (.8,.78,.72,1)
    background.inputs["Strength"].default_value = .68
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1080,720
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//preview.png"
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_perspective = 'CAMERA'
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'


def main():
    import bpy
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not bpy.app.background or not bpy.app.factory_startup or bpy.data.is_dirty:
        parser.error("Run in a fresh background process with --factory-startup")
    fresh = not bpy.data.filepath
    if not fresh and args.preview:
        parser.error("Preview lighting is only available without an input .blend")
    spec = json.loads(args.config.read_text(encoding="utf-8-sig"))
    items = plan(spec)
    out = args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    if fresh:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.unit_settings.system = 'METRIC'
    scene = bpy.context.scene
    root = build(scene, items)
    if fresh:
        plate(scene, root)
    path = out / "assembly.blend"
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True, relative_remap=True):
        raise RuntimeError("Could not save assembly")
    (out/"parts.json").write_text(json.dumps(dict(spec=spec, parts=items), ensure_ascii=False,
                                             indent=2, allow_nan=False), encoding="utf-8")
    print("ASSEMBLY", path, len(items), "parts")
    if args.preview:
        scene.render.filepath = str(out/"preview.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
