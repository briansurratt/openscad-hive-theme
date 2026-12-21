"""support_low_half (issue #8, design §5.2): a 3" x 6" x 1" ring frame that runs beside
support_low_full (and support_tall_half) and carries tile_half. One slot row, the same
as support_low_full (decision 36). Same use frame as the other supports."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def low_full():
    return render("support_low_full")


@pytest.fixture(scope="module")
def low_half():
    return render("support_low_half")


def _face(slots, axis, value):
    return [s for s in slots if s.kind == "flat" and abs(s.o[axis] - value) < TOL]


def _pts(slots, keep, dx=0.0):
    return sorted(tuple(round(s.o[i] + (dx if i == 0 else 0.0), 2) for i in keep) for s in slots)


def _xy(points, dx=0.0):
    return sorted((round(p[0] + dx, 2), round(p[1], 2)) for p in points)


def test_same_slot_row_as_low_full(low_full, low_half):
    rows = {round(s.o[2], 2) for s in low_half.slots()}
    assert rows == {round(s.o[2], 2) for s in low_full.slots()} and len(rows) == 1


def test_side_faces_meet_low_full_side_faces(low_full, low_half):
    """Half at x = MODULE beside a low full, and the other way round: the touching
    faces' slots line up."""
    full_right = _face(low_full.slots(), 0, CONST["MODULE"])
    half_left = _face(low_half.slots(), 0, 0.0)
    assert full_right and _pts(full_right, (1, 2)) == _pts(half_left, (1, 2))
    half_right = _face(low_half.slots(), 0, CONST["HALF"])
    full_left = _face(low_full.slots(), 0, 0.0)
    assert _pts(half_right, (1, 2)) == _pts(full_left, (1, 2))


def test_mixed_low_run_front_slots_stay_on_pitch(low_full, low_half):
    """Low full, low half, low full along the front: every slot sits on the 3" pitch."""
    run = (_pts(_face(low_full.slots(), 1, 0.0), (0,))
           + _pts(_face(low_half.slots(), 1, 0.0), (0,), CONST["MODULE"])
           + _pts(_face(low_full.slots(), 1, 0.0), (0,), CONST["MODULE"] + CONST["HALF"]))
    xs = sorted(p[0] for p in run)
    assert {round(b - a, 2) for a, b in zip(xs, xs[1:])} == {round(CONST["SLOT_PITCH"], 2)}


def test_meets_tall_half_bottom_row(low_half):
    """Beside a tall half, the low half's slots meet the tall half's bottom row."""
    tall = render("support_tall_half")
    z = min(s.o[2] for s in tall.slots())
    tall_bottom = [s for s in tall.slots() if abs(s.o[2] - z) < TOL]
    for axis, value in [(0, 0.0), (0, CONST["HALF"]), (1, 0.0), (1, CONST["MODULE"])]:
        assert _pts(_face(low_half.slots(), axis, value), (0, 1, 2)) == \
            _pts(_face(tall_bottom, axis, value), (0, 1, 2))


def test_tile_half_holes_match_pegs(low_half):
    tile = render("tile_half")
    assert len(low_half.pegs()) == 4 and _xy(low_half.pegs()) == _xy(tile.holes())
    assert all(abs(p[2] - CONST["SUPPORT_H_LOW"]) < TOL for p in low_half.pegs())


def test_bottom_sockets_under_pegs(low_half):
    assert len(low_half.holes()) == 4 and _xy(low_half.holes()) == _xy(low_half.pegs())
    assert all(abs(h[2]) < TOL for h in low_half.holes())


def test_top_flush_with_low_full(low_full, low_half):
    assert low_half.mesh.extents[2] == pytest.approx(low_full.mesh.extents[2], abs=TOL)


def test_no_braces_on_the_long_sides(low_half):
    """Ring frame, like support_low_full: the window between ring and top corner pieces
    on each 6" side is open."""
    M, H, T = CONST["MODULE"], CONST["HALF"], CONST["FRAME_T"]
    z = CONST["RING_H"] + (CONST["SUPPORT_H_LOW"] - CONST["RING_H"]) / 2
    window = [M / 2 + dy for dy in (-15.0, 0.0, 15.0)]
    pts = [[T / 2, y, z] for y in window] + [[H - T / 2, y, z] for y in window]
    assert not low_half.mesh.contains(np.array(pts)).any()


def test_top_bar_carries_the_tile(low_half):
    """On the 3" front and back the top corner pieces meet in one continuous bar."""
    H, M, T = CONST["HALF"], CONST["MODULE"], CONST["FRAME_T"]
    zt = CONST["SUPPORT_H_LOW"] - 1.0
    pts = [[x, y, zt] for x in np.linspace(T, H - T, 7) for y in (T / 2, M - T / 2)]
    assert low_half.mesh.contains(np.array(pts)).all()
