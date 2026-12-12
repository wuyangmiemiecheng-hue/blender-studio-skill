"""Rebuild the camera from a completed 13 s shot, without any set or client assets."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

# Left handle, knot and right handle. World space in metres.
ANCHORS = (
    (
        (-3.810569284708, -6.211209525431, 1.30712695723),
        (-3.296244512104, -6.003408828702, 1.305318001592),
        (-1.581828603422, -5.310739839606, 1.299288149467),
    ),
    (
        (-0.5174257814465, -5.399129665865, 1.293824622739),
        (-0.003493881462944, -5.979627665588, 1.288927421408),
        (0.7674039685124, -6.850374665172, 1.281581619412),
    ),
    (
        (0.2997422440048, -8.828365055051, 1.275510049561),
        (-1.070524249081, -10.93839041884, 1.270712711853),
        (-1.481604197006, -11.57139802798, 1.269273510541),
    ),
)
# Each channel stores (frame, value, dvalue/dframe). Rotations are in radians.
PROGRESS = (
    (1, 0, 0),
    (10.8412278267, 0.01405570881609, 0.002856494954412),
    (349, 0.9800045353191, 0.002856494954412),
    (363, 1, 0),
    (390, 1, 0),
)
PITCH_X = (
    (1, 1.546731420226, 0),
    (5.920613913348, 1.546959984046, 0.00009296287428793),
    (10.8412278267, 1.547647330197, 0.0001865353212993),
    (53.18133103505, 1.555455171606, 0.0001773060395052),
    (144, 1.567127052984, 0.00005684568332461),
    (261.4785657566, 1.563030187137, -0.00009599548247865),
    (349, 1.554124452492, -0.00009053235709173),
    (356, 1.55365836066, -0.00004348266542613),
    (363, 1.553507277062, 0),
    (390, 1.553507277062, 0),
)
PAN_Z = (
    (1, 0.002513058979298, 0),
    (5.920613913348, 0.001276120157041, -0.0005070878923916),
    (10.8412278267, -0.002573556523989, -0.001074349816596),
    (53.18133103505, -0.07679448708775, -0.002726472563773),
    (144, -0.4247265379013, -0.003319583957807),
    (261.4785657566, -0.602138591938, -0.0006434205397851),
    (349, -0.6554758231492, -0.0004848490012819),
    (356, -0.6579518174125, -0.0002290305106256),
    (363, -0.6587452625205, 0),
    (390, -0.6587452625205, 0),
)
BEATS = {1: "Start", 144: "Pass", 363: "Hold"}


def new_output():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="A NEW directory")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if (not bpy.app.background or not bpy.app.factory_startup
            or bpy.data.filepath or bpy.data.is_dirty):
        parser.error("Use --background --factory-startup, no .blend or live session")
    out = args.out.expanduser().resolve()
    try:
        out.mkdir(parents=True, exist_ok=False)
    except OSError as error:
        parser.error(f"Choose a new, writable output folder. {error}")
    return out


def link(coll, name, data):
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    return obj


def key_channel(cam, path, index, rows, put, group):
    for frame, value, slope in rows:
        put(value)
        cam.keyframe_insert(data_path=path, index=index, frame=frame, group=group)
    ad = cam.animation_data
    if getattr(ad, "action_slot", None):
        # The new camera has one action layer and one strip.
        curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    else:
        curves = ad.action.fcurves
    fc = curves.find(path, index=max(index, 0))
    if fc is None or len(fc.keyframe_points) != len(rows):
        raise RuntimeError(f"Missing animation keys for {path}")
    for i, (point, (f, value, slope)) in enumerate(zip(fc.keyframe_points, rows)):
        left = (f - rows[i-1][0]) / 3 if i else 1
        right = (rows[i+1][0] - f) / 3 if i+1 < len(rows) else 1
        point.interpolation = 'BEZIER'
        point.handle_left_type = point.handle_right_type = 'FREE'
        point.handle_left = (f-left, value-slope*left)
        point.handle_right = (f+right, value+slope*right)
    fc.update()


def build(scene):
    rig = bpy.data.collections.new("01 - Arc rig")
    scene.collection.children.link(rig)
    track = bpy.data.curves.new("Rail", 'CURVE')
    track.dimensions = '3D'
    track.use_path = True
    track.use_path_follow = False
    track.resolution_u = track.render_resolution_u = 256
    spline = track.splines.new('BEZIER')
    spline.bezier_points.add(len(ANCHORS)-1)
    spline.resolution_u = 256
    for point, (left, pos, right) in zip(spline.bezier_points, ANCHORS):
        point.co = pos
        point.handle_left_type = point.handle_right_type = 'FREE'
        point.handle_left, point.handle_right = left, right
    rail = link(rig, "Rail - edit in Tab", track)
    rail.show_in_front = True
    cam = link(rig, "Arc - 13s", bpy.data.cameras.new("Prime"))
    scene.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 25.963924407958984
    cam.data.lens = 35.64889144897461
    cam.data.clip_start, cam.data.clip_end = .035, 100
    cam.data.dof.use_dof = False
    cam.data.display_size = .38
    cam.rotation_mode = 'XYZ'
    follow = cam.constraints.new('FOLLOW_PATH')
    follow.name = "Travel"
    follow.target = rail
    follow.use_fixed_location = True
    follow.use_curve_follow = False
    key_channel(cam, follow.path_from_id('offset_factor'), -1, PROGRESS,
                lambda v: setattr(follow, "offset_factor", v), "Travel")
    key_channel(cam, "rotation_euler", 0, PITCH_X,
                lambda v: setattr(cam.rotation_euler, "x", v), "View")
    key_channel(cam, "rotation_euler", 2, PAN_Z,
                lambda v: setattr(cam.rotation_euler, "z", v), "View")
    for f, name in BEATS.items():
        scene.timeline_markers.new(name, frame=f)
    scene.timeline_markers.new("End", frame=390)
    return cam


def sample(scene, cam):
    rows = []
    for f in range(1, 391):
        scene.frame_set(f)
        c = cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mat = c.matrix_world.copy()
        eye = mat.translation.copy()
        forward = mat.to_quaternion() @ Vector((0, 0, -1))
        step = (eye - Vector(rows[-1]["eye"])).length if rows else 0
        rows.append(dict(frame=f, eye=list(eye), forward=list(forward),
                         lens_mm=c.data.lens, step_m=step, speed_mps=step*30))
    return rows


def add_guides(scene, rows):
    # Static references stay at their original positions when the rig is edited.
    refs = bpy.data.collections.new("02 - Original poses (viewport only)")
    scene.collection.children.link(refs)
    refs.hide_render = True
    for f, name in BEATS.items():
        row = rows[f-1]
        marker = link(refs, f"F{f}  {name}", None)
        marker.empty_display_type = 'SINGLE_ARROW'
        marker.empty_display_size = 1.3
        marker.location = row["eye"]
        marker.rotation_euler = Vector(row["forward"]).to_track_quat('Z', 'Y').to_euler()
        marker.show_name = True
        marker.hide_select = True
        marker.show_in_front = True
    scene.frame_set(144)
    scene.camera.select_set(True)
    bpy.context.view_layer.objects.active = scene.camera
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            rv = view.region_3d
            rv.view_perspective = 'ORTHO'
            rv.view_rotation = (1, 0, 0, 0)
            rv.view_location = (-1, -7.75, 1.3)
            rv.view_distance = 10
            view.overlay.show_overlays = True
            view.overlay.show_relationship_lines = False
            view.overlay.show_cursor = False
            view.overlay.show_extras = True


def draw_map(rows, length):
    # Top view, +Y up. Speed trace uses the step ending at each frame.
    def xy(p):
        return 365 + 87*p[0], 207 - 87*(p[1]+6)
    def points(seq):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in seq)
    path = points(xy(r["eye"]) for r in rows)
    speed = points((570 + 420*i/389, 595 - r["speed_mps"]*145) for i, r in enumerate(rows))
    grid = " ".join([f"M{x} 78V678" for x in range(17, 500, 87)] +
                    [f"M17 {y}H490" for y in range(120, 678, 87)])
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 700" width="1080" height="700">
<rect width="1080" height="700" fill="#fbfaf6"/>
<path d="{grid}" stroke="#d8e0df" stroke-width="1.2" fill="none"/>
<polyline points="{path}" fill="none" stroke="#11675f" stroke-width="5"/>
<g font-family="Arial, sans-serif" fill="#173339">
<text x="50" y="66" font-size="16">TOP VIEW    /    1 m grid    /    +Y up</text>
<text x="550" y="95" font-size="42" font-weight="bold">Continuous arc</text>
<text x="551" y="132" font-size="19">13 seconds   /   30 fps   /   {length:.3f} m   /   35.65 mm</text>
<text x="551" y="181" font-size="15" fill="#11675f">CAMERA TRAVEL</text>
<text x="741" y="181" font-size="15" fill="#c3532a">VIEW DIRECTION</text>
<path d="M551 204H1005M551 394H1005" stroke="#becac8"/>
<text x="551" y="447" font-size="19">Travel speed (m/s)</text>
<path d="M570 460V595H990" fill="none" stroke="#9ba8a6"/>
<polyline points="{speed}" fill="none" stroke="#11675f" stroke-width="4"/>
<text x="580" y="477" font-size="15">0.758</text>
<text x="570" y="620" font-size="15">0 s</text>
<text x="990" y="620" font-size="15" text-anchor="end">13 s</text>"""]
    for index, (f, name) in enumerate(BEATS.items()):
        row = rows[f-1]
        x, y = xy(row["eye"])
        vx, vy, _ = row["forward"]
        angle = math.degrees(math.atan2(vx, vy))
        svg.append(f"""<g transform="translate({x} {y}) rotate({angle})">
<path d="M0 0V-88" stroke="#c3532a" stroke-width="3"/>
<path d="M0 -100L-7 -83H7Z" fill="#c3532a"/>
</g>
<circle cx="{x}" cy="{y}" r="7" fill="#11675f" stroke="#fbfaf6" stroke-width="2"/>
<text x="{x-13}" y="{y+26}" text-anchor="end" font-size="17" font-weight="bold">F{f}</text>
<g transform="translate(551 {252+53*index})" font-size="21">
  <text font-weight="bold">F{f}</text><text x="108">{name}</text>
  <text x="230">{(f-1)/30:.2f} s</text><text x="450" text-anchor="end">{angle:+.2f}°</text>
</g>""")
    svg.append("</g></svg>")
    return "\n".join(svg)


def main():
    out = new_output()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Arc replay"
    scene.unit_settings.system = 'METRIC'
    scene.frame_start, scene.frame_end = 1, 390
    scene.render.fps, scene.render.fps_base = 30, 1
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.resolution_percentage = 100
    cam = build(scene)
    rows = sample(scene, cam)
    length = sum(r["step_m"] for r in rows)
    summary = dict(length_m=length, cruise_mps=sum(r["speed_mps"] for r in rows[117:186])/69,
                   moving_steps_to_363=sum(r["step_m"] > 1e-6 for r in rows[1:363]),
                   hold_drift_m=max(r["step_m"] for r in rows[363:]))
    add_guides(scene, rows)
    scene.render.filepath = "//frames/"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "arc-replay.blend"), compress=True)
    (out / "arc-map.svg").write_text(draw_map(rows, length), encoding="utf-8")
    (out / "arc-report.json").write_text(
        json.dumps(dict(summary=summary, frames=rows), indent=2), encoding="utf-8")
    print("ARC", summary)


if __name__ == "__main__":
    main()
