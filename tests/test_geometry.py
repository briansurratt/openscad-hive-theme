"""Geometry tests for every part in specs.yaml (parametrised via the `part` fixture)."""
import numpy as np
import pytest

from conftest import CONST, ev
from checks import bad_overhang, in_slot_envelope

TOL = 0.05
RENDER_BUDGET_S = 120


def _ok(r):
    assert r.returncode == 0, f"OpenSCAD failed for {r.part}:\n{r.stderr[-2000:]}"
    assert r.stl.exists() and r.stl.stat().st_size > 0, f"no STL for {r.part}"


def _env(slot, pts):
    return in_slot_envelope(slot, pts, CONST["SLOT_MOUTH_W"] / 2, CONST["SLOT_D"],
                            CONST["SLOT_H"] / 2)


def test_renders_within_budget(part):
    name, spec, r = part
    _ok(r)
    assert r.seconds < RENDER_BUDGET_S, f"{name} took {r.seconds:.1f}s"


def test_no_openscad_warnings(part):
    name, spec, r = part
    _ok(r)
    warnings = [l for l in r.stderr.splitlines() if "WARNING" in l]
    assert not warnings, f"{name}: {warnings}"


def test_sits_at_origin(part):
    name, spec, r = part
    _ok(r)
    assert np.allclose(r.mesh.bounds[0], [0, 0, 0], atol=TOL), r.mesh.bounds[0]


def test_footprint(part):
    name, spec, r = part
    _ok(r)
    want = [ev(v) for v in spec["footprint"]]
    assert r.mesh.extents[0] == pytest.approx(want[0], abs=TOL)
    assert r.mesh.extents[1] == pytest.approx(want[1], abs=TOL)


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
    """Downward faces steeper than MAX_OVERHANG are allowed only on the bed and inside
    slot envelopes (slot roofs are short bridges, at most SLOT_MOUTH_W wide) and pin holes
    (the flat of the D is a bridge under PIN_HOLE_D wide)."""
    name, spec, r = part
    _ok(r)
    slots = r.slots()

    def exempt(c):
        m = np.zeros(len(c), dtype=bool)
        for s in slots:
            m |= _env(s, c)
        for h in r.pin_holes():
            m |= in_slot_envelope(h, c, CONST["PIN_HOLE_D"] / 2, CONST["PIN_HOLE_DEPTH"],
                                  CONST["PIN_HOLE_D"] / 2)
        return m

    area, where = bad_overhang(r.mesh, CONST["MAX_OVERHANG"], exempt)
    assert area < 0.5, f"{name}: {area:.2f} mm² of overhang beyond limit, e.g. {where}"


def test_slot_count(part):
    name, spec, r = part
    _ok(r)
    slots = r.slots()
    assert len(slots) == spec["slots"]
    for kind, n in spec.get("slot_kinds", {}).items():
        assert sum(s.kind == kind for s in slots) == n, f"{name}: {kind}"


def test_slots_on_pitch(part):
    """Slots of the listed kinds sit at 1.5" + k * 3" along their face (decision 34)."""
    name, spec, r = part
    _ok(r)
    p, first = CONST["SLOT_PITCH"], CONST["SLOT_FIRST"]
    for s in r.slots():
        if s.kind not in spec.get("pitch_kinds", []):
            continue
        axis = int(np.argmax(np.abs(s.u)))
        frac = ((s.o[axis] - first) / p) % 1.0
        assert min(frac, 1 - frac) < TOL / p, f"{name}: slot at {s.o} off the 3\" pitch"


def test_slot_material(part):
    """At least MIN_FEATURE of plastic around every slot: sample points just outside the
    envelope's sides, top, bottom and back; each must be inside the solid."""
    name, spec, r = part
    _ok(r)
    m, mf = r.mesh, CONST["MIN_FEATURE"] - 0.05
    hw, d, hh = CONST["SLOT_MOUTH_W"] / 2, CONST["SLOT_D"], CONST["SLOT_H"] / 2
    for s in r.slots():
        pts = []
        for v in np.linspace(0.5, d, 6):
            for w in np.linspace(-hh, hh, 3):
                pts += [(hw + mf, v, w), (-hw - mf, v, w)]
            for u in np.linspace(-hw, hw, 5):
                pts += [(u, v, hh + mf), (u, v, -hh - mf)]
        for u in np.linspace(-hw + 1, hw - 1, 4):
            for w in np.linspace(-hh, hh, 3):
                pts.append((u, d + mf, w))
        loc = np.array(pts)
        world = s.po + loc[:, :1] * s.pu + loc[:, 1:2] * s.pv + loc[:, 2:] * s.pw
        inside = m.contains(world)
        assert inside.all(), f"{name}: thin wall near slot at {s.o}: {world[~inside][:3].round(2)}"


def test_pin_hole_count(part):
    name, spec, r = part
    _ok(r)
    assert len(r.pin_holes()) == spec.get("pin_holes", 0)


def test_pin_hole_material(part):
    """At least MIN_FEATURE of plastic beside, above, below and behind every pin hole."""
    name, spec, r = part
    _ok(r)
    far, d = CONST["PIN_HOLE_D"] / 2 + CONST["MIN_FEATURE"] - 0.05, CONST["PIN_HOLE_DEPTH"]
    roof = CONST["PIN_H"] - CONST["PIN_D"] / 2 + CONST["FIT_CLEARANCE"] + CONST["MIN_FEATURE"] - 0.05   # over the flat
    pts = [(far * np.cos(a), v, min(far * np.sin(a), roof)) for v in np.linspace(1, d, 5)
           for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    pts += [(u, d + CONST["MIN_FEATURE"] - 0.05, 0) for u in (-1.5, 0, 1.5)]
    loc = np.array(pts)
    for h in r.pin_holes():
        inside = r.mesh.contains(h.po + loc[:, :1] * h.pu + loc[:, 1:2] * h.pv + loc[:, 2:] * h.pw)
        assert inside.all(), f"{name}: thin wall near pin hole at {h.o}"


def test_peg_and_hole_counts(part):
    name, spec, r = part
    _ok(r)
    assert len(r.pegs()) == spec.get("pegs", 0)
    assert len(r.holes()) == spec.get("holes", 0)


def test_volume_budget(part):
    name, spec, r = part
    _ok(r)
    if "max_volume_cm3" in spec:
        assert r.mesh.volume / 1000 < spec["max_volume_cm3"]
