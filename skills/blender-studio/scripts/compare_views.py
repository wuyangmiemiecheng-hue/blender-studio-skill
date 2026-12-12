"""Compare two already aligned, equal-size SDR views without rescaling or registration."""
import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np


def read_view(path):
    image = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_UNCHANGED)
    if image is None or image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] not in (3, 4):
        raise ValueError(f"Expected an 8-bit RGB image: {path}")
    if image.shape[2] == 4 and not np.all(image[:, :, 3] == 255):
        raise ValueError(f"Flatten transparency before comparison: {path}")
    return image[:, :, :3].copy()


def edges(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edge = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 1), 40, 100, L2gradient=True) != 0
    if not edge.any():
        raise ValueError("No detectable edges in one or both views. Inspect the source files.")
    return edge


def distances(a, b, tolerance):
    d = cv2.distanceTransform((~b).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)[a]
    return dict(count=len(d), median_px=float(np.median(d)), p95_px=float(np.percentile(d, 95)),
                within_tolerance=float((d <= tolerance).mean()))


def compare(reference, render, out, tolerance):
    if reference.shape != render.shape:
        raise ValueError("Image sizes differ. Match framing and resolution before comparing.")
    a, b = edges(reference), edges(render)
    delta = cv2.absdiff(reference, render)
    error = np.max(delta, axis=2)
    report = dict(size=list(reference.shape[1::-1]), tolerance_px=tolerance,
                  reference_to_render=distances(a, b, tolerance),
                  render_to_reference=distances(b, a, tolerance),
                  mean_abs_channel_error_8bit=float(np.mean(delta)))
    outlines = np.zeros_like(reference)
    outlines[:] = (44, 37, 23)
    outlines[a] = (205, 206, 68)
    outlines[b] = (81, 148, 251)
    outlines[a & b] = (251, 252, 255)
    out.mkdir(parents=True, exist_ok=False)
    for label, pixels in (("overlay", cv2.addWeighted(reference, .5, render, .5, 0)),
                          ("edges", outlines), ("difference", cv2.applyColorMap(error, cv2.COLORMAP_INFERNO))):
        with (out / (label + ".png")).open("xb") as file:
            file.write(cv2.imencode(".png", pixels)[1].tobytes())
    with (out / "report.json").open("x", encoding="utf-8") as file:
        json.dump(report, file, allow_nan=False, indent=2)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("render", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    parser.add_argument("--tolerance", type=float, default=2, help="Edge distance in px")
    parser.add_argument("--min-coverage", type=float, help="Require a fraction in [0, 1] in both directions")
    args = parser.parse_args()
    if not math.isfinite(args.tolerance) or args.tolerance < 0:
        parser.error("--tolerance must be finite and nonnegative")
    if args.min_coverage is not None and not 0 <= args.min_coverage <= 1:
        parser.error("--min-coverage must be in [0, 1]")
    try:
        report = compare(read_view(args.reference), read_view(args.render), args.out, args.tolerance)
    except (cv2.error, OSError, ValueError) as e:
        parser.error(str(e))
    print(json.dumps(report, indent=2))
    if args.min_coverage is not None and any(report[k]["within_tolerance"] < args.min_coverage
                                              for k in ("reference_to_render", "render_to_reference")):
        raise SystemExit("Edge coverage below threshold. Review edges.png and report.json.")


if __name__ == "__main__":
    main()
