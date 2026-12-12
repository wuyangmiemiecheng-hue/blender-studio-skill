"""Build a self-contained interior and an editable arc shot in a fresh Blender process."""
import argparse
from math import atan2, cos, hypot, pi, radians, sin
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--seconds", type=float, default=13)
    parser.add_argument("--fps", type=int, default=24)
    for flag in ("preview", "clay", "portrait", "gpu"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        parser.error("Use a separate background process with --factory-startup and no input file")
    if not (1 <= args.fps <= 240 and 2 <= args.seconds * args.fps <= 100000):
        parser.error("Use 1–240 fps and 2–100000 frames")
    args.out = args.out.expanduser().resolve()
    try:
        args.out.mkdir(parents=True, exist_ok=False)
    except OSError as error:
        parser.error(f"Choose a new writable output path. {error}")
    return args


def material(name, color, grain=None, depth=.0005, glow=0):
    """Linear RGB. Surface coordinates stay in local metres, including on rotated parts."""
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = .58
    if glow:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = glow
    if grain:
        def node(kind, x, y):
            n = tree.nodes.new("ShaderNode" + kind)
            n.location = (x, y)
            return n
        link = tree.links.new
        coord = node("TexCoord", -1130, 90)
        scale = node("VectorMath", -920, 90)
        scale.operation = 'MULTIPLY'
        scale.inputs[1].default_value = grain
        noise = node("TexNoise", -710, 90)
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 4
        noise.inputs["Distortion"].default_value = .45
        ramp = node("ValToRGB", -460, 150)
        for e, pos, k in zip(ramp.color_ramp.elements, (.26, .74), (.52, 1.32)):
            e.position = pos
            e.color = (*(v * k for v in color), 1)
        bump = node("Bump", -385, -135)
        bump.inputs["Distance"].default_value = depth
        bump.inputs["Strength"].default_value = .55
        link(coord.outputs["Object"], scale.inputs[0])
        link(scale.outputs[0], noise.inputs["Vector"])
        link(noise.outputs["Fac"], ramp.inputs[0])
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(ramp.outputs[0], shader.inputs["Base Color"])
        link(bump.outputs[0], shader.inputs["Normal"])
    return mat


def section(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group


def obj(name, data, xyz):
    ob = bpy.data.objects.new(name, data)
    group.objects.link(ob)
    ob.location = xyz
    return ob


def mesh(name, xyz, verts, faces, mat, bevel=0, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    data.materials.append(mat)
    ob = obj(name, data, xyz)
    if smooth:
        for p in data.polygons:
            p.use_smooth = True
    if bevel:
        mod = ob.modifiers.new("Eased edge", 'BEVEL')
        mod.width = bevel
        mod.segments = 5 if bevel < .02 else 10
        mod.harden_normals = True
    return ob


def box(name, xyz, size, mat, bevel=.003):
    x, y, z = (s/2 for s in size)
    verts = [(a, b, h) for h in (-z, z) for a, b in ((-x,-y),(x,-y),(x,y),(-x,y))]
    return mesh(name, xyz, verts, [(3,2,1,0),(4,5,6,7)] +
                [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)], mat, bevel)


def turned(name, xyz, profile, mat, n=80):
    """Revolve a bottom-to-top sequence of (height, radius) pairs."""
    verts = [(r*cos(a*2*pi/n), r*sin(a*2*pi/n), h) for h,r in profile for a in range(n)]
    faces = []
    for j in range(len(profile)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    last = (len(profile)-1)*n
    faces.extend([tuple(reversed(range(n))), tuple(range(last, last+n))])
    ob = mesh(name, xyz, verts, faces, mat, smooth=True)
    for face in ob.data.polygons[-2:]:
        face.use_smooth = False
    return ob


def line(name, points, radius, mat, closed=False):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    path = curve.splines.new('POLY')
    path.points.add(len(points)-1)
    for p, xyz in zip(path.points, points):
        p.co = (*xyz, 1)
    path.use_cyclic_u = closed
    curve.materials.append(mat)
    return obj(name, curve, (0,0,0))


def shell():
    box("Limestone", (0,0,-.06), (7,8,.12), stone)
    box("Ceiling", (0,0,3.16), (7,8,.12), plaster)
    box("Return", (3.35,0,1.55), (.1,8,3.1), plaster)
    for y in (-3, 2.45):
        box("Window reveal", (-3.35,y,1.55), (.1,2.75,3.1), plaster)
    for y in (-1.62,-.67,.24,1.07):
        box("Window jamb", (-3.34,y,1.55), (.1,.047,3.1), ink)
    for z in (.29,2.36):
        box("Transom", (-3.34,-.28,z), (.1,2.7,.046), ink)
    # Recess with a semicircular head. Build strips around the opening, no booleans.
    r, spring = 1.40, 1.38
    for sign in (-1,1):
        box("Plaster pier", (sign*2.36,1.72,1.55), (1.92,.88,3.1), plaster, 0)
        box("Skirting", (sign*2.36,1.26,.047), (1.92,.038,.094), oak)
    verts, faces = [], []
    for i in range(97):
        t = pi*i/96
        x, z = -r*cos(t), spring+r*sin(t)
        verts.extend([(x,1.28,z),(x,2.16,z),(x,2.16,3.1),(x,1.28,3.1)])
        if i:
            for j in range(4):
                a,b = (i-1)*4+j, (i-1)*4+(j+1)%4
                faces.append((a,b,b+4,a+4))
    mesh("Vault", (0,0,0), verts, faces, plaster, 0)
    box("Shadow behind panels", (0,2.17,1.50), (2.82,.05,3.0), ink)
    for i in range(16):
        box("Walnut panel", (-1.3125+i*.175,2.127,1.45), (.172,.039,2.90), timber[i%3])
    box("Toe kick", (0,1.78,.075), (2.65,.69,.15), ink)
    box("Bench", (0,1.718,.24), (2.792,.784,.258), oak, .012)
    for i in range(4):
        box("Push latch front", ((i-1.5)*.698,1.313,.23), (.694,.018,.21), oak)
    box("Linen seat", (0,1.708,.454), (2.778,.737,.174), linen, .065)
    for i,(x,w,h,mat,tilt) in enumerate([(-1.01,.64,.61,moss,-9),(-.64,.53,.42,cream,7),
                                         (.97,.61,.58,rust,8),(.62,.62,.39,linen,-7)]):
        # Soft superellipsoid with its own local piping curve.
        def sp(v):
            return (-1 if v < 0 else 1)*abs(v)**.42
        def edge(u, v):
            k = sp(cos(v))
            return (w/2 * sp(cos(u)) * k, .151*sp(sin(v)), h/2*sp(sin(u))*k)
        verts, faces, n = [], [], 64
        for j in range(33):
            v = pi*((j+.02)/32.04-.5)
            verts += [edge(2*pi*k/n,v) for k in range(n)]
            if j:
                for k in range(n):
                    a,b = (j-1)*n+k, (j-1)*n+(k+1)%n
                    faces.append((a,a+n,b+n,b))
        faces.extend([tuple(range(n)),tuple(reversed(range(n*32,n*33)))])
        cushion = mesh("Throw", (x,1.889-i%2*.30,.514+h*.51), verts, faces, mat, smooth=True)
        cushion.rotation_euler = (radians(-14),radians(tilt),radians(tilt*.6))
        seam = line("Welt", [edge(2*pi*k/n,0) for k in range(n)], .004, mat, True)
        seam.parent = cushion


def art_and_shelves():
    box("Oak frame", (0,2.063,1.69), (.885,.07,1.21), ink)
    box("Paper", (0,2.02,1.69), (.846,.028,1.17), cream)
    turned("Ocher sun", (.084,2.006,1.893), [(0,.197),(.012,.197)], rust).rotation_euler.x = pi/2
    for i in range(11):
        z = 1.286+.032*i
        line("Contour", [(x,2.000,z+.06*sin(7*x+i*.071)) for x in
                         (-.336+.672*j/64 for j in range(65))], .008, ink)
    box("Display back", (2.65,1.236,1.55), (1.3,.08,3.10), timber[1])
    for x in (2.0,3.27):
        box("Display side", (x,1.054,1.55), (.045,.37,3.1), timber[0])
    for z in (.62,1.18,1.74,2.30,2.86):
        box("Shelf", (2.63,1.056,z), (1.235,.37,.04), oak)
    for i in range(2):
        box("Storage", (2.325+.619*i,1.04,.30), (.616,.34,.60), timber[i])
    for x,z,n in ((2.10,.64,9),(2.74,1.20,7),(2.42,2.32,11)):
        for i in range(n):
            h = rng.uniform(.213,.335)
            box("Spine", (x+i*.04,1.026,z+h/2), (.038,.242,h), rng.choice(palette))
    vase((2.28,1.028,1.20), ink, .65)
    vase((2.50,1.035,1.20), cream, .42)
    vase((2.86,1.042,1.76), rust, .77)
    turned("Shelf bowl", (2.97,1.023,.64), [(0,.075),(.08,.126),(.093,.126),(.051,.096)], cream)


def vase(xyz, mat, size):
    profile = [(0,.103),(.024,.123),(.109,.16),(.184,.17),(.235,.166),(.286,.148),
               (.341,.096),(.377,.064),(.43,.061),(.455,.065),(.461,.06),(.46,.05),
               (.44,.049),(.398,.05),(.34,.071),(.22,.125)]
    return turned("Wheel-thrown clay", xyz, [(z*size,r*size) for z,r in profile], mat)


def branch():
    turned("Side table", (-1.82,.674,0), [(0,.255),(.031,.255),(.07,.214),(.455,.145),
           (.477,.157),(.48,.314),(.502,.323),(.52,.312)], oak)
    vase((-1.82,.674,.52), ink, 1)
    for i in range(7):
        start = Vector((-1.82,.674,.877))
        vec = Vector((rng.uniform(-.54,.48),rng.uniform(-.3,.19),rng.uniform(.54,1.09)))
        def pt(t):
            return start + t*vec + Vector((.09*sin(i+4*t)*t,.12*t*t,.16*sin(pi*t)))
        line("Stem", [pt(j/32) for j in range(33)], .0032, ink)
        for j in range(12):
            a = j*2.4+i
            l = Vector((cos(a),sin(a),rng.uniform(-.42,1.1)))
            side = Vector((-sin(a),cos(a),.57))*.022
            base = pt(.29+.058*j)
            mid = base+l*.073
            mesh("Leaf", base, [(0,0,0), mid+side-base, mid-base+Vector((0,0,.012)),
                 mid-side-base,l*.144], [(0,1,2),(2,1,4),(0,2,3),(2,4,3)], rng.choice((moss,sage)))


def foreground():
    box("Wool rug", (.18,-.23,.012), (3.25,2.80,.024), linen, .011)
    for x in (-1.37,1.66):
        for i in range(6):
            box("Selvedge", (x+.016*i,-.23,.024), (.006,2.794,.001), rust, 0)
    turned("Table base", (-.14,-.21,.024), [(0,.289),(.02,.299),(.281,.275),(.315,.25)], timber[1])
    turned("Travertine", (-.14,-.21,.338), [(0,.52),(.022,.575),(.042,.592),(.069,.59),
           (.08,.58),(.083,.568)], stone)
    for i,mat in enumerate((rust,ink)):
        for j in (-1,0,1):
            book = box("Folio", (-.34,-.26,.443+.046*i+.019*j),
                       (.246,.312,.005) if j else (.239,.30,.034), mat if j else cream, .0015)
            book.rotation_euler.z = radians(12-18*i)
    turned("Blackened bowl", (.107,-.11,.421), [(0,.062),(.009,.07),(.037,.128),
           (.082,.166),(.087,.165),(.089,.16),(.046,.119),(.024,.064)], ink)
    turned("Pouf", (1.24,-.31,.024), [(0,.29),(.018,.30),(.065,.30)], oak)
    turned("Boucle", (1.24,-.31,.086), [(0,.30),(.024,.36),(.061,.38),(.262,.38),
           (.316,.354),(.35,.298),(.364,.18)], cream)
    x, y = 1.76,.52
    line("Flex", [(x,y,2.13),(x,y,3.1)], .006, ink)
    turned("Lamp holder", (x,y,2.125), [(0,.036),(.084,.036)], ink)
    heights = [i*pi/48 for i in range(49)]
    profile = [(-.285*cos(t),.055+.274*sin(t)) for t in heights]
    turned("Rice paper", (x,y,1.872), profile, paper)
    for z,r in profile[2::3]:
        line("Bamboo", [(x+r*cos(j*pi/48),y+r*sin(j*pi/48),1.872+z)
                         for j in range(96)], .0016, linen, True)


def light(name, kind, xyz, watts, color):
    data = bpy.data.lights.new(name, kind)
    data.energy = watts
    data.color = color
    return obj(name, data, xyz)


def illuminate():
    scene.world = bpy.data.worlds.new("Skylight")
    scene.world.color = (.68,.78,.99)
    sun = light("Late sun", 'SUN', (-4,-2,4), 6.2, (1,.835,.65))
    sun.rotation_euler = Vector((1,.79,-.36)).to_track_quat('-Z','Y').to_euler()
    sun.data.angle = radians(3)
    soft = light("Window", 'AREA', (-3.50,-.315,1.58), 280, (.84,.9,1))
    soft.data.size = 2.73
    soft.rotation_euler.y = -pi/2
    fill = light("Bounce", 'AREA', (1,-3.54,2.46), 70, (1,.91,.80))
    fill.data.size = 4
    fill.rotation_euler = Vector((-.35,1,-.36)).to_track_quat('-Z','Y').to_euler()


def shot():
    cam = obj("Arc • camera", bpy.data.cameras.new("Prime"), (0,0,0))
    cam.data.lens = 31 if args.portrait else 24
    cam.data.clip_start = .04
    cam.data.clip_end = 80
    scene.camera = cam
    # A small set of editable Bézier keys. Sample actual frame numbers after rounding.
    count = min(16, scene.frame_end-1)
    for i in range(count+1):
        frame = 1 + round((scene.frame_end-1)*i/count)
        u = (frame-1)/(scene.frame_end-1)
        # Control speed without inserting intermediate holds.
        s = u-.48*sin(2*pi*u)/(2*pi)
        theta, radius = radians(-25+51*s), 4.29-.52*s
        cam.location = (radius*sin(theta), 1.22-radius*cos(theta), 1.39-.235*s)
        target = Vector(((-.48+.84*s)*(.58 if args.portrait else 1),1.56,1.32-.015*s))
        dx,dy,dz = target-cam.location
        # Blender cameras look down local -Z with +Y up. No roll in this shot.
        cam.rotation_euler = (pi/2+atan2(dz,hypot(dx,dy)),0,-atan2(dx,dy))
        for prop in ("location", "rotation_euler"):
            cam.keyframe_insert(data_path=prop, frame=frame)
    for label,t in (("Reveal",0),("Niche",.5),("Settle",1)):
        scene.timeline_markers.new(label, frame=1+round(t*(scene.frame_end-1)))
    scene.frame_set(1)
    bpy.context.view_layer.objects.active = cam
    cam.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_perspective = 'CAMERA'
            view.shading.color_type = 'SINGLE' if args.clay else 'MATERIAL'
            view.overlay.show_overlays = False


def render_settings():
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 36
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    if args.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ('OPTIX','METAL','HIP','ONEAPI','CUDA'):
            try:
                prefs.compute_device_type = backend
                prefs.refresh_devices()
                if any(d.type == backend for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == backend
                    scene.cycles.device = 'GPU'
                    print("Cycles backend:", backend)
                    break
            except (TypeError, RuntimeError):
                continue
    scene.render.fps = args.fps
    scene.frame_start, scene.frame_end = 1, round(args.fps * args.seconds)
    scene.render.resolution_x, scene.render.resolution_y = (720,1280) if args.portrait else (1280,720)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = "//frames/arc_"
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass


args = options()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = Random(312)
render_settings()
plaster = material("Chalk", (.65,.54,.42), (175,175,175))
stone = material("Travertine", (.53,.395,.27), (7,34,55), .0012)
oak = material("Sawn walnut", (.208,.088,.037), (1.6,53,52), .0006)
timber = [material("Quarter cut", (r,r*.42,r*.19), (41,41,1.5)) for r in (.185,.216,.172)]
linen = material("Flax", (.56,.41,.26), (261,261,261), .0016)
cream = material("Ivory", (.72,.61,.45), (238,238,238), .001)
rust = material("Burnt sienna", (.32,.072,.026), (208,208,208), .0009)
moss = material("Moss", (.081,.10,.039), (207,207,207))
sage = material("Olive", (.18,.21,.07))
ink = material("Ink", (.023,.018,.013), (85,85,85))
paper = material("Washi", (.92,.70,.44), (75,75,167), glow=2.4)
palette = [linen,oak,cream,moss,ink,rust]
clay = material("Clay • override", (.57,.56,.54))
clay.use_fake_user = True
if args.clay:
    bpy.context.view_layer.material_override = clay
group = section("01 • Architecture and bench")
shell()
group = section("02 • Display")
art_and_shelves()
group = section("03 • Pottery and foliage")
branch()
group = section("04 • Table, rug and pendant")
foreground()
group = section("05 • Lighting")
illuminate()
group = section("06 • Camera")
shot()
bpy.ops.wm.save_as_mainfile(filepath=str(args.out / "studio.blend"), check_existing=True)
print("Frames:", scene.frame_end, "FPS:", args.fps, "Device:", scene.cycles.device)
if args.preview:
    scene.render.resolution_percentage = 60
    scene.cycles.samples = 16
    for label, frame in (("start",1),("middle",1+round((scene.frame_end-1)/2)),("end",scene.frame_end)):
        scene.frame_set(frame)
        scene.render.filepath = str(args.out / (label+".png"))
        bpy.ops.render.render(write_still=True)
