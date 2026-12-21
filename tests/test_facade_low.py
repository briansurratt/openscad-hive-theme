"""facade_low_full_plain and facade_low_half_plain (issue #10, design §5.4): plain facades
for the low (1") height. Same use frame as the tall facades: front y = 0, flat back
y = FACADE_BODY, top flush with the low walkway at 39.4 (decision 90)."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05
LOW = {"facade_low_full_plain": ("support_low_full", "MODULE"),
       "facade_low_half_plain": ("support_low_half", "HALF")}


@pytest.fixture(scope="module", params=sorted(LOW))
def low(request):
    name = request.param
    sup, length = LOW[name]
    return render(name), render(sup), CONST[length]


def _back(slots):
    return [s for s in slots if s.kind == "flat"]


def _front(slots):
    return [s for s in slots if s.kind == "flat" and abs(s.o[1]) < TOL]


def _xz(slots, dx=0.0):
    return sorted((round(s.o[0] + dx, 2), round(s.o[2], 2)) for s in slots)


def _ends(r, x):
    return sorted((round(s.o[1], 2), round(s.o[2], 2))
                  for s in r.slots() if s.kind == "edge" and abs(s.o[0] - x) < TOL)


def test_height_is_low_walkway(low):
    fac, _, _ = low
    assert fac.mesh.extents[2] == pytest.approx(39.4, abs=TOL)


def test_back_slots_one_row_at_low_support_row(low):
    """Decision 36: one row, at the low support's slot row (z = 5.0)."""
    fac, _, _ = low
    back = _back(fac.slots())
    assert back and all(abs(s.o[1] - CONST["FACADE_BODY"]) < TOL for s in back)
    assert all(np.allclose(s.v, [0, -1, 0]) for s in back), "back slots must point into the facade"
    assert {round(s.o[2], 2) for s in back} == {round(CONST["SLOT_ROW_LOW"], 2)}


def test_back_slots_match_low_support_front(low):
    fac, sup, _ = low
    assert _xz(_back(fac.slots())) == _xz(_front(sup.slots()))


@pytest.mark.parametrize("dx", [CONST["SLOT_PITCH"], -CONST["SLOT_PITCH"]] if CONST else [])
def test_back_slots_meet_full_low_support_at_3in_offset(low, dx):
    """Decision 40: offset by 3" across a joint of full low supports, the slots still meet."""
    fac, _, _ = low
    one = _front(render("support_low_full").slots())
    m = CONST["MODULE"]
    run = set(_xz(one)) | set(_xz(one, m)) | set(_xz(one, -m))
    assert set(_xz(_back(fac.slots()), dx)) <= run


def test_end_slots_at_10_and_29_4(low):
    """Decision 100: two on-edge slots per end, centres 10 and 29.4 above the bottom."""
    fac, _, length = low
    left = _ends(fac, 0.0)
    assert left == _ends(fac, length)
    assert [round(y, 2) for y, _ in left] == [round(CONST["FACADE_BODY"] / 2, 2)] * 2
    assert [z for _, z in left] == pytest.approx([10.0, 29.4], abs=TOL)


def test_end_slots_leave_plastic_above_and_below(low):
    fac, _, _ = low
    h = fac.mesh.extents[2]
    zs = [z for _, z in _ends(fac, 0.0)]
    half = CONST["SLOT_H"] / 2
    assert zs[0] - half >= CONST["MIN_FEATURE"]
    assert h - (zs[-1] + half) >= CONST["MIN_FEATURE"]
    assert (zs[1] - half) - (zs[0] + half) >= CONST["MIN_FEATURE"]


def test_low_full_and_half_end_slots_match():
    """A full and a half low facade join end to end."""
    assert _ends(render("facade_low_full_plain"), 0.0) == _ends(render("facade_low_half_plain"), 0.0)


def test_tall_facade_end_slots_unchanged():
    """The tall facade keeps its 0.75" inset (V2R1-11)."""
    tall = render("facade_tall_full_plain")
    assert [z for _, z in _ends(tall, 0.0)] == pytest.approx([19.05, 71.15], abs=TOL)
