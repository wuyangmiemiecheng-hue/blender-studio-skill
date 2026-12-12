"""Run with system Python and --blender PATH. All files live in a temporary directory."""
import argparse
import hashlib
import json
from math import dist
from pathlib import Path
import subprocess
import tempfile


SKILL = Path(__file__).resolve().parents[1] / "skills" / "blender-studio"
CONFIG = SKILL / "assets" / "camera-path.json"
SCRIPT = SKILL / "scripts" / "camera_path.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default="blender")
    args = parser.parse_args()

    def run(*commands, expect_error=None):
        proc = subprocess.run([args.blender, "-b", "--factory-startup", "--disable-autoexec",
                               "--python-exit-code", "1", *commands],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        log = proc.stdout + proc.stderr
        if expect_error:
            assert proc.returncode and expect_error in log, log
        else:
            assert proc.returncode == 0, log

    with tempfile.TemporaryDirectory(prefix="studio-path-") as folder:
        root = Path(folder)
        shot = root / "shot"
        command = ["-P", SCRIPT, "--", "--config", CONFIG, "--out", shot]
        run(*command)
        run(*command, expect_error="FileExistsError")
        report = json.loads((shot / "camera-path.json").read_text(encoding="utf-8"))
        frames = report["frames"]
        assert len(frames) == 192
        for key in report["config"]["waypoints"]:
            for field in ("eye", "look_at"):
                assert dist(frames[key["frame"]-1][field], key[field]) < 1e-5
        assert all(row["step"] > 1e-6 for row in frames[1:175])
        assert abs(frames[84]["speed"] - frames[85]["speed"]) < .02
        assert all(row["step"] < 1e-6 and row["turn_deg"] < 1e-4 for row in frames[175:])

        source = root / "source.blend"
        run("--python-expr", "import bpy; s=bpy.context.scene; "
            "s.timeline_markers.new('Cut',frame=5).camera=s.camera; "
            f"bpy.ops.wm.save_as_mainfile(filepath={str(source)!r})")
        digest = hashlib.sha256(source.read_bytes()).digest()
        cfg = report["config"]
        cfg.update(fps=30, resolution=[720, 1280], end_frame=200)
        cfg["waypoints"].insert(2, dict(cfg["waypoints"][1], frame=95))
        config = root / "custom.json"
        config.write_text(json.dumps(cfg), encoding="utf-8")
        copy = root / "copy"
        run(source, "-P", SCRIPT, "--", "--config", config, "--out", copy)
        assert hashlib.sha256(source.read_bytes()).digest() == digest
        result = json.loads((copy / "camera-path.json").read_text(encoding="utf-8"))
        assert result["summary"]["unbound_markers"][0]["marker"] == "Cut"
        run(copy / "camera-path.blend", "--python-expr",
            "import bpy, pathlib; r=bpy.context.scene.render; "
            "assert bpy.context.active_object == bpy.context.scene.camera; "
            "assert bpy.context.selected_objects == [bpy.context.scene.camera]; "
            f"assert pathlib.Path(bpy.path.abspath(r.filepath)).resolve() == pathlib.Path({str(copy / 'frames' / 'path_')!r})",
            "-P", SKILL / "scripts" / "inspect_scene.py", "--", "--motion", "--json", root / "check.json")
        check = json.loads((root / "check.json").read_text(encoding="utf-8"))
        assert check["objects"]["CAMERA"] == 2 and check["objects"]["MESH"] == 1
        assert check["fps"] == 30 and check["resolution"] == [720, 1280]
        assert check["motion"]["summary"]["cuts"] == []
        assert check["motion"]["summary"]["pose_hold_to"] == [*range(86, 96), *range(176, 201)]
        cfg["waypoints"][2]["frame"] = 85
        config.write_text(json.dumps(cfg), encoding="utf-8")
        run("-P", SCRIPT, "--", "--config", config, "--out", root / "bad", expect_error="increase strictly")
        assert not (root / "bad").exists()
    print("Camera path checks passed.")


if __name__ == "__main__":
    main()
