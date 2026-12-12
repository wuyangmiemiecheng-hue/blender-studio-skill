"""Fully decode the first video stream. Optionally check CFR tolerances and produce a contact sheet."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def run(*args):
    return subprocess.run(list(map(str, args)), check=True, capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def check(args):
    info = json.loads(run("ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,codec_name,pix_fmt,width,height,duration,avg_frame_rate,start_time",
                          "-of", "json", args.video))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not v:
        raise ValueError("No video stream")
    pts = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
                         "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", args.video))["frames"]
    hashes = run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", args.video,
                 "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "framemd5", "-")
    values = [s.split(",")[-1].strip() for s in hashes.splitlines() if s and not s.startswith("#")]
    n = len(values)
    if n < 1 or n != len(pts):
        raise ValueError("FFprobe and decoded frame count disagree or empty stream")
    timestamps = [float(t["best_effort_timestamp_time"]) for t in pts]
    errors = []
    if args.frames is not None and n != args.frames:
        errors.append("frame count")
    if args.size and f"{v['width']}x{v['height']}" != args.size:
        errors.append("size")
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        errors.append("non-increasing timestamps")
    if args.fps:
        rate = float(Fraction(args.fps))
        drift = max(abs(t - timestamps[0] - i / rate) for i, t in enumerate(timestamps))
        if drift > 0.0011 or abs(float(Fraction(v["avg_frame_rate"])) - rate) > 0.001:
            errors.append("CFR or average fps")
        if "duration" not in v or abs(float(v["duration"]) - n / rate) > 0.0011:
            errors.append("video duration unverified or mismatched")
    if args.silent and any(s["codec_type"] == "audio" for s in info["streams"]):
        errors.append("unexpected audio")
    if args.sheet:
        indices = sorted({round(i * (n - 1) / 8) for i in range(9)})
        select = "+".join(f"eq(n\\,{i})" for i in indices)
        run("ffmpeg", "-nostdin", "-v", "error", "-n", "-i", args.video, "-map", "0:v:0",
            "-vf", f"select={select},scale=320:-2,tile=3x3:nb_frames={len(indices)}:padding=4",
            "-frames:v", "1", "-q:v", "2", args.sheet)
        info["sheet_frame_indices_zero_based"] = indices
    info.update(decoded=n, adjacent_exact_repeats_to_zero_based=[
        i for i in range(1, n) if values[i] == values[i - 1]], errors=errors)
    print(json.dumps(info, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video", type=Path)
    cli.add_argument("--fps", help="Expected constant fps, e.g. 24 or 30000/1001")
    cli.add_argument("--frames", type=int)
    cli.add_argument("--size", help="Expected size e.g. 1080x1920")
    cli.add_argument("--silent", action="store_true", help="Require no audio stream")
    cli.add_argument("--sheet", type=Path, help="New .jpg file")
    try:
        sys.exit(check(cli.parse_args()))
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.stderr or str(exc))
    except (KeyError, OSError, ValueError, ZeroDivisionError) as exc:
        sys.exit(str(exc))
