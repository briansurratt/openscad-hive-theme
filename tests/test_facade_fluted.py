"""facade_tall_*_fluted (issue #14, decisions 104-106): vertical flutes between ribs, under a
cap band and over a base band. The front tapers from the cap down to a thin foot.

Depths are measured from the flat back towards the viewer, by casting a ray at the front:
FACADE_BODY + FLUTE_RELIEF is the cap and the full footprint."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05
FLUTED = {"facade_tall_full_fluted": "MODULE", "facade_tall_half_fluted": "HALF"}


@pytest.fixture(scope="module", params=sorted(FLUTED))
def fluted(request):
    name = request.param
    return render(name), render(name.replace("fluted", "plain")), CONST[FLUTED[name]]


def depths(r, xs, z):
    """Depth of the front surface above the back plane at each x, at height z."""
    back = r.mesh.bounds[1][1]
    xs = np.asarray(xs, dtype=float)
    origins = np.column_stack([xs, np.full(len(xs), -10.0), np.full(len(xs), z)])
    hits, rays, _ = r.mesh.ray.intersects_location(origins, np.tile([0.0, 1.0, 0.0], (len(xs), 1)))
    return np.array([back - hits[rays == i][:, 1].min() for i in range(len(xs))])


def flute_z(r):
    """A height just above the base, where every flute has its full width."""
    return CONST["FLUTE_BAND_H"] + CONST["FLUTE_STEP"] + 2.03


def sill():
    return CONST["FLUTE_BAND_H"] + CONST["FLUTE_STEP"]


def rib_line(z):
    """Decision 106: the rib fronts run straight from FLUTE_FOOT at the table to the cap."""
    top = CONST["FACADE_BODY"] + CONST["FLUTE_RIB_D"]
    foot = CONST["FLUTE_FOOT"]
    return foot + (top - foot) * z / (CONST["FACADE_H"](CONST["SUPPORT_H_TALL"]) - sill())


def slot_cover():
    """Thinnest facade that still leaves MIN_FEATURE of plastic in front of a back slot."""
    return CONST["SLOT_D"] + CONST["MIN_FEATURE"]


def spring_z(r):
    """Height where the flutes' pointed heads begin."""
    w = CONST["FLUTE_PITCH"] - CONST["FLUTE_RIB_W"]
    return r.mesh.extents[2] - sill() - CONST["MIN_FEATURE"] - w / 2 / np.tan(np.radians(22.5))


def centres(length):
    return np.arange(CONST["FLUTE_PITCH"] / 2, length, CONST["FLUTE_PITCH"])


def test_slots_identical_to_plain(fluted):
    """Same use-frame slots as the plain facade, so every plain assembly check carries over."""
    def key(r):
        return sorted((s.kind, *np.round(np.concatenate([s.o, s.u, s.v]), 2) + 0.0)
                      for s in r.slots())
    fac, plain, _ = fluted
    assert key(fac) == key(plain)


def test_flutes_per_length(fluted):
    """Eight flutes on a 6" piece, four on a 3" one, as on the kit sheet."""
    _, _, length = fluted
    assert length / CONST["FLUTE_PITCH"] == pytest.approx({"152.4": 8, "76.2": 4}[f"{length:.1f}"])


def test_ribs_taper_from_the_cap_to_the_foot(fluted):
    """Each end carries half a rib, so two facades side by side complete it."""
    fac, _, length = fluted
    p = CONST["FLUTE_PITCH"]
    xs = np.concatenate([[0.3], np.arange(p, length - 1, p) + 0.013, [length - 0.3]])
    for z in (flute_z(fac), 30.03, 60.03, 83.03):
        assert depths(fac, xs, z) == pytest.approx(np.full(len(xs), rib_line(z)), abs=TOL)


def test_foot_is_13mm_at_the_ribs():
    assert CONST["FLUTE_FOOT"] == 13
    assert rib_line(0) == pytest.approx(13)


def test_flutes_deepen_towards_the_top(fluted):
    """Flutes start as deep as the lower clip slots allow and reach FLUTE_RIB_D under the heads."""
    fac, _, length = fluted
    c = centres(length) + 0.013
    z0, z1 = sill(), spring_z(fac)
    low, high = slot_cover(), rib_line(z1) - CONST["FLUTE_RIB_D"]
    for z in (z0 + 0.05, (z0 + z1) / 2, z1 - 0.05):
        want = low + (high - low) * (z - z0) / (z1 - z0)
        assert depths(fac, c, z) == pytest.approx(np.full(len(c), want), abs=TOL)


def test_half_rib_is_printable():
    assert CONST["FLUTE_RIB_W"] / 2 >= CONST["MIN_FEATURE"] - 1e-6


def test_never_too_thin_for_the_clip_slots(fluted):
    """Decision 106 lets this pattern go under the 15mm body, but never into a clip slot's cover."""
    fac, _, length = fluted
    xs = np.linspace(0.1, length - 0.1, 97)
    for z in np.linspace(0.6, fac.mesh.extents[2] - 0.6, 23):
        assert depths(fac, xs, z).min() >= slot_cover() - TOL


def test_cap_is_not_tapered(fluted):
    fac, _, length = fluted
    xs = np.linspace(0.3, length - 0.3, 20)
    top = fac.mesh.extents[2]
    full = CONST["FACADE_BODY"] + CONST["FLUTE_RELIEF"]
    for z in (top - CONST["FLUTE_BAND_H"] + 0.05, top - 1.03):
        assert depths(fac, xs, z) == pytest.approx(np.full(20, full), abs=TOL)


def test_base_strip_stands_proud_of_the_ribs(fluted):
    """Decision 106, option C: the strip keeps its step in front of the tapering ribs."""
    fac, _, length = fluted
    xs = np.linspace(0.3, length - 0.3, 20)
    for z in (0.05, CONST["FLUTE_BAND_H"] - 0.05):
        want = rib_line(z) + CONST["FLUTE_STEP"]
        assert depths(fac, xs, z) == pytest.approx(np.full(20, want), abs=TOL)


def test_flute_heads_narrow_to_a_point(fluted):
    """Pointed heads: near the top the flute centre is still open while its shoulders have closed."""
    fac, _, length = fluted
    top = fac.mesh.extents[2] - CONST["FLUTE_BAND_H"] - CONST["FLUTE_STEP"] - CONST["MIN_FEATURE"]
    c = centres(length)
    shoulder = 0.3 * CONST["FLUTE_PITCH"]
    z = top - 4.03
    rib = rib_line(z)
    assert (depths(fac, c + 0.013, z) < rib - 0.5).all()
    assert depths(fac, c + shoulder, z) == pytest.approx(np.full(len(c), rib), abs=TOL)


def test_profile_repeats_every_3in():
    """Decision 40: staggering by 3" or mixing full and half pieces keeps the flutes in step."""
    full, half = render("facade_tall_full_fluted"), render("facade_tall_half_fluted")
    xs = np.linspace(0.3, CONST["HALF"] - 0.3, 61)
    z = flute_z(full)
    want = depths(half, xs, z)
    assert depths(full, xs, z) == pytest.approx(want, abs=TOL)
    assert depths(full, xs + CONST["HALF"], z) == pytest.approx(want, abs=TOL)
