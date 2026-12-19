"""Shared fixtures: render catalogue parts once per session and parse constants."""
import math
import os
import re
import subprocess
import time
from pathlib import Path

import pytest
import trimesh
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
OPENSCAD = os.environ.get("OPENSCAD", "openscad")

SPECS = yaml.safe_load((ROOT / "tests" / "specs.yaml").read_text())

_ASSIGN = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*([^;]+);", re.M)


def load_constants():
    """Evaluate top-level UPPER_CASE assignments from the core files, in order."""
    env = {"sqrt": math.sqrt, "max": max, "min": min}
    for name in ("standard.scad", "openlock.scad"):
        text = (ROOT / "core" / name).read_text()
        text = re.sub(r"//.*", "", text)
        for key, expr in _ASSIGN.findall(text):
            try:
                env[key] = eval(expr, {"__builtins__": {}}, env)
            except Exception:  # non-numeric constants are not needed by tests
                pass
    return env


CONST = load_constants()


def ev(expr):
    return float(eval(str(expr), {"__builtins__": {}}, CONST))


class Rendered:
    def __init__(self, part, stl, stderr, seconds, returncode):
        self.part = part
        self.stl = stl
        self.stderr = stderr
        self.seconds = seconds
        self.returncode = returncode
        self._mesh = None

    @property
    def mesh(self):
        if self._mesh is None:
            self._mesh = trimesh.load_mesh(self.stl, process=True)
        return self._mesh

    def slots(self):
        """Parse ECHO: "OPENLOCK_SLOT", [x, y, z], rot lines."""
        pat = re.compile(r'ECHO: "OPENLOCK_SLOT", \[([^\]]+)\], ([-\d.e]+)')
        out = []
        for m in pat.finditer(self.stderr):
            xyz = [float(v) for v in m.group(1).split(",")]
            out.append((xyz, float(m.group(2))))
        return out


_cache = {}


def render(part):
    if part in _cache:
        return _cache[part]
    OUT.mkdir(exist_ok=True)
    local = ROOT / "local.scad"
    if not local.exists():
        local.write_text("// local overrides (git-ignored)\n")
    stl = OUT / f"{part}.stl"
    if stl.exists():
        stl.unlink()
    t0 = time.monotonic()
    proc = subprocess.run(
        [OPENSCAD, "-o", str(stl), "-D", f'part="{part}"', str(ROOT / "catalogue.scad")],
        capture_output=True, text=True, timeout=300,
    )
    r = Rendered(part, stl, proc.stderr, time.monotonic() - t0, proc.returncode)
    _cache[part] = r
    return r


@pytest.fixture(params=sorted(SPECS), ids=sorted(SPECS))
def part(request):
    name = request.param
    return name, SPECS[name], render(name)
