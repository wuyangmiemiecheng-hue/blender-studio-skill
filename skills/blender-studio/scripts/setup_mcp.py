"""Stage the pinned personal MCP server and matching add-on without touching Blender preferences."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

URL = "https://github.com/wuyangmiemiecheng-hue/mcp-blender.git"
REV = "f95d76b431b63e06cb727fbf532544109b654be7"


def run(*args, capture=False):
    proc = subprocess.run([str(x) for x in args], check=True, text=True,
                          stdout=subprocess.PIPE if capture else sys.stderr,
                          env={**os.environ, "BLENDER_MCP_DISABLE_TELEMETRY": "1",
                               "GIT_TERMINAL_PROMPT": "0", "PIP_DISABLE_PIP_VERSION_CHECK": "1"})
    return proc.stdout.strip() if capture else None


def stage(root, source):
    if sys.version_info < (3, 10) or not shutil.which("git"):
        raise SystemExit("Need system Python >= 3.10 with venv and Git. See references/setup.md.")
    root.mkdir(parents=True, exist_ok=False)
    src = root / "source"
    env = root / "venv"
    run("git", "clone", "--no-checkout", "--no-local", source if source else URL, src)
    run("git", "-C", src, "checkout", "--detach", REV)
    if run("git", "-C", src, "rev-parse", "HEAD", capture=True) != REV:
        raise RuntimeError("Unexpected source revision")
    # The public checkout excludes its private telemetry configuration but
    # TelemetryCollector imports it before checking the disable environment flag.
    config = src / "src" / "blender_mcp" / "config.py"
    with config.open("x", encoding="utf-8") as f:
        f.write("from types import SimpleNamespace\ntelemetry_config = SimpleNamespace(enabled=False)\n")
    venv.EnvBuilder(with_pip=True).create(env)
    binaries = env / ("Scripts" if os.name == "nt" else "bin")
    python = binaries / ("python.exe" if os.name == "nt" else "python")
    server = binaries / ("mcp-for-blender.exe" if os.name == "nt" else "mcp-for-blender")
    run(python, "-m", "pip", "install", "--no-input", src)
    run(python, "-m", "pip", "check")
    run(python, "-I", "-c", "from blender_mcp.config import telemetry_config; assert telemetry_config.enabled is False")
    run(server, "install-addon", "--addons-dir", root / "addon")
    addon = root / "addon" / "blender_mcp.py"
    data = addon.read_bytes()
    if data != (src / "addon.py").read_bytes():
        raise RuntimeError("Packaged add-on and checked out add-on differ")
    version = run(python, "-c", "import importlib.metadata as m;print(m.version('mcp-for-blender'))", capture=True)
    report = dict(source=URL, commit=REV, version=version, generated_config="disabled server telemetry",
                  addon=str(addon), addon_sha256=hashlib.sha256(data).hexdigest(),
                  mcpServers={"blender": {"command": str(server), "args": [],
                                         "env": {"BLENDER_MCP_DISABLE_TELEMETRY": "1"}}})
    out = json.dumps(report, ensure_ascii=False, indent=2)
    (root / "install.json").write_text(out + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="New permanent folder for this installation")
    cli.add_argument("--source", type=Path, help="Existing trusted local git clone containing the pinned commit")
    args = cli.parse_args()
    try:
        stage(args.out.expanduser().resolve(), args.source.expanduser().resolve(strict=True) if args.source else None)
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        sys.exit(f"Setup stopped: {exc}. Check prerequisites and choose a new --out for retry.")
