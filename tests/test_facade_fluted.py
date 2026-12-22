"""facade_*_fluted (issue #14, decision 104): vertical flutes between ribs, under a cap band
and over a base band, all in front of the plain 15mm body.

Depths are measured from the flat back towards the viewer, by casting a ray at the front:
FACADE_BODY is the body alone, FACADE_BODY + FLUTE_RELIEF the full footprint."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.05
FLUTED = {"facade_tall_full_fluted": "MODULE", "facade_tall_half_fluted": "HALF",
          "facade_low_full_fluted": "MODULE", "facade_low_half_fluted": "HALF"}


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


def test_flutes_reach_the_body_and_no_further(fluted):
    fac, _, length = fluted
    d = depths(fac, centres(length) + 0.013, flute_z(fac))
    assert d == pytest.approx(np.full(len(d), CONST["FACADE_BODY"]), abs=TOL)


def test_ribs_stand_between_flutes_and_at_both_ends(fluted):
    """Each end carries half a rib, so two facades side by side complete it."""
    fac, _, length = fluted
    p = CONST["FLUTE_PITCH"]
    xs = np.concatenate([[0.3], np.arange(p, length - 1, p) + 0.013, [length - 0.3]])
    want = CONST["FACADE_BODY"] + CONST["FLUTE_RIB_D"]
    assert depths(fac, xs, flute_z(fac)) == pytest.approx(np.full(len(xs), want), abs=TOL)


def test_half_rib_is_printable():
    assert CONST["FLUTE_RIB_W"] / 2 >= CONST["MIN_FEATURE"] - 1e-6


def test_never_thinner_than_the_body(fluted):
    """Decision 64: theming never cuts into the 15mm body (checked everywhere, not only at ends)."""
    fac, _, length = fluted
    xs = np.linspace(0.1, length - 0.1, 97)
    for z in np.linspace(0.6, fac.mesh.extents[2] - 0.6, 23):
        assert depths(fac, xs, z).min() >= CONST["FACADE_BODY"] - TOL


def test_cap_and_base_bands_stand_proud_of_the_ribs(fluted):
    fac, _, length = fluted
    xs = np.linspace(0.3, length - 0.3, 20)
    full = CONST["FACADE_BODY"] + CONST["FLUTE_RELIEF"]
    assert CONST["FLUTE_RELIEF"] > CONST["FLUTE_RIB_D"]
    for z in (1.03, fac.mesh.extents[2] - 1.03):
        assert depths(fac, xs, z) == pytest.approx(np.full(20, full), abs=TOL)


def test_flute_heads_narrow_to_a_point(fluted):
    """Pointed heads: near the top the flute centre is still open while its shoulders have closed."""
    fac, _, length = fluted
    top = fac.mesh.extents[2] - CONST["FLUTE_BAND_H"] - CONST["FLUTE_STEP"] - CONST["MIN_FEATURE"]
    c = centres(length)
    rib = CONST["FACADE_BODY"] + CONST["FLUTE_RIB_D"]
    shoulder = 0.3 * CONST["FLUTE_PITCH"]
    z = top - 4.03
    assert (depths(fac, c + 0.013, z) < rib - 0.5).all()
    assert depths(fac, c + shoulder, z) == pytest.approx(np.full(len(c), rib), abs=TOL)


@pytest.mark.parametrize("height", ["tall", "low"])
def test_profile_repeats_every_3in(height):
    """Decision 40: staggering by 3" or mixing full and half pieces keeps the flutes in step."""
    full, half = render(f"facade_{height}_full_fluted"), render(f"facade_{height}_half_fluted")
    xs = np.linspace(0.3, CONST["HALF"] - 0.3, 61)
    z = flute_z(full)
    want = depths(half, xs, z)
    assert depths(full, xs, z) == pytest.approx(want, abs=TOL)
    assert depths(full, xs + CONST["HALF"], z) == pytest.approx(want, abs=TOL)
