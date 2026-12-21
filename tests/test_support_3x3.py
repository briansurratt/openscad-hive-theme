"""support_tall_3x3 (issue #57): a 3" x 3" x 3" frame built like the other tall
supports, a shared square base for 3x3 parts (#39 plinth, #41 towers). Same use frame
as the other supports: footprint [0, HALF] x [0, HALF], front face y = 0."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def sq():
    return render("support_tall_3x3")


@pytest.fixture(scope="module")
def full():
    return render("support_tall_full")


def _face(slots, axis, value):
    return [s for s in slots if s.kind == "flat" and abs(s.o[axis] - value) < TOL]


def _pts(slots, keep, shift=(0.0, 0.0, 0.0)):
    return sorted(tuple(round(s.o[i] + shift[i], 2) for i in keep) for s in slots)


def _xy(points):
    return sorted((round(p[0], 2), round(p[1], 2)) for p in points)


def test_one_slot_per_face_per_row_at_face_centre(sq):
    H = CONST["HALF"]
    rows = {round(s.o[2], 2) for s in sq.slots()}
    for axis, value in [(0, 0.0), (0, H), (1, 0.0), (1, H)]:
        face = _face(sq.slots(), axis, value)
        along = 1 - axis
        assert len(face) == len(rows) == 2
        assert all(abs(s.o[along] - H / 2) < TOL for s in face)


def test_slot_rows_match_tall_full(sq, full):
    assert {round(s.o[2], 2) for s in sq.slots()} == {round(s.o[2], 2) for s in full.slots()}


def test_side_faces_meet_full_support(sq, full):
    """3x3 beside a full support's right face, at either half of it: slots line up."""
    M, H = CONST["MODULE"], CONST["HALF"]
    full_right = _face(full.slots(), 0, M)
    for dy in (0.0, H):
        sq_left = _face(sq.slots(), 0, 0.0)
        mine = _pts(sq_left, (1, 2), (0.0, dy, 0.0))
        assert mine and set(mine) <= set(_pts(full_right, (1, 2)))


def test_front_faces_meet_tall_half_short_side(sq):
    """3x3 in front of a tall half's 3" back face: the touching slots line up."""
    half = render("support_tall_half")
    H, M = CONST["HALF"], CONST["MODULE"]
    half_back = _face(half.slots(), 1, M)
    sq_front = _face(sq.slots(), 1, 0.0)
    assert _pts(half_back, (0, 2)) == _pts(sq_front, (0, 2))


def test_full_facade_spans_two_3x3s(sq):
    fac = render("facade_tall_full_plain")
    H = CONST["HALF"]
    front = set(_pts(_face(sq.slots(), 1, 0.0), (0, 2))) \
        | set(_pts(_face(sq.slots(), 1, 0.0), (0, 2), (H, 0.0, 0.0)))
    back = _pts([s for s in fac.slots() if s.kind == "flat"], (0, 2))
    assert back and set(back) <= front


def test_pegs_at_corners_on_top(sq):
    H, I = CONST["HALF"], CONST["PEG_INSET"]
    want = _xy([(x, y) for x in (I, H - I) for y in (I, H - I)])
    assert _xy(sq.pegs()) == want
    assert all(abs(p[2] - CONST["SUPPORT_H_TALL"]) < TOL for p in sq.pegs())


def test_bottom_sockets_under_pegs(sq):
    assert len(sq.holes()) == 4 and _xy(sq.holes()) == _xy(sq.pegs())
    assert all(abs(h[2]) < TOL for h in sq.holes())


def test_top_flush_with_full(sq, full):
    assert sq.mesh.extents[2] == pytest.approx(full.mesh.extents[2], abs=TOL)


def test_top_bar_runs_round_all_four_sides(sq):
    """On every 3" side the two top corner pieces meet in one continuous bar."""
    H, T = CONST["HALF"], CONST["FRAME_T"]
    z = CONST["SUPPORT_H_TALL"] - 1.0
    s = np.linspace(T, H - T, 7)
    pts = [[x, T / 2, z] for x in s] + [[x, H - T / 2, z] for x in s] \
        + [[T / 2, y, z] for y in s] + [[H - T / 2, y, z] for y in s]
    assert sq.mesh.contains(np.array(pts)).all()


def test_braced_on_every_side(sq):
    """Tall frame: each side keeps its 45 degree braces from bottom-centre (decision 92)."""
    H, T, R = CONST["HALF"], CONST["FRAME_T"], CONST["RING_H"]
    off = 12.0                     # on the brace centre line, above the bottom ring
    z = R / 2 + off
    pts = []
    for d in (-off, off):
        pts += [[H / 2 + d, T / 2, z], [H / 2 + d, H - T / 2, z],
                [T / 2, H / 2 + d, z], [H - T / 2, H / 2 + d, z]]
    assert sq.mesh.contains(np.array(pts)).all()


def test_open_centre(sq):
    """Open frame: nothing in the middle of the square."""
    H = CONST["HALF"]
    z = CONST["SUPPORT_H_TALL"] / 2
    assert not sq.mesh.contains(np.array([[H / 2, H / 2, z], [H / 2, H / 2, 1.0]])).any()
