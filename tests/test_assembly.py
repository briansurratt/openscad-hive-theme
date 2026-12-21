"""Assembly tests in a shared use frame: does everything line up across parts?

Use frame: support footprint x, y in [0, MODULE], table at z = 0, front face at y = 0.
The facade stands in front of the support: facade use frame has its back at
y = FACADE_BODY, so it is placed with a shift of (dx, -FACADE_BODY, 0).
The tile sits on top: tile use frame has its underside at z = 0, placed at z = support height.
"""
import numpy as np
import pytest

from conftest import CONST, ev, render

TOL = 0.05


def _flat_front(slots):
    return [s for s in slots if s.kind == "flat" and abs(s.o[1]) < TOL]


def _xz(slots, dx=0.0):
    return sorted((round(s.o[0] + dx, 2), round(s.o[2], 2)) for s in slots)


@pytest.fixture(scope="module")
def sup():
    return render("support_tall_full")


@pytest.fixture(scope="module")
def fac():
    return render("facade_tall_full_plain")


@pytest.fixture(scope="module")
def tile():
    return render("tile_full")


def test_facade_back_slots_match_support_front(sup, fac):
    back = [s for s in fac.slots() if s.kind == "flat"]
    assert back and all(abs(s.o[1] - CONST["FACADE_BODY"]) < TOL for s in back)
    assert all(np.allclose(s.v, [0, -1, 0]) for s in back), "back slots must point into the facade"
    assert _xz(back) == _xz(_flat_front(sup.slots()))


@pytest.mark.parametrize("stagger", [CONST["SLOT_PITCH"], -CONST["SLOT_PITCH"]] if CONST else [])
def test_facade_staggered_3in_still_lines_up(sup, fac, stagger):
    """Decision 40: a facade offset by 3" across a support joint still meets slots."""
    front = set(_xz(_flat_front(sup.slots()))) | set(_xz(_flat_front(sup.slots()), CONST["MODULE"])) \
        | set(_xz(_flat_front(sup.slots()), -CONST["MODULE"]))
    back = _xz([s for s in fac.slots() if s.kind == "flat"], stagger)
    assert set(back) <= front


def test_facade_end_slots_face_each_other(fac):
    ends = [s for s in fac.slots() if s.kind == "edge"]
    left = sorted((round(s.o[1], 2), round(s.o[2], 2)) for s in ends if abs(s.o[0]) < TOL)
    right = sorted((round(s.o[1], 2), round(s.o[2], 2)) for s in ends
                   if abs(s.o[0] - CONST["MODULE"]) < TOL)
    assert left and left == right


def test_tile_holes_match_support_pegs(sup, tile):
    pegs = sorted((round(p[0], 2), round(p[1], 2)) for p in sup.pegs())
    holes = sorted((round(h[0], 2), round(h[1], 2)) for h in tile.holes())
    assert len(pegs) == 4 and pegs == holes
    assert all(abs(p[2] - CONST["SUPPORT_H_TALL"]) < TOL for p in sup.pegs())
    assert all(abs(h[2]) < TOL for h in tile.holes())


def test_heights_stack(sup, fac):
    """Facade top is flush with the walkway: support + tile, no lip (decisions 24, 28, 90)."""
    support_top = sup.mesh.extents[2] - CONST["PEG_H"]
    want = support_top + CONST["TILE_T"]
    assert fac.mesh.extents[2] == pytest.approx(want, abs=TOL)
    assert want == pytest.approx(90.2, abs=TOL)


def test_facade_height_is_walkway_height():
    """The facade primitive adds nothing above the walkway (decision 90)."""
    for h in (CONST["SUPPORT_H_TALL"], CONST["SUPPORT_H_LOW"]):
        assert CONST["FACADE_H"](h) == pytest.approx(CONST["WALK_H"](h))
    assert "FACADE_LIP" not in CONST


def test_peg_fits_hole():
    assert CONST["HOLE_D"] == pytest.approx(CONST["PEG_D"] + 2 * CONST["FIT_CLEARANCE"])
    assert CONST["HOLE_DEPTH"] > CONST["PEG_H"]


def test_clip_is_slot_minus_clearance():
    r = render("clip")
    c = CONST["FIT_CLEARANCE"]
    ext = sorted(r.mesh.extents)
    want = sorted([CONST["SLOT_MOUTH_W"] - 2 * c, 2 * (CONST["SLOT_D"] - c), CONST["SLOT_H"] - 2 * c])
    assert np.allclose(ext, want, atol=TOL)
    # the narrowest part of the clip (its neck) must still pass the slot's detent with clearance
    neck = r.echoes("CLIP_NECK_W")[0][0]
    assert neck == pytest.approx(CONST["SLOT_DETENT_W"] - 2 * c, abs=1e-6)


# --- Stacking on a riser (decisions 52-55) ------------------------------------

@pytest.fixture(scope="module")
def riser():
    return render("riser_full")


def _xy(points):
    return sorted((round(p[0], 2), round(p[1], 2)) for p in points)


def test_riser_height_default():
    """Decision 53: 0.25 above the tile for wiggle room in vertical alignment."""
    assert CONST["RISER_H"] == pytest.approx(14.25)
    assert CONST["RISER_H"] >= CONST["TILE_T"]


def test_support_bottom_sockets_under_its_pegs(sup):
    """A support's bottom sockets line up with the pegs of whatever it stands on."""
    assert len(sup.holes()) == 4 and _xy(sup.holes()) == _xy(sup.pegs())
    assert all(abs(h[2]) < TOL for h in sup.holes())


def test_riser_sockets_match_support_pegs(sup, riser):
    assert _xy(riser.holes()) == _xy(sup.pegs())
    assert all(abs(h[2]) < TOL for h in riser.holes())


def test_riser_pegs_match_support_sockets(sup, riser):
    assert _xy(riser.pegs()) == _xy(sup.holes())
    assert all(abs(p[2] - CONST["RISER_H"]) < TOL for p in riser.pegs())


def test_riser_body_height(riser):
    assert riser.mesh.extents[2] - CONST["PEG_H"] == pytest.approx(CONST["RISER_H"], abs=TOL)


def test_riser_is_open_ring(riser):
    """Decision 54: open in the middle, solid along the edges."""
    c, ft, h = CONST["MODULE"] / 2, CONST["FRAME_T"], CONST["RISER_H"] / 2
    assert not riser.mesh.contains([[c, c, h]])[0]
    assert riser.mesh.contains([[ft / 2, c, h], [c, ft / 2, h]]).all()


def test_second_layer_clears_neighbouring_walkway():
    """The second-layer support starts RISER_H - TILE_T above the neighbouring walkway."""
    upper_base = CONST["SUPPORT_H_TALL"] + CONST["RISER_H"]
    walkway = CONST["WALK_H"](CONST["SUPPORT_H_TALL"])
    assert upper_base - walkway == pytest.approx(CONST["RISER_H"] - CONST["TILE_T"])
    assert upper_base >= walkway


def test_socket_clears_peg():
    """Sockets are as deep as tile holes, so a peg never holds the part up."""
    assert CONST["HOLE_DEPTH"] > CONST["PEG_H"]
