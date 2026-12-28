"""Test pieces for the 6.8mm floor tile's joining edge (issue #109, decisions 143, 144 and 147)."""
import numpy as np
import pytest

from conftest import CONST, render
from test_pin import in_hole, pin_in_hole_frame

THICK = 6.8
SKIN = CONST["MIN_FEATURE"]
HOLE_Z = SKIN + CONST["PIN_HOLE_D"] / 2                                       # axis above the underside
ROOF = CONST["PIN_H"] - CONST["PIN_D"] / 2 + CONST["FIT_CLEARANCE"]           # hole's flat above its axis
TOP = THICK - HOLE_Z                                                          # paving above the axis


@pytest.fixture(scope="module")
def plate():
    return render("edge_test")


def way_up(h):
    """How a piece is printed, from its hole's axis (pv) and flat (pw)."""
    if h.pw[2] > 0.9:
        return "flat"
    return {1: "face down", -1: "face up", 0: "on its side"}[round(h.pv[2])]


def test_one_pair_per_kind_of_edge(plate):
    """A tile printed standing up has joining edges at the bottom, top and sides (decision 147)."""
    assert sorted(way_up(h) for h in plate.pin_holes()) == \
        ["face down", "face up", "on its side", "on its side"]


def test_holes_use_the_default_bump(plate):
    assert {h.kind for h in plate.pin_holes()} == {CONST["PIN_BUMP"]}


def test_skin_is_1_6_above_and_below_the_hole(plate):
    """Decision 143: 1.6mm above the hole, paving included, and 1.6mm below."""
    assert TOP - ROOF == pytest.approx(SKIN, abs=0.02)
    v, r = 2.0, CONST["PIN_HOLE_D"] / 2
    for h in plate.pin_holes():
        solid = [[0, v, w] for w in (ROOF + 0.05, TOP - 0.05, -r - 0.05, -HOLE_Z + 0.05)]
        empty = [[0, v, w] for w in (ROOF - 0.05, TOP + 0.05, -r + 0.05, -HOLE_Z - 0.05)]
        assert plate.mesh.contains(in_hole(h, solid)).all()
        assert not plate.mesh.contains(in_hole(h, empty)).any()


def test_groove_is_filled_over_the_pin(plate):
    """Decision 147: MIN_FEATURE of plastic around the hole right up to its lead-in."""
    far = CONST["PIN_HOLE_D"] / 2 + SKIN - 0.05
    pts = [[far * np.cos(a), v, min(far * np.sin(a), TOP - 0.05)] for v in (CONST["PIN_LEAD"] + 0.05, 0.7, 1.0)
           for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
    pts += [[0, 0.05, TOP - 0.05]]                                            # level with the octagon at the seam
    for h in plate.pin_holes():
        assert plate.mesh.contains(in_hole(h, pts)).all()


def test_groove_stays_open_beside_the_fill(plate):
    for h in plate.pin_holes():
        assert not plate.mesh.contains(in_hole(h, [[u, 0.3, TOP - 0.3] for u in (-3.5, 3.5)])).any()


def test_seated_pin_touches_nothing(plate):
    pin = render("pin")
    pts = pin_in_hole_frame(np.concatenate([pin.mesh.vertices, pin.mesh.triangles_center]))
    pts = pts[pts[:, 1] > 0.01]
    for h in plate.pin_holes():
        assert not plate.mesh.contains(in_hole(h, pts)).any()
