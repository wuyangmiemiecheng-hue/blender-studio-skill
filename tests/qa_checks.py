"""Use Python 3.10+, FFmpeg/FFprobe on PATH, --blender PATH or BLENDER for Blender."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "blender-studio" / "scripts"
BACKGROUND = ["-b", "--factory-startup", "--disable-autoexec"]
VIDEO = [sys.executable, "-B", SCRIPTS / "video_check.py"]


def run(*cmd, success=True, data=None):
    proc = subprocess.run(cmd, input=data, capture_output=True, timeout=120)
    if (proc.returncode == 0) != success:
        raise AssertionError((cmd, proc.returncode, (proc.stdout+proc.stderr).decode(errors="replace")))
    return proc.stdout.decode(errors="replace")


def scene(blender, file, report, *options, success=True):
    run(blender, *BACKGROUND, file, "--python-exit-code", "1", "-P", SCRIPTS/"inspect_scene.py",
        "--", "--json", report, "--motion", *options, success=success)
    return json.loads(report.read_text(encoding="utf-8"))["motion"]


def test_scenes(tmp, blender):
    run(blender, *BACKGROUND, "--python-exit-code", "1", "-P", SCRIPTS/"studio_demo.py",
        "--", "--seconds", "2", "--fps", "12", "--out", tmp/"demo")
    good = scene(blender, tmp/"demo"/"studio.blend", tmp/"good.json", "--moving", "1:24",
                 "--clearance-m", "0.05", "--max-step-m", "0.5", "--max-turn-deg", "15",
                 "--subject", "Paper", "--min-visible", "0.25")
    assert good["qa"]["passed"] and len(good["frames"]) == 24
    bad = tmp/"bad.blend"
    run(blender, *BACKGROUND, "--python-exit-code", "1", "-P", ROOT/"tests"/"qa_fixture.py", "--", bad)
    assert "qa" not in scene(blender, bad, tmp/"legacy.json")
    checked = scene(blender, bad, tmp/"bad.json", "--moving", "1:4", "--allow-hold", "4:4",
                    "--max-step-m", "0.1", "--max-turn-deg", "15", "--clearance-m", "0.05",
                    "--subject", "Product", success=False)
    findings = checked["qa"]["findings"]
    keys = {(f["frame"], f["kind"]) for f in findings}
    assert keys == {(2, "translation_hold"), (3, "step_jump"), (3, "turn_jump"),
                    (1, "low_clearance"), (2, "low_clearance"), (3, "path_crossing"),
                    *((f, "subject_visibility") for f in range(1,5))}, findings
    assert any(f.get("blocked_by", {}).get("Screen") for f in findings)
    assert all(f["object"] == "Wall" for f in findings if "object" in f)


def test_video(tmp):
    original = ROOT / "examples" / "studio-arc.mp4"
    good = json.loads(run(*VIDEO, original, "--moving", "1:312", "--flash-threshold", "24",
                          "--size", "768x432", "--fps", "24", "--frames", "312", "--silent"))
    assert not good["errors"] and good["qa"]["flash_candidates"] == []
    fixture = tmp / "test.mkv"
    raw = b"".join(bytes([v]) * (64*36) for v in [32,48,48,240,64,80])
    run("ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "gray",
        "-s", "64x36", "-r", "24", "-i", "pipe:0", "-c:v", "ffv1", fixture, data=raw)
    legacy = json.loads(run(*VIDEO, fixture))
    assert legacy["adjacent_exact_repeats_to_zero_based"] == [2] and "qa" not in legacy
    branch = [*VIDEO, fixture, "--first-frame", "101", "--moving", "101:106"]
    target = tmp / "movie.json"
    run(*branch, "--flash-threshold", "24", "--json", target, success=False)
    qa = json.loads(target.read_text(encoding="utf-8"))["qa"]
    assert qa["unexpected_repeats_to"] == [103] and [f["frame"] for f in qa["flash_candidates"]] == [104]
    run(*branch, "--allow-hold", "103:103")
    run(*branch, "--json", target, success=False)
    short = json.loads(run(*branch, "--moving", "101:107", "--frames", "7", success=False))
    assert "frame count" in short["errors"] and any("outside" in e for e in short["errors"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
    args = cli.parse_args()
    with TemporaryDirectory(prefix="studio-checks-") as folder:
        test_scenes(Path(folder), args.blender)
        test_video(Path(folder))
    print("Scene and video QA checks passed.")
