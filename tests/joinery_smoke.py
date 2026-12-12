"""Test fabrication dimensions, opening limits and a saved Blender copy."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

SKILL = Path(__file__).resolve().parents[1] / "skills" / "blender-studio"
sys.path.insert(0, str(SKILL / "scripts"))
from joinery import plan

CONFIG = SKILL / "assets" / "window-seat.json"


def extents(row):
    assert row["yaw"] == 0
    return [(a+b, a+b+c) for a,b,c in zip(row["origin_mm"],row["corner_mm"],row["size_mm"])]


def test_layout():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    rows = plan(config)
    assert len(rows) == 51
    for a,b in combinations(rows,2):
        # In the default assembly two boards may touch but must not overlap.
        assert any(min(t,v)-max(s,u) < 1e-6 for (s,t),(u,v) in zip(extents(a),extents(b))), (a,b)
    doors = [row for row in rows if row["part"].startswith("Door.")]
    assert len(doors) == 4 and all(r["size_mm"] == [596.25,18,854] for r in doors)
    lip = next(row for row in rows if row["part"] == "Lip")
    assert extents(lip) == [(600,3000),(-120,-100),(2560,2640)]
    config["components"][3]["bays"] = 3
    assert next(r for r in plan(config) if r["part"] == "Door.0")["size_mm"][0] == 796
    for i,key,value in [(0,"opening",[600,900,3400,1550]), (3,"panel",900), (1,"shelves",-1),
                        (2,"yaw",float("nan")), (4,"id","Base"), (5,"clearance",[0,80])]:
        spec = json.loads(CONFIG.read_text(encoding="utf-8"))
        spec["components"][i][key] = value
        try:
            plan(spec)
        except ValueError:
            continue
        raise AssertionError((key,value))


def test_copy(blender, tmp):
    def run(*cmd, success=True):
        result = subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec",
                                 "--python-exit-code", "1", *cmd], capture_output=True, timeout=90)
        assert (result.returncode == 0) == success, result.stdout + result.stderr

    script = ["-P", SKILL/"scripts"/"joinery.py", "--", "--config", CONFIG, "--out"]
    run(*script, tmp/"one")
    source = tmp/"one"/"assembly.blend"
    digest = sha256(source.read_bytes()).digest()
    run(*script, tmp/"one", success=False)
    run(source, *script, tmp/"two")
    assert sha256(source.read_bytes()).digest() == digest
    run(tmp/"two"/"assembly.blend", "--python-expr",
        "import bpy; assert abs(bpy.data.objects['Base.Door.0'].dimensions.x - .59625) < 1e-5",
        "-P", SKILL/"scripts"/"inspect_scene.py", "--", "--json", tmp/"check.json")
    report = json.loads((tmp/"check.json").read_text(encoding="utf-8"))
    assert report["objects"] == dict(EMPTY=12, MESH=102, LIGHT=2, CAMERA=1)
    parts = json.loads((tmp/"two"/"parts.json").read_text(encoding="utf-8"))["parts"]
    first = json.loads((tmp/"one"/"parts.json").read_text(encoding="utf-8"))["parts"]
    names = {row["object"] for row in parts}
    assert len(names) == 51 and names.isdisjoint(row["object"] for row in first)
    run(tmp/"two"/"assembly.blend", "--python-expr",
        f"import bpy; assert all(n in bpy.context.scene.objects for n in {sorted(names)!r})")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--blender", default="blender")
    test_layout()
    with TemporaryDirectory(prefix="studio-cabinet-") as folder:
        test_copy(cli.parse_args().blender, Path(folder))
    print("Joinery and scene copy checks passed.")
