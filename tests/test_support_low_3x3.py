"""support_low_3x3 (issue #58): a 3" x 3" x 1" ring frame, the low counterpart of
support_tall_3x3 (#57). One slot row, as on the other low supports (decision 36).
Same use frame as the other supports: footprint [0, HALF] x [0, HALF], front face y = 0."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def sq():
    return render("support_low_3x3")


@pytest.fixture(scope="module")
def low_full():
    return render("support_low_full")


def _face(slots, axis, value):
    return [s for s in slots if s.kind == "flat" and abs(s.o[axis] - value) < TOL]


def _pts(slots, keep, shift=(0.0, 0.0, 0.0)):
    return sorted(tuple(round(s.o[i] + shift[i], 2) for i in keep) for s in slots)


def _xy(points):
    return sorted((round(p[0], 2), round(p[1], 2)) for p in points)


def test_one_slot_per_face_at_face_centre(sq):
    H = CONST["HALF"]
    for axis, value in [(0, 0.0), (0, H), (1, 0.0), (1, H)]:
        face = _face(sq.slots(), axis, value)
        assert len(face) == 1
        assert abs(face[0].o[1 - axis] - H / 2) < TOL


def test_same_slot_row_as_low_full(sq, low_full):
    rows = {round(s.o[2], 2) for s in sq.slots()}
    assert rows == {round(s.o[2], 2) for s in low_full.slots()} and len(rows) == 1


def test_side_faces_meet_low_full(sq, low_full):
    """3x3 beside a low full's right face, at either half of it: slots line up."""
    full_right = set(_pts(_face(low_full.slots(), 0, CONST["MODULE"]), (1, 2)))
    for dy in (0.0, CONST["HALF"]):
        mine = _pts(_face(sq.slots(), 0, 0.0), (1, 2), (0.0, dy, 0.0))
        assert mine and set(mine) <= full_right


def test_front_faces_meet_low_half_short_side(sq):
    """3x3 in front of a low half's 3" back face: the touching slots line up."""
    half = render("support_low_half")
    half_back = _face(half.slots(), 1, CONST["MODULE"])
    assert _pts(half_back, (0, 2)) == _pts(_face(sq.slots(), 1, 0.0), (0, 2))


def test_meets_tall_3x3_bottom_row(sq):
    """Beside a tall 3x3, the low 3x3's slots meet the tall one's bottom row."""
    tall = render("support_tall_3x3")
    z = min(s.o[2] for s in tall.slots())
    tall_bottom = [s for s in tall.slots() if abs(s.o[2] - z) < TOL]
    H = CONST["HALF"]
    for axis, value in [(0, 0.0), (0, H), (1, 0.0), (1, H)]:
        assert _pts(_face(sq.slots(), axis, value), (0, 1, 2)) == \
            _pts(_face(tall_bottom, axis, value), (0, 1, 2))


def test_pegs_at_corners_on_top(sq):
    H, I = CONST["HALF"], CONST["PEG_INSET"]
    want = _xy([(x, y) for x in (I, H - I) for y in (I, H - I)])
    assert _xy(sq.pegs()) == want
    assert all(abs(p[2] - CONST["SUPPORT_H_LOW"]) < TOL for p in sq.pegs())


def test_bottom_sockets_under_pegs(sq):
    assert len(sq.holes()) == 4 and _xy(sq.holes()) == _xy(sq.pegs())
    assert all(abs(h[2]) < TOL for h in sq.holes())


def test_top_flush_with_low_full(sq, low_full):
    assert sq.mesh.extents[2] == pytest.approx(low_full.mesh.extents[2], abs=TOL)


def test_solid_walls_on_all_four_sides(sq):
    """Like the low half's 3" faces: on every side the top bar sits on the ring, so
    each side is a solid 3" x 1" wall (no window, no braces)."""
    H, T = CONST["HALF"], CONST["FRAME_T"]
    s = np.linspace(T, H - T, 7)
    pts = []
    above_slot = CONST["SLOT_ROW_LOW"] + CONST["SLOT_H"] / 2 + 2.0
    for z in (above_slot, CONST["RING_H"] + 4.0, CONST["SUPPORT_H_LOW"] - 1.0):
        pts += [[x, T / 2, z] for x in s] + [[x, H - T / 2, z] for x in s] \
            + [[T / 2, y, z] for y in s] + [[H - T / 2, y, z] for y in s]
    assert sq.mesh.contains(np.array(pts)).all()


def test_open_centre(sq):
    """Open frame: nothing in the middle of the square."""
    H = CONST["HALF"]
    z = CONST["SUPPORT_H_LOW"] / 2
    assert not sq.mesh.contains(np.array([[H / 2, H / 2, z], [H / 2, H / 2, 1.0]])).any()
