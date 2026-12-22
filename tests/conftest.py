"""Shared fixtures: render catalogue parts once per session, parse constants and echoes."""
import ast
import math
import os
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import pytest
import trimesh
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
OPENSCAD = os.environ.get("OPENSCAD", "openscad")

SPECS = yaml.safe_load((ROOT / "tests" / "specs.yaml").read_text())

_ASSIGN = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*([^;]+);", re.M)


def load_constants():
    """Evaluate top-level UPPER_CASE assignments from core/standard.scad, in order.
    The OpenSCAD functions in standard.scad are mirrored here as Python lambdas."""
    env = {"sqrt": math.sqrt, "max": max, "min": min}
    text = re.sub(r"//.*", "", (ROOT / "core" / "standard.scad").read_text())
    for key, expr in _ASSIGN.findall(text):
        try:
            env[key] = eval(expr, {"__builtins__": {}}, env)
        except Exception:  # non-numeric constants are not needed by tests
            pass
    env["WALK_H"] = lambda h: h + env["TILE_T"]
    env["FACADE_H"] = lambda h: env["WALK_H"](h)
    env["END_SLOT_INSET_FOR"] = lambda h: (env["END_SLOT_INSET"] if h > env["SUPPORT_H_LOW"]
                                           else env["END_SLOT_INSET_LOW"])
    env["END_SLOT_Z"] = lambda h: [env["END_SLOT_INSET_FOR"](h),
                                   env["FACADE_H"](h) - env["END_SLOT_INSET_FOR"](h)]
    return env


CONST = load_constants()


def ev(expr):
    return float(eval(str(expr), {"__builtins__": {}}, CONST))


def _parse_echo(rest):
    return ast.literal_eval("[" + rest.replace("true", "True").replace("false", "False") + "]")


class Slot:
    """One echoed clip slot. Use-frame origin/axes are for assembly checks; print-frame
    origin/axes are in the rendered STL's coordinates (for overhang and material checks).
    Local axes: u = across the mouth (width), v = into the part (depth), w = slot height."""

    def __init__(self, kind, vals):
        self.kind = kind
        o, u, v, w, po, pu, pv, pw = [np.array(x, dtype=float) for x in vals]
        self.o, self.u, self.v, self.w = o, u, v, w
        self.po, self.pu, self.pv, self.pw = po, pu, pv, pw

    def local(self, pts):
        d = np.asarray(pts) - self.po
        return np.stack([d @ self.pu, d @ self.pv, d @ self.pw], axis=-1)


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

    def echoes(self, tag):
        out = []
        for line in self.stderr.splitlines():
            m = re.match(rf'ECHO: "{tag}", (.*)$', line)
            if m:
                out.append(_parse_echo(m.group(1)))
        return out

    def slots(self):
        return [Slot(e[0], e[1:]) for e in self.echoes("SLOT")]

    def pin_holes(self):
        """Echoed as (bump height, then the same frames as a slot). Local axes: u = across the
        prongs, v = into the part, w = the side with the flat. kind holds the bump height."""
        return [Slot(e[0], e[1:]) for e in self.echoes("PINHOLE")]

    def pegs(self):
        return [np.array(e[0], dtype=float) for e in self.echoes("PEG")]

    def holes(self):
        return [np.array(e[0], dtype=float) for e in self.echoes("HOLE")]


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
        capture_output=True, text=True, timeout=600,
    )
    r = Rendered(part, stl, proc.stderr, time.monotonic() - t0, proc.returncode)
    (OUT / f"{part}.log").write_text(proc.stderr)
    _cache[part] = r
    return r


@pytest.fixture(params=sorted(SPECS), ids=sorted(SPECS))
def part(request):
    name = request.param
    return name, SPECS[name], render(name)
