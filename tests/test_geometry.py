"""Geometry tests for every part in specs.yaml.

Each test is parametrised over the catalogue via the `part` fixture.
"""
import math

import numpy as np
import pytest

from conftest import CONST, ev
from checks import bad_overhang

TOL = 0.05          # mm, bounding-box tolerance
Z_EPS = 0.02        # mm, how close a face must be to a z level to count as "on" it
RENDER_BUDGET_S = 60


def _ok(r):
    assert r.returncode == 0, f"OpenSCAD failed for {r.part}:\n{r.stderr[-2000:]}"
    assert r.stl.exists() and r.stl.stat().st_size > 0, f"no STL for {r.part}"


def test_renders_within_budget(part):
    name, spec, r = part
    _ok(r)
    assert r.seconds < RENDER_BUDGET_S, f"{name} took {r.seconds:.1f}s"


def test_sits_at_origin(part):
    name, spec, r = part
    _ok(r)
    lo = r.mesh.bounds[0]
    assert np.allclose(lo, [0, 0, 0], atol=TOL), f"{name} min corner {lo}"


def test_footprint(part):
    name, spec, r = part
    _ok(r)
    size = r.mesh.extents
    want = [ev(v) for v in spec["footprint"]]
    assert size[0] == pytest.approx(want[0], abs=TOL), f"x {size[0]} != {want[0]}"
    assert size[1] == pytest.approx(want[1], abs=TOL), f"y {size[1]} != {want[1]}"


def test_height(part):
    name, spec, r = part
    _ok(r)
    assert r.mesh.extents[2] == pytest.approx(ev(spec["height"]), abs=TOL)


def test_watertight(part):
    name, spec, r = part
    _ok(r)
    assert r.mesh.is_watertight, f"{name} is not watertight"
    assert r.mesh.volume > 0


def test_no_overhang_beyond_limit(part):
    """Area of downward faces steeper than MAX_OVERHANG (from vertical) must be ~0,
    excluding faces on the bed (z=0) and on declared bridge heights."""
    name, spec, r = part
    _ok(r)
    allowed_z = [0.0] + [ev(bz) for bz in spec.get("bridges_z", [])]
    area, zs = bad_overhang(r.mesh, CONST["MAX_OVERHANG"], allowed_z)
    assert area < 0.5, f"{name}: {area:.2f} mm² of overhang beyond limit at z={zs}"


def test_no_openscad_warnings(part):
    name, spec, r = part
    _ok(r)
    warnings = [l for l in r.stderr.splitlines() if "WARNING" in l]
    assert not warnings, f"{name}: {warnings}"


def test_bridges_only_inside_slots(part):
    """Declared bridges are allowed only as OpenLOCK slot roofs: every ceiling face at a
    bridge height must lie within the footprint of an echoed slot."""
    name, spec, r = part
    _ok(r)
    m = r.mesh
    slots = r.slots()
    half_w = CONST["SLOT_CHAMBER_W"] / 2 + TOL
    depth = CONST["SLOT_DEPTH"] + TOL
    zs = m.triangles[:, :, 2]
    for bz in spec.get("bridges_z", []):
        z = ev(bz)
        on = np.all(np.abs(zs - z) < Z_EPS, axis=1) & (m.face_normals[:, 2] < -0.99)
        for c in m.triangles_center[on]:
            inside = False
            for (sx, sy, _), rot in slots:
                a = math.radians(-rot)
                dx, dy = c[0] - sx, c[1] - sy
                lx = dx * math.cos(a) - dy * math.sin(a)
                ly = dx * math.sin(a) + dy * math.cos(a)
                if abs(lx) <= half_w and -TOL <= ly <= depth:
                    inside = True
                    break
            assert inside, f"{name}: ceiling at {c.round(2)} (z={z}) is outside every slot"


def test_slot_count(part):
    name, spec, r = part
    _ok(r)
    assert len(r.slots()) == spec["slots"], f"{name}: slots {r.slots()}"


def test_slots_on_grid_edges(part):
    """Each slot mouth lies on a declared grid edge, centred on a cell (k + 0.5) * GRID."""
    name, spec, r = part
    _ok(r)
    g = CONST["GRID"]
    edges = {k: [ev(v) for v in vs] for k, vs in spec["slot_edges"].items()}
    for (x, y, z), rot in r.slots():
        on_x = any(abs(x - e) < TOL for e in edges.get("x", []))
        on_y = any(abs(y - e) < TOL for e in edges.get("y", []))
        assert on_x or on_y, f"{name}: slot at {(x, y)} not on a declared edge {edges}"
        along = y if on_x else x
        frac = (along / g) % 1.0
        assert abs(frac - 0.5) < TOL / g, f"{name}: slot at {(x, y)} not centred on a cell"


def test_volume_budget(part):
    name, spec, r = part
    _ok(r)
    if "max_volume_cm3" in spec:
        assert r.mesh.volume / 1000 < spec["max_volume_cm3"]
