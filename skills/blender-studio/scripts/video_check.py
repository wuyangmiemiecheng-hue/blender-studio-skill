"""Fully decode the first video stream. Optionally check CFR tolerances and produce a contact sheet."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

from scene_qa import add_ranges, check_ranges, must_move, positive


def flash_candidates(args, n):
    """Locate a one-frame mean luminance excursion followed by a reversal."""
    pixels = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(args.video),
         "-map", "0:v:0", "-vf", "scale=32:18:flags=area,format=gray", "-fps_mode",
         "passthrough", "-f", "rawvideo", "-"], check=True, stdout=subprocess.PIPE).stdout
    size = 32 * 18
    if len(pixels) != n * size:
        raise ValueError("Luminance sample count disagrees with frame count")
    levels = [sum(pixels[i:i + size])/size for i in range(0, len(pixels), size)]
    candidates = []
    for i in range(1, n - 1):
        a, b, c = levels[i-1:i+2]
        if (b-a)*(c-b) < 0 and min(abs(b-a), abs(c-b)) >= args.flash_threshold:
            candidates.append(dict(frame=args.first_frame+i, mean_gray=[round(v, 2) for v in (a,b,c)]))
    return candidates


def run(*args):
    return subprocess.run(list(map(str, args)), check=True, capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def check(args):
    if args.json and args.json.exists():
        raise FileExistsError(args.json)
    if args.flash_threshold and args.flash_threshold > 255:
        raise ValueError("--flash-threshold must be in (0, 255]")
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
    try:
        check_ranges(args, args.first_frame, args.first_frame + n - 1)
    except ValueError as exc:
        # A truncated export can invalidate an otherwise correct shot range.
        # Still write the actual frame count and timing diagnostics.
        errors.append(str(exc))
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
    repeats = [i for i in range(1, n) if values[i] == values[i - 1]]
    if args.moving or args.flash_threshold:
        unexpected = [args.first_frame+i for i in repeats if must_move(args, args.first_frame+i)]
        flashes = flash_candidates(args, n) if args.flash_threshold else []
        if unexpected:
            errors.append("unexpected repeated frames")
        if flashes:
            errors.append("possible single-frame flashes")
        if args.flash_threshold and n < 3:
            errors.append("flash test requires at least three frames")
        info["qa"] = dict(first_frame=args.first_frame, moving=args.moving, allow_hold=args.allow_hold,
                          unexpected_repeats_to=unexpected, flash_threshold=args.flash_threshold,
                          flash_candidates=flashes)
    info.update(decoded=n, adjacent_exact_repeats_to_zero_based=repeats, errors=errors)
    report = json.dumps(info, indent=2)
    if args.json:
        with args.json.open("x", encoding="utf-8") as output:
            output.write(report + "\n")
    print(report)
    return int(bool(errors))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video", type=Path)
    cli.add_argument("--fps", help="Expected constant fps, e.g. 24 or 30000/1001")
    cli.add_argument("--frames", type=int)
    cli.add_argument("--size", help="Expected size e.g. 1080x1920")
    cli.add_argument("--silent", action="store_true", help="Require no audio stream")
    cli.add_argument("--sheet", type=Path, help="New .jpg file")
    add_ranges(cli)
    cli.add_argument("--first-frame", type=int, default=1, help="Frame number of first decoded frame (default 1)")
    cli.add_argument("--flash-threshold", type=positive, help="Minimum mean gray change on both sides (0–255)")
    cli.add_argument("--json", type=Path, help="New JSON report file")
    try:
        sys.exit(check(cli.parse_args()))
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.stderr or str(exc))
    except (KeyError, OSError, ValueError, ZeroDivisionError) as exc:
        sys.exit(str(exc))
