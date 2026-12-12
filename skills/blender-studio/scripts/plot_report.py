"""Turn a camera-path.json or a fitted camera.json into a portable SVG plate."""
import argparse
from html import escape
import json
from math import ceil, floor, hypot, log10
from pathlib import Path

INK, GREEN, ORANGE = "#173339", "#11675f", "#b74c26"
PAPER, RULE, MUTED = "#fbfaf6", "#cfdbd7", "#526c70"


class Plate:
    def __init__(self, title, caption, left, right):
        self.svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="600" viewBox="0 0 1120 600">',
                    f'<title>{escape(title)}</title><desc>{escape(caption)}</desc>',
                    f'<rect width="1120" height="600" fill="{PAPER}"/>',
                    '<g font-family="Arial,Helvetica,sans-serif">']
        self.text(46, 48, left, 16, GREEN, bold=True)
        self.text(1074, 48, right, 16, MUTED, "end")
        self.line(46, 68, 1074, 68)
        self.text(46, 123, title, 41, bold=True)
        self.text(46, 158, caption, 19, MUTED)

    def text(self, x, y, s, size=17, color=INK, anchor="start", bold=False):
        weight = 700 if bold else 400
        self.svg.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" '
                        f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def line(self, x, y, u, v, color=RULE, w=1.3):
        self.svg.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{color}" stroke-width="{w}"/>')

    def dot(self, x, y, r, color):
        self.svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}" '
                        f'stroke="{PAPER}" stroke-width="2"/>')

    def curve(self, points, color, width):
        coords = ' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        self.svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                        f'stroke-linejoin="round" stroke-width="{width}"/>')

    def finish(self):
        return "\n".join(self.svg + ["</g></svg>", ""])


def trajectory(report, scale):
    cfg, rows = report["config"], report["frames"]
    keys = [p["frame"] for p in cfg["waypoints"]]
    n = len(rows)
    summary = report["summary"]
    p = Plate("Camera travel", f'{n/cfg["fps"]:.2f} s   /   {cfg["fps"]} fps   /   '
              f'{summary["length"]*scale:.3f} m   /   {cfg["lens_mm"]:g} mm',
              "BLENDER STUDIO     /     SHOT ANALYSIS", f"{n} FRAMES     /     TOP VIEW   +Y UP")
    coords = [[v*scale for v in row[key][:2]] for row in rows for key in ("eye", "look_at")]
    left, bottom = map(min, zip(*coords))
    right, top = map(max, zip(*coords))
    factor = min(424/max(right-left,.01), 266/max(top-bottom,.01))

    def xy(pt):
        return 284+(pt[0]*scale-(left+right)/2)*factor, 361-(pt[1]*scale-(top+bottom)/2)*factor

    grid = 10**floor(log10(66/factor))
    while grid*factor < 32:
        grid *= 2
    for i in range(ceil(left/grid), floor(right/grid)+1):
        x = xy((i*grid/scale,0))[0]
        p.line(x,210,x,513)
    for i in range(ceil(bottom/grid), floor(top/grid)+1):
        y = xy((0,i*grid/scale))[1]
        p.line(52,y,516,y)
    p.curve([xy(r["look_at"]) for r in rows], ORANGE, 3)
    p.curve([xy(r["eye"]) for r in rows], GREEN, 5)
    labels = []
    for f in keys:
        x,y = xy(rows[f-1]["eye"])
        u,v = xy(rows[f-1]["look_at"])
        p.line(x,y,u,v,ORANGE,1.6)
        length = hypot(u-x,v-y)
        if length > 24:
            dx, dy = (u-x)/length, (v-y)/length
            a,b = x+dx*19,y+dy*19
            p.curve([(a-9*dx+5*dy,b-9*dy-5*dx),(a,b),(a-9*dx-5*dy,b-9*dy+5*dx)], ORANGE, 2)
        p.dot(x,y,7,GREEN)
        p.dot(u,v,5,ORANGE)
        if all(abs(x-i)>58 or abs(y-j)>22 for i,j in labels):
            labels.append((x,y))
            p.text(x,y+27,f"F{f}",16,GREEN,"middle",True)
    p.dot(58,562,7,GREEN)
    p.text(74,568,"Camera",17,GREEN)
    p.dot(184,562,7,ORANGE)
    p.text(200,568,"Aim target",17,ORANGE)
    p.text(516,568,f"{grid:g} m grid",16,MUTED,"end")
    p.line(558,199,558,566)

    def tx(f):
        return 613 + (f-1)*454/(n-1)

    for y, label, values, color, unit in [
            (219, "Travel speed", [r["speed"]*scale for r in rows], GREEN, "m/s"),
            (417, "Angular speed", [r["turn_deg"]*cfg["fps"] for r in rows], ORANGE, "deg/s")]:
        peak = max(values)
        p.text(613,y,label,20,bold=True)
        p.text(1067,y,f"peak  {peak:.3f} {unit}",17,color,"end")
        base = y+120
        marks = []
        for f in sorted(set([1,n]+keys)):
            x = tx(f)
            p.line(x,y+22,x,base)
            if all(x-mark>53 for mark in marks):
                p.text(x,base+26,f"F{f}",15,MUTED,"middle")
                marks.append(x)
        p.line(613,base,1067,base)
        line = [(tx(i+1),base-(v/peak*94 if peak else 0)) for i,v in enumerate(values)]
        p.curve(line,color,3.5)
        for f in keys:
            p.dot(*line[f-1],5.5,color)
    return p.finish()


