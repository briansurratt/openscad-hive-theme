"""facade_tall_half_plain (issue #9, design §5.4): a 3" plain facade for the tall height.
Same use frame as the full facade: front y = 0, flat back y = FACADE_BODY."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05


@pytest.fixture(scope="module")
def fac():
    return render("facade_tall_half_plain")


@pytest.fixture(scope="module")
def full_fac():
    return render("facade_tall_full_plain")


def _back(slots):
    return [s for s in slots if s.kind == "flat"]


def _front(slots):
    return [s for s in slots if s.kind == "flat" and abs(s.o[1]) < TOL]


def _xz(slots, dx=0.0):
    return sorted((round(s.o[0] + dx, 2), round(s.o[2], 2)) for s in slots)


def test_back_slots_one_column_at_centre(fac):
    back = _back(fac.slots())
    assert back and all(abs(s.o[1] - CONST["FACADE_BODY"]) < TOL for s in back)
    assert all(np.allclose(s.v, [0, -1, 0]) for s in back), "back slots must point into the facade"
    assert {round(s.o[0], 2) for s in back} == {round(CONST["HALF"] / 2, 2)}


def test_back_slots_match_support_tall_half_front(fac):
    sup = render("support_tall_half")
    assert _xz(_back(fac.slots())) == _xz(_front(sup.slots()))


@pytest.mark.parametrize("dx", [0.0, CONST["SLOT_PITCH"]] if CONST else [])
def test_back_slots_meet_full_support_either_column(fac, dx):
    """Decision 40: the half facade lines up with either slot column of a full support."""
    front = set(_xz(_front(render("support_tall_full").slots())))
    assert set(_xz(_back(fac.slots()), dx)) <= front


def test_end_slots_match_full_facade(fac, full_fac):
    def ends(r, x):
        return sorted((round(s.o[1], 2), round(s.o[2], 2))
                      for s in r.slots() if s.kind == "edge" and abs(s.o[0] - x) < TOL)
    left = ends(fac, 0.0)
    assert len(left) == 2
    assert left == ends(fac, CONST["HALF"]) == ends(full_fac, 0.0)
    assert [z for _, z in left] == pytest.approx([19.05, 71.15], abs=TOL)


def test_height_matches_full_facade(fac, full_fac):
    assert fac.mesh.extents[2] == pytest.approx(full_fac.mesh.extents[2], abs=TOL)
    assert fac.mesh.extents[2] == pytest.approx(90.2, abs=TOL)
