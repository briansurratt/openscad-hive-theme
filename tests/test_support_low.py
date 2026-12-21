"""support_low_full (issue #7, design §5.2): a 6" x 6" x 1" ring frame with no braces.
One slot row at the tall support's bottom-row height (decision 36), so it clips beside
a tall support. Same use frame as the tall support."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def tall():
    return render("support_tall_full")


@pytest.fixture(scope="module")
def low():
    return render("support_low_full")


@pytest.fixture(scope="module")
def tile():
    return render("tile_full")


def _face(slots, axis, value):
    return sorted(tuple(round(c, 2) for c in s.o)
                  for s in slots if abs(s.o[axis] - value) < TOL)


def test_one_slot_row_at_tall_bottom_row(tall, low):
    """Decision 36: one row, at the tall support's bottom-row height."""
    assert {round(s.o[2], 2) for s in low.slots()} == {round(min(s.o[2] for s in tall.slots()), 2)}


def test_low_faces_meet_tall_faces(tall, low):
    """Low beside tall, face to face: every low slot meets a tall bottom-row slot."""
    z = min(s.o[2] for s in tall.slots())
    tall_bottom = [s for s in tall.slots() if abs(s.o[2] - z) < TOL]
    for axis, value in [(0, 0.0), (0, CONST["MODULE"]), (1, 0.0), (1, CONST["MODULE"])]:
        assert _face(low.slots(), axis, value) == _face(tall_bottom, axis, value)


def test_tile_holes_match_low_pegs(low, tile):
    """The same walkway tile sits on the low support."""
    pegs = sorted((round(p[0], 2), round(p[1], 2)) for p in low.pegs())
    holes = sorted((round(h[0], 2), round(h[1], 2)) for h in tile.holes())
    assert pegs == holes


def test_pegs_on_top_and_sockets_underneath(low):
    assert all(abs(p[2] - CONST["SUPPORT_H_LOW"]) < TOL for p in low.pegs())
    assert sorted((round(h[0], 2), round(h[1], 2)) for h in low.holes()) == \
        sorted((round(p[0], 2), round(p[1], 2)) for p in low.pegs())


def test_no_braces_or_gussets(low):
    """Ring frame, no braces: each full side is open between the bottom ring, the posts
    and the top corner pieces (the window where a tall support's brace would cross)."""
    M, T = CONST["MODULE"], CONST["FRAME_T"]
    z = CONST["RING_H"] + (CONST["SUPPORT_H_LOW"] - CONST["RING_H"]) / 2
    window = [M / 2 + dx for dx in (-15.0, 0.0, 15.0)]
    pts = ([[x, T / 2, z] for x in window] + [[x, M - T / 2, z] for x in window]
           + [[T / 2, y, z] for y in window] + [[M - T / 2, y, z] for y in window])
    assert not low.mesh.contains(np.array(pts)).any()


def test_top_corner_pieces_carry_the_tile(low):
    """The top is solid over each peg, like the tall support's corner pieces."""
    for p in low.pegs():
        assert low.mesh.contains([[p[0], p[1], CONST["SUPPORT_H_LOW"] - 1.0]]).all()
