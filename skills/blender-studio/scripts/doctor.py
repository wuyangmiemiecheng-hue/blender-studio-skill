"""Read-only discovery by default. Optional Blender CLI install, then a factory-background probe."""
import argparse
import glob
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

MARKER = "STUDIO_PROBE="
PROBE = """import bpy, json, sys
print('STUDIO_PROBE='+json.dumps(dict(blender=bpy.app.version_string, python=sys.version.split()[0],
    executable=bpy.app.binary_path, addons=bpy.utils.user_resource('SCRIPTS', path='addons', create=False),
    background=bpy.app.background)))
"""


def candidates():
    system = platform.system()
    if os.environ.get("BLENDER_EXE"):
        yield os.environ["BLENDER_EXE"]
    if found := shutil.which("blender"):
        yield found
    if system == "Windows":
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                yield winreg.QueryValue(hive, r"Software\Microsoft\Windows\CurrentVersion\App Paths\blender.exe").strip('"')
            except OSError:
                pass
        for key in ("ProgramFiles", "ProgramW6432", "LOCALAPPDATA"):
            if os.environ.get(key):
                base = Path(os.environ[key])
                for folder in (base, base / "Programs"):
                    yield from sorted(folder.glob("Blender Foundation/Blender*/blender.exe"), reverse=True)
        for drive in ("C:", "D:", "E:"):
            yield Path(drive + "/Blender/blender.exe")
            yield from Path(drive + "/").glob("blender-*/blender.exe")
    elif system == "Darwin":
        for parent in ("/Applications", Path.home() / "Applications"):
            yield from sorted(Path(parent).glob("Blender*.app/Contents/MacOS/Blender"), reverse=True)
    elif system == "Linux":
        for pattern in ("/opt/blender*/blender", "/usr/local/blender*/blender",
                        "/usr/bin/blender", "/snap/bin/blender", "~/blender*/blender"):
            yield from sorted(glob.glob(os.path.expanduser(pattern)), reverse=True)


def discover(explicit):
    result = []
    for raw in ([explicit] if explicit else candidates()):
        p = Path(raw).expanduser().absolute()
        if p.is_file() and os.access(p, os.X_OK) and p not in result:
            result.append(p)
    return result


def installer():
    plans = {"Windows": [["winget", "install", "--id", "BlenderFoundation.Blender", "-e", "--source", "winget"]],
             "Darwin": [["brew", "install", "--cask", "blender"]],
             "Linux": [["apt-get", "install", "blender"], ["dnf", "install", "blender"],
                       ["pacman", "-S", "blender"], ["zypper", "install", "blender"]]}
    for cmd in plans.get(platform.system(), []):
        if exe := shutil.which(cmd[0]):
            return [exe, *cmd[1:]]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blender", help="Exact trusted Blender executable to select")
    ap.add_argument("--probe", action="store_true", help="Launch selected Blender without a project or user preferences")
    ap.add_argument("--install", action="store_true", help="Try package manager once if absent, then probe")
    args = ap.parse_args()
    paths = discover(args.blender)
    plan = installer()
    result = {"system": platform.system(), "tools": {n: shutil.which(n) for n in ("git", "ffmpeg", "ffprobe", "codex")},
              "python": sys.version.split()[0], "candidates": list(map(str, paths)),
              "install_command": None if paths or args.blender else plan}

    def finish(code, status):
        print(json.dumps(dict(result, status=status), ensure_ascii=False, indent=2))
        return code

    if not paths and args.blender:
        return finish(2, "invalid_explicit_path")
    if not paths and args.install and plan:
        try:
            proc = subprocess.run(plan, stdout=sys.stderr, timeout=1200)
            result["install_exit"] = proc.returncode
        except (OSError, subprocess.TimeoutExpired) as exc:
            result["install_error"] = str(exc)
        paths = discover(None)
        result["candidates"] = list(map(str, paths))
    if not paths:
        return finish(2, "not_found_see_references_setup")
    if not (args.probe or args.install):
        return finish(0, "found_unverified")
    if len(paths) > 1 and not args.blender:
        return finish(3, "select_with_--blender")
    try:
        proc = subprocess.run([str(paths[0]), "--background", "--factory-startup", "--disable-autoexec",
                               "--python-exit-code", "1", "--python-expr", PROBE],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        line = next((s for s in proc.stdout.splitlines() if s.startswith(MARKER)), "")
        if proc.returncode or not line:
            result["error"] = (proc.stdout + proc.stderr)[-1200:]
            return finish(4, "probe_failed")
        result["probe"] = json.loads(line[len(MARKER):])
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        result["error"] = str(exc)
        return finish(4, "probe_failed")
    return finish(0, "background_ready")


if __name__ == "__main__":
    raise SystemExit(main())