def revision(before, after):
    """Compare identical movement windows from two inspect_scene reports."""
    if any(before[k] != after[k] for k in ("frame_range", "fps")):
        raise ValueError("Use the same frame range and fps")
    for key in ("moving", "allow_hold"):
        a, b = [s["motion"]["qa"]["options"][key] for s in (before, after)]
        if a != b or (key == "moving" and not a):
            raise ValueError("Use identical --moving and --allow-hold windows")
    f0, f1 = before["frame_range"]
    fps = before["fps"]
    p = Plate("Motion review", f'F{f0} – F{f1}   /   {fps:g} fps   /   Travel speed in m/s',
              "BLENDER STUDIO     /     REVISION", "REOPENED SCENES     /     FRAME BY FRAME")
    series = []
    for scene in (before, after):
        motion = scene["motion"]
        if motion["summary"]["cuts"]:
            raise ValueError("Compare one camera at a time")
        speed = [r.get("distance",0)*fps*scene["scale_length"] for r in motion["frames"]]
        holds = [r["frame"] for r in motion["qa"]["findings"] if r["kind"] == "translation_hold"]
        series.append((speed,holds))
    peak = max(max(s) for s,_ in series) or 1
    def tx(frame):
        return 110 + (frame-f0)*950/(f1-f0)
    for i in range(5):
        y = 451-i*59
        p.line(110,y,1060,y)
        p.text(93,y+6,f"{peak*i/4:.2f}",16,MUTED,"end")
        f = f0+round((f1-f0)*i/4)
        p.text(tx(f),479,f"F{f}",16,MUTED,"middle")
    for i, ((speeds, holds), label, color) in enumerate(zip(series, ("Before","After"), (ORANGE,GREEN))):
        p.curve([(tx(f0+j),451-v/peak*236) for j,v in enumerate(speeds)],color,3.8)
        for f in holds:
            p.line(tx(f),451,tx(f),441,color,4)
        x = 54+i*530
        p.dot(x,535,8,color)
        p.text(x+20,542,label,21,color,bold=True)
        p.text(x+118,542,f"Unexpected stops  /  {len(holds)} steps",18)
        if holds:
            group = f"F{holds[0]} – F{holds[-1]}" if holds[-1]-holds[0]+1 == len(holds) else f"first at F{holds[0]}"
            p.text(x+118,571,group,17,color)
    return p.finish()


def calibration(report):
    w,h = report["size"]
    points, fit, check = report["points"], report["fit"], report["check"]
    p = Plate("Camera calibration", f'{w} × {h} px   /   {report["lens_mm"]:.3f} mm   /   '
              f'{report["sensor_width_mm"]:g} mm horizontal sensor',
              "BLENDER STUDIO     /     REPROJECTION", f'{len(points)} LANDMARKS     /     IMAGE SPACE')
    ratio = min(562/w,316/h)
    x0,y0 = 327-ratio*w/2,357-ratio*h/2
    for i in range(4):
        x,y = x0+i*w*ratio/3, y0+i*h*ratio/3
        p.line(x,y0,x,y0+h*ratio)
        p.line(x0,y,x0+w*ratio,y)
    for point in points:
        u,v = point["uv"]
        p.dot(x0+ratio*u,y0+ratio*v,7.5,ORANGE if point["check"] else GREEN)
    p.dot(55,560,8,GREEN)
    p.text(73,566,f'{fit["n"]} fitted',18,GREEN)
    p.dot(201,560,8,ORANGE)
    p.text(219,566,f'{check["n"] if check else 0} held out',18,ORANGE)
    p.line(644,197,644,566)
    p.text(681,220,"Reprojection error",22,bold=True)
    p.text(1067,220,"RMS  /  px",16,MUTED,"end")
    for i, (group, label, color) in enumerate([(fit,"Fitted",GREEN),(check,"Held out",ORANGE)]):
        if group:
            p.text(681,271+i*42,label,19,color)
            p.text(1067,271+i*42,f'{group["rms_px"]:.3f}',25,color,"end",True)
    p.line(681,342,1067,342)
    p.text(681,382,"Largest residuals",18,bold=True)
    peak = max(point["error_px"] for point in points)
    for i, pt in enumerate(sorted(points,key=lambda r:-r["error_px"])[:4]):
        y = 425+i*42
        color = ORANGE if pt["check"] else GREEN
        p.text(681,y,pt["name"][:14],16)
        p.line(826,y-6,992,y-6,RULE,6)
        p.line(826,y-6,826+166*pt["error_px"]/max(peak,1e-12),y-6,color,6)
        p.text(1067,y,f'{pt["error_px"]:.3f}',17,color,"end")
    return p.finish()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("report", type=Path)
    ap.add_argument("--svg", type=Path, required=True, help="New SVG file")
    ap.add_argument("--before", type=Path, help="Compare two inspect_scene reports with movement checks")
    ap.add_argument("--metres-per-unit", type=float, default=1., help="Path coordinate scale")
    args = ap.parse_args()
    if not 0 < args.metres_per_unit < float("inf"):
        ap.error("Use a positive finite unit scale")
    data = json.loads(args.report.read_text(encoding="utf-8-sig"))
    if args.before:
        content = revision(json.loads(args.before.read_text(encoding="utf-8-sig")),data)
    elif "frames" in data and "config" in data:
        content = trajectory(data,args.metres_per_unit)
    elif "points" in data and "fit" in data:
        content = calibration(data)
    else:
        ap.error("Use camera_path.py, match_camera.py or a pair of inspect_scene reports")
    with args.svg.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)
