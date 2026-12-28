"""Snap pin, its hole and the test plate (issue #109, decisions 134-137 and 141)."""
import numpy as np
import pytest
from scipy.spatial import cKDTree

from conftest import CONST, render

BUMPS = [0, 0.25, 0.3, 0.4, 0.5]
DOT_ROW = 5.75        # behind the joint face, clear of the hole


@pytest.fixture(scope="module")
def pin():
    return render("pin")


@pytest.fixture(scope="module")
def plate():
    return render("pin_test")


def in_hole(h, uvw):
    """Points in a hole's local frame (u, v, w), moved to the plate's print frame."""
    uvw = np.asarray(uvw, dtype=float)
    return h.po + uvw[:, :1] * h.pu + uvw[:, 1:2] * h.pv + uvw[:, 2:] * h.pw


def pin_in_hole_frame(pts):
    """The pin's print frame (flat on the bed, axis along y) seated in a hole: flat towards +w,
    half its length inside."""
    pts = np.asarray(pts)
    axis_z = CONST["PIN_H"] - CONST["PIN_D"] / 2
    return np.stack([pts[:, 0] - CONST["PIN_D"] / 2, pts[:, 1] - CONST["PIN_L"] / 2, axis_z - pts[:, 2]], 1)


def test_pin_keeps_the_reference_size():
    """Decision 136: Pin.stl's size."""
    assert CONST["PIN_D"] == pytest.approx(3.77)
    assert CONST["PIN_L"] == pytest.approx(7.39)
    assert CONST["PIN_H"] == pytest.approx(3.19)


def test_pin_is_solid_in_the_middle_and_split_at_both_ends(pin):
    x, z, L = CONST["PIN_D"] / 2, CONST["PIN_H"] / 2, CONST["PIN_L"]
    d = CONST["PIN_SPLIT_D"]
    assert pin.mesh.contains([[x, L / 2, z]])[0]
    assert not pin.mesh.contains([[x, y, z] for y in (0.3, d - 0.2, L - d + 0.2, L - 0.3)]).any()
    prong = CONST["PIN_SPLIT_W"] / 2 + 0.2
    assert pin.mesh.contains([[x + s * prong, y, z] for s in (-1, 1) for y in (0.3, d, L - d, L - 0.3)]).all()


def test_pin_works_either_way_round(pin):
    """Both ends are the same, so it doesn't matter which end goes in first."""
    v = pin.mesh.vertices
    flipped = np.stack([v[:, 0], CONST["PIN_L"] - v[:, 1], v[:, 2]], 1)
    assert cKDTree(v).query(flipped)[0].max() < 0.01


def test_hole_is_pin_plus_clearance():
    c = CONST["FIT_CLEARANCE"]
    assert CONST["PIN_HOLE_D"] == pytest.approx(CONST["PIN_D"] + 2 * c)
    assert CONST["PIN_HOLE_DEPTH"] == pytest.approx(CONST["PIN_L"] / 2 + c)


def test_plate_has_a_pair_of_blocks_per_bump_height(plate):
    assert sorted(h.kind for h in plate.pin_holes()) == sorted(BUMPS * 2)


def test_plate_holes_lie_like_a_facade_back(plate):
    """Printed with the axis level and the flat on top."""
    for h in plate.pin_holes():
        assert h.pv[2] == pytest.approx(0)
        assert np.allclose(h.pw, [0, 0, 1])


def test_seated_pin_touches_nothing(pin, plate):
    """At rest the bumps sit in the dimples: no part of the pin overlaps the block."""
    pts = pin_in_hole_frame(np.concatenate([pin.mesh.vertices, pin.mesh.triangles_center]))
    pts = pts[pts[:, 1] > 0.01]
    for h in plate.pin_holes():
        assert not plate.mesh.contains(in_hole(h, pts)).any(), f"pin overlaps the {h.kind} bump block"


def test_bumps_stand_out_by_their_height(plate):
    r, v = CONST["PIN_HOLE_D"] / 2, CONST["PIN_L"] / 2 - CONST["PIN_DIMPLE_END"]
    for h in plate.pin_holes():
        for side in (-1, 1):
            tip = r - h.kind
            assert not plate.mesh.contains(in_hole(h, [[side * (tip - 0.05), v, 0]]))[0]
            assert plate.mesh.contains(in_hole(h, [[side * (tip + 0.05), v, 0]]))[0]


def test_every_real_bump_catches_the_pin():
    """The prongs have to squeeze past the bump, by its height less the clearance."""
    for b in BUMPS[1:]:
        assert b > CONST["FIT_CLEARANCE"]


def test_default_bump_is_the_one_that_held():
    """Decision 146: of the printed pairs, only the 0.5mm bumps (4 dots) held the pin."""
    assert CONST["PIN_BUMP"] == pytest.approx(0.5)


def test_the_flat_keys_the_pin(pin, plate):
    """Upside down the pin doesn't go in (decision 137)."""
    pts = pin_in_hole_frame(pin.mesh.vertices) * [1, 1, -1]
    pts = pts[pts[:, 1] > 1]
    for h in plate.pin_holes():
        assert plate.mesh.contains(in_hole(h, pts)).any()


def test_blocks_carry_their_number_of_dots(plate):
    """Dots on top tell the blocks apart: none for no bump, then one to four."""
    top = plate.mesh.bounds[1][2] - 0.3
    for h in plate.pin_holes():
        x = np.linspace(-4.9, 4.9, 197)
        line = h.po + np.stack([x, np.full_like(x, DOT_ROW), np.zeros_like(x)], 1)
        line[:, 2] = top
        solid = plate.mesh.contains(line)
        assert np.count_nonzero(solid[:-1] & ~solid[1:]) == BUMPS.index(h.kind)
