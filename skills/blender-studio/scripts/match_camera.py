"""Estimate a Blender perspective camera from 3D world points and image pixels."""
import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares


def validate(data):
    size, points = data["size"], data["points"]
    if len(size) != 2 or any(type(n) is not int or not 4 <= n <= 65536 for n in size):
        raise ValueError("size must be [width, height] in pixels")
    if len(points) < 6:
        raise ValueError("Use at least 6 noncoplanar fitting points")
    for p in points:
        if not isinstance(p.get("check", False), bool):
            raise ValueError("check must be a boolean")
        for key, count in (("xyz", 3), ("uv", 2)):
            if len(p[key]) != count or any(type(x) not in (int, float) or not math.isfinite(x) for x in p[key]):
                raise ValueError(f"{key} must have {count} finite numbers")
        if any(not 0 <= x <= n for x, n in zip(p["uv"], size)):
            raise ValueError("uv outside image. Use top-left origin, in pixels.")
    fit = np.array([not p.get("check", False) for p in points])
    world = np.array([p["xyz"] for p in points], dtype=float)
    pixels = np.array([p["uv"] for p in points], dtype=float)
    for x in (world[fit], pixels[fit]):
        if len(np.unique(x, axis=0)) < 6 or np.linalg.matrix_rank(x - x.mean(0)) < x.shape[1]:
            raise ValueError("Need 6 distinct fitting pairs spanning depth and both image axes")
    focal = data.get("focal_px")
    if focal is not None and (type(focal) not in (int, float) or not math.isfinite(focal)
                              or not 1 <= 36 * focal / size[0] <= 5000):
        raise ValueError("focal_px must correspond to 1–5000 mm on a 36 mm horizontal sensor")
    return size, world, pixels, fit, focal


def solve(data):
    (width, height), world, pixels, fit, fixed = validate(data)
    xyz, uv = world[fit], pixels[fit]
    center = np.array([width / 2, height / 2])

    def project(points, x):
        rotation = cv2.Rodrigues(x[:3])[0]
        local = points @ rotation.T + x[3:6]
        depth = local[:, 2:]
        return center + local[:, :2] * (fixed or x[6]) / np.maximum(depth, 1e-8), depth

    def residual(x):
        return (project(xyz, x)[0] - uv).ravel()

    # Search several fields of view before refining the extrinsics and, optionally, f.
    low, high = width * .2, width * 6
    seeds = []
    for f in ([fixed] if fixed else np.geomspace(low, high, 17)):
        k = np.array([[f, 0, center[0]], [0, f, center[1]], [0, 0, 1.]])
        try:
            ok, r, t = cv2.solvePnP(xyz, uv, k, None, flags=cv2.SOLVEPNP_EPNP)
        except cv2.error:
            continue
        if not ok:
            continue
        x = np.r_[r.ravel(), t.ravel(), [] if fixed else [f]]
        if np.isfinite(x).all() and np.min(project(xyz, x)[1]) > 0:
            seeds.append(x)
    if not seeds:
        raise ValueError("PnP failed. Check correspondences and depth spread.")
    bounds = (-np.inf, np.inf) if fixed else (np.r_[[-np.inf]*6, low], np.r_[[np.inf]*6, high])
    best = None
    for seed in sorted(seeds, key=lambda x: np.median(np.abs(residual(x))))[:3]:
        trial = least_squares(residual, seed, bounds=bounds, loss="soft_l1", f_scale=2, x_scale="jac")
        if trial.success and np.min(project(world, trial.x)[1]) > 0 and (best is None or trial.cost < best.cost):
            best = trial
    if best is None or np.linalg.matrix_rank(best.jac) != len(best.x):
        raise ValueError("Unstable fit. Verify points on near and far surfaces.")
    if not fixed and best.active_mask[-1]:
        raise ValueError("Focal length at search limit. Check crop or supply known focal_px.")
    x = best.x
    rotation = cv2.Rodrigues(x[:3])[0]
    matrix = np.eye(4)
    # OpenCV +Z forward, +Y down. Blender -Z forward, +Y up.
    matrix[:3, :3] = rotation.T @ np.diag([1, -1, -1])
    matrix[:3, 3] = -rotation.T @ x[3:6]
    reprojection = project(world, x)[0]
    error = np.linalg.norm(reprojection - pixels, axis=1)

    def stats(mask):
        if not np.any(mask):
            return None
        return dict(n=int(mask.sum()), rms_px=float(np.sqrt(np.mean(error[mask]**2))),
                    median_px=float(np.median(error[mask])), max_px=float(error[mask].max()))

    focal = float(fixed or x[6])
    rows = [dict(name=str(p.get("name", i + 1)), xyz=p["xyz"], uv=p["uv"], check=bool(not fit[i]),
                 projected_uv=reprojection[i].tolist(), error_px=float(error[i]))
            for i, p in enumerate(data["points"])]
    return dict(size=[width, height], matrix_world=matrix.tolist(), sensor_fit="HORIZONTAL",
                sensor_width_mm=36, lens_mm=36*focal/width, focal_px=focal, fixed_focal=bool(fixed),
                fit=stats(fit), check=stats(~fit), points=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    parser.add_argument("--max-error", type=float, help="Fail if any fit or held-out residual exceeds this many px")
    args = parser.parse_args()
    if args.max_error is not None and not (math.isfinite(args.max_error) and args.max_error >= 0):
        parser.error("Expected a nonnegative finite pixel tolerance")
    try:
        report = solve(json.loads(args.config.read_text(encoding="utf-8-sig")))
        args.out.mkdir(parents=True, exist_ok=False)
        with (args.out / "camera.json").open("x", encoding="utf-8") as f:
            json.dump(report, f, allow_nan=False, indent=2, ensure_ascii=False)
    except (cv2.error, OSError, KeyError, TypeError, ValueError, np.linalg.LinAlgError) as e:
        parser.error(str(e))
    print("LENS (mm)", report["lens_mm"], "FIT", report["fit"], "HELD OUT", report["check"])
    if args.max_error is not None and any(p["error_px"] > args.max_error for p in report["points"]):
        raise SystemExit("Residual above tolerance. Review camera.json before applying.")


if __name__ == "__main__":
    main()
