"""support_tall_half (issue #6, design §5.2): a 3" x 6" x 3" frame that runs beside
support_tall_full and carries tile_half. Same use frame as the full support."""
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def full():
    return render("support_tall_full")


@pytest.fixture(scope="module")
def half():
    return render("support_tall_half")


def _face(slots, axis, value):
    return [s for s in slots if s.kind == "flat" and abs(s.o[axis] - value) < TOL]


def _pts(slots, keep, dx=0.0):
    return sorted(tuple(round(s.o[i] + (dx if i == 0 else 0.0), 2) for i in keep) for s in slots)


def _xy(points, dx=0.0):
    return sorted((round(p[0] + dx, 2), round(p[1], 2)) for p in points)


def test_half_side_faces_meet_full_side_faces(full, half):
    """Half placed at x = MODULE beside a full: the touching faces' slots line up."""
    full_right = _face(full.slots(), 0, CONST["MODULE"])
    half_left = _face(half.slots(), 0, 0.0)
    assert full_right and _pts(full_right, (1, 2)) == _pts(half_left, (1, 2))
    # and the other way round: half at x = 0, full at x = HALF
    half_right = _face(half.slots(), 0, CONST["HALF"])
    full_left = _face(full.slots(), 0, 0.0)
    assert _pts(half_right, (1, 2)) == _pts(full_left, (1, 2))


def test_mixed_run_front_slots_stay_on_pitch(full, half):
    """Full then half then full along the front: every front slot sits on the 3" pitch."""
    run = (_pts(_face(full.slots(), 1, 0.0), (0, 2))
           + _pts(_face(half.slots(), 1, 0.0), (0, 2), CONST["MODULE"])
           + _pts(_face(full.slots(), 1, 0.0), (0, 2), CONST["MODULE"] + CONST["HALF"]))
    for z in {p[1] for p in run}:
        xs = sorted(p[0] for p in run if p[1] == z)
        gaps = {round(b - a, 2) for a, b in zip(xs, xs[1:])}
        assert gaps == {round(CONST["SLOT_PITCH"], 2)}, (z, xs)


def test_half_slot_rows_match_full(full, half):
    assert {round(s.o[2], 2) for s in half.slots()} == {round(s.o[2], 2) for s in full.slots()}


def test_full_facade_spans_two_halves(half):
    """A full facade across two halves side by side meets slots on both."""
    fac = render("facade_tall_full_plain")
    front = set(_pts(_face(half.slots(), 1, 0.0), (0, 2))) \
        | set(_pts(_face(half.slots(), 1, 0.0), (0, 2), CONST["HALF"]))
    back = _pts([s for s in fac.slots() if s.kind == "flat"], (0, 2))
    assert back and set(back) <= front


def test_tile_half_holes_match_half_pegs(half):
    tile = render("tile_half")
    assert len(half.pegs()) == 4 and _xy(half.pegs()) == _xy(tile.holes())
    assert all(abs(p[2] - CONST["SUPPORT_H_TALL"]) < TOL for p in half.pegs())


def test_half_bottom_sockets_under_its_pegs(half):
    assert len(half.holes()) == 4 and _xy(half.holes()) == _xy(half.pegs())
    assert all(abs(h[2]) < TOL for h in half.holes())


def test_half_top_flush_with_full(full, half):
    assert half.mesh.extents[2] == pytest.approx(full.mesh.extents[2], abs=TOL)
