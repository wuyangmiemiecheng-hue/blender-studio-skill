"""Run with system Python, the optional vision dependencies and --blender PATH."""
import argparse
import hashlib
import json
from math import dist
from pathlib import Path
import subprocess
import sys
import tempfile

import cv2
import numpy as np


SKILL = Path(__file__).resolve().parents[1] / "skills" / "blender-studio"
SCRIPTS = SKILL / "scripts"
CONFIG = SKILL / "assets" / "calibration.json"


def run(*cmd, expect_error=None):
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    log = proc.stdout + proc.stderr
    if expect_error:
        assert proc.returncode and expect_error in log, log
    else:
        assert proc.returncode == 0, log


def test_camera(root, blender):
    match = [sys.executable, SCRIPTS / "match_camera.py"]
    fit = root / "match" / "camera.json"
    run(*match, CONFIG, "--out", fit.parent, "--max-error", "1")
    result = json.loads(fit.read_text(encoding="utf-8"))
    assert result["fit"]["n"] == 12 and result["check"]["n"] == 3
    assert abs(result["lens_mm"] - 24) < .3
    assert dist([r[3] for r in result["matrix_world"][:3]], [.0437, -2.8085, 1.2719]) < .04

    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    custom = root / "custom.json"
    config["focal_px"] = 512
    config["points"][-1]["uv"][0] += 10
    custom.write_text(json.dumps(config), encoding="utf-8")
    run(*match, custom, "--out", root / "fixed", "--max-error", "1", expect_error="Residual above")
    check = json.loads((root / "fixed" / "camera.json").read_text(encoding="utf-8"))
    assert check["lens_mm"] == 24 and check["fit"]["max_px"] < 1 and check["check"]["max_px"] > 9
    for p in config["points"]:
        p["xyz"][1] = 2
    custom.write_text(json.dumps(config), encoding="utf-8")
    run(*match, custom, "--out", root / "flat", expect_error="spanning depth")

    bpy = [blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1"]
    run(*bpy, "-P", SCRIPTS / "studio_demo.py", "--", "--out", root / "base")
    source = root / "base" / "studio.blend"
    digest = hashlib.sha256(source.read_bytes()).digest()
    command = [*bpy, source, "-P", SCRIPTS / "apply_camera.py", "--", "--fit", fit, "--out", root / "aligned"]
    run(*command)
    run(*command, expect_error="FileExistsError")
    assert hashlib.sha256(source.read_bytes()).digest() == digest
    run(*bpy, root / "aligned" / "aligned.blend", "--python-expr",
        "import bpy, pathlib; s=bpy.context.scene; s.frame_set(157); r=s.render; "
        "assert s.camera.name=='Matched camera' and len(bpy.data.cameras)==2; "
        "assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(768,432,100); "
        f"assert pathlib.Path(bpy.path.abspath(r.filepath)).resolve()==pathlib.Path({str(root/'aligned'/'frames'/'matched_')!r})")


def test_comparison(root):
    cmd = [sys.executable, SCRIPTS / "compare_views.py"]
    a, b = root / "a.png", root / "b.png"
    frame = np.zeros((80, 144, 3), np.uint8)
    frame[12:60, 18:100] = 200
    a.write_bytes(cv2.imencode(".png", frame)[1].tobytes())
    b.write_bytes(cv2.imencode(".png", np.roll(frame, 12, axis=1))[1].tobytes())
    run(*cmd, a, a, "--out", root / "equal", "--min-coverage", "1", "--tolerance", "0")
    run(*cmd, a, b, "--out", root / "shift", "--min-coverage", ".95", expect_error="coverage below")
    report = json.loads((root / "shift" / "report.json").read_text(encoding="utf-8"))
    assert report["reference_to_render"]["p95_px"] > 10 and report["mean_abs_channel_error_8bit"] > 0
    b.write_bytes(cv2.imencode(".png", frame[:-1])[1].tobytes())
    run(*cmd, a, b, "--out", root / "bad", expect_error="sizes differ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default="blender")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="studio-vision-") as temp:
        test_camera(Path(temp), args.blender)
        test_comparison(Path(temp))
    print("Camera fitting and view comparison checks passed.")
