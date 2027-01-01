"""facade_low_*_spiked (issue #19, decisions 118-126): ribs made of large tapered spikes, with
a small spike halfway between, standing proud of a flare along the top and the foot.

Relief is how far the front stands before the 15mm body, measured by casting a ray at it.
The sizes below are the ones Brian confirmed (decision 126), not read from the constants."""
import numpy as np
import pytest

from checks import bad_overhang, in_slot_envelope
from conftest import CONST, render

TOL = 0.06                      # the curves are made of flat facets
H = 39.4
PITCH = 19.05                   # ribs, decision 121
FIRST = PITCH / 4               # first rib, in from the left end
BLUNT = 2.0                     # height of a blunt face (decision 124)
LARGE_LEN, SMALL_LEN = H / 2, H * 2 / 9
# edge: (flare out, flare height, large spike proud of the flare, small spike proud of it)
EDGES = {"top": (3.0, 8.7, 3.0, 1.5), "foot": (3.6, 3.6, 3.6, 1.8)}
PARTS = {"facade_low_full_spiked": (152.4, 8), "facade_low_half_spiked": (76.2, 4)}
OPTIONS = [(False, False), (True, False), (False, True), (True, True)]


def spiked(part, top=False, foot=False):
    return render(part, SPIKED_BLUNT_TOP=top, SPIKED_BLUNT_FOOT=foot)


@pytest.fixture(scope="module", params=sorted(PARTS))
def facade(request):
    return (render(request.param), *PARTS[request.param])


@pytest.fixture(params=sorted(EDGES))
def edge(request):
    return request.param


@pytest.fixture(params=OPTIONS, ids=lambda o: f"top_{'blunt' if o[0] else 'sharp'}-foot_{'blunt' if o[1] else 'sharp'}")
def option(request):
    """The half piece with each blunt option on and off."""
    top, foot = request.param
    return spiked("facade_low_half_spiked", top, foot), {"top": top, "foot": foot}


def relief(r, xs, edge, d):
    """Relief at each x, at distance d from the top or foot edge."""
    xs = np.asarray(xs, dtype=float)
    z = d if edge == "foot" else H - d
    origins = np.column_stack([xs, np.full(len(xs), -10.0), np.full(len(xs), z)])
    hits, rays, _ = r.mesh.ray.intersects_location(origins, np.tile([0.0, 1.0, 0.0], (len(xs), 1)))
    body = r.mesh.bounds[1][1] - 15.0
    return np.array([body - hits[rays == i][:, 1].min() for i in range(len(xs))])


def ribs(length):
    return np.arange(FIRST, length, PITCH) + 0.001      # off the crest, where facets meet


def smalls(length):
    return ribs(length) + PITCH / 2


def flare(edge, d):
    """Circular arc, tangent to the wall where it starts and out by `out` at the edge."""
    out, height, _, _ = EDGES[edge]
    r = (out ** 2 + height ** 2) / (2 * out)
    u = max(height - d, 0)
    return r - np.sqrt(r * r - u * u)


def test_slots_identical_to_plain(facade):
    def key(r):
        return sorted((s.kind, *np.round(np.concatenate([s.o, s.u, s.v]), 2) + 0.0)
                      for s in r.slots())
    r, _, _ = facade
    assert key(r) == key(render(r.part.replace("spiked", "plain")))


def test_ribs_per_length(facade):
    """8 ribs on a 6" piece and 4 on a 3" one; the crests are the farthest points on the foot."""
    r, length, n = facade
    assert len(ribs(length)) == len(smalls(length)) == n
    xs = np.arange(0.15, length, 0.25)
    got = relief(r, xs, "foot", 0.3)
    peaks = [i for i in range(1, len(xs) - 1) if got[i] > got[i - 1] and got[i] >= got[i + 1]]
    assert len(peaks) == 2 * n


def test_edges_reach_their_full_depth(option, edge):
    """Large spikes 6 out at the top and 7.2 at the foot; small ones 4.5 and 5.4. Sharp edges
    are measured just inside the edge, blunt ones over the whole face."""
    r, blunt = option
    out, _, large, small = EDGES[edge]
    if blunt[edge]:
        for d in (0.05, 1.0, BLUNT - 0.05):
            assert relief(r, ribs(76.2), edge, d) == pytest.approx(out + large, abs=TOL)
            assert relief(r, smalls(76.2), edge, d) == pytest.approx(out + small, abs=TOL)
    else:
        z = 0.0 if edge == "foot" else H
        v = r.mesh.vertices[np.abs(r.mesh.vertices[:, 2] - z) < 1e-3]
        body = r.mesh.bounds[1][1] - 15.0
        assert body - v[:, 1].min() == pytest.approx(out + large, abs=TOL)
        assert relief(r, ribs(76.2), edge, 1.0).max() < out + large - 0.3


def test_spikes_taper_evenly_over_the_flare(option, edge):
    r, blunt = option
    b = BLUNT if blunt[edge] else 0
    _, _, large, small = EDGES[edge]
    for d in (1.0, 2.5, 5.0, 8.0, 12.0, 18.0):
        for xs, out, length in ((ribs(76.2), large, LARGE_LEN), (smalls(76.2), small, SMALL_LEN)):
            want = flare(edge, d) + out * max(0, 1 - d / (length - b))
            got = relief(r, xs, edge, b + d)
            assert got == pytest.approx(np.full(len(xs), want), abs=0.12), f"{d} in from the {edge}"


def test_flare_shows_between_the_spikes(option, edge):
    r, blunt = option
    b = BLUNT if blunt[edge] else 0
    between = ribs(76.2) + PITCH / 4
    for d in (0.5, 2.0, 5.0, 10.0):
        assert relief(r, between, edge, b + d) == pytest.approx(flare(edge, d), abs=0.12)


def test_large_spikes_meet_at_mid_height(facade):
    """Decision 123: the rib is still there 2mm either side of the middle, and ends at it."""
    r, length, _ = facade
    for e in EDGES:
        assert (relief(r, ribs(length), e, H / 2 - 2) > 0.2).all()
        assert relief(r, ribs(length), e, H / 2 - 0.01) == pytest.approx(0, abs=TOL)


def test_spurs_make_scallops(facade, edge):
    """The spikes widen at the edge: wide and hollow there, 2mm wide further in."""
    r, length, _ = facade
    x = ribs(length)
    _, _, large, _ = EDGES[edge]
    near, far = relief(r, x + 2.0, edge, 0.3), relief(r, x + 2.0, edge, 11.5)
    assert (near - flare(edge, 0.3) > 0.2 * large).all(), "the spur reaches 2mm to the side"
    assert (near - flare(edge, 0.3) < 0.5 * large).all(), "hollow, not a straight-sided ridge"
    assert far == pytest.approx(flare(edge, 11.5), abs=TOL)


def test_wall_is_never_thinner_than_the_body(facade):
    """Decision 64, and no relief is cut into the body anywhere."""
    r, length, _ = facade
    for d in np.linspace(0.3, H / 2, 15):
        for e in EDGES:
            assert relief(r, np.linspace(0.1, length - 0.1, 97), e, d).min() > -0.01


def test_no_overhang_beyond_limit_with_blunt_edges(option):
    r, _ = option
    assert r.returncode == 0 and "WARNING" not in r.stderr, r.stderr[-2000:]
    assert r.mesh.is_watertight

    def in_slots(c):
        return np.any([in_slot_envelope(s, c, CONST["SLOT_MOUTH_W"] / 2, CONST["SLOT_D"],
                                        CONST["SLOT_H"] / 2) for s in r.slots()], axis=0)
    area, where = bad_overhang(r.mesh, CONST["MAX_OVERHANG"], in_slots)
    assert area < 0.5, f"{area:.2f} mm² of overhang beyond limit, e.g. {where}"


def test_sharp_edges_are_the_default():
    default, sharp = render("facade_low_half_spiked"), spiked("facade_low_half_spiked")
    assert default.mesh.volume == pytest.approx(sharp.mesh.volume)


def test_profile_repeats_every_3in(edge):
    """Decision 40: staggering by 3" or mixing full and half pieces keeps the ribs in step."""
    full, half = render("facade_low_full_spiked"), render("facade_low_half_spiked")
    xs = np.linspace(0.3, 75.9, 61)
    want = relief(half, xs, edge, 1.0)
    assert relief(full, xs, edge, 1.0) == pytest.approx(want, abs=TOL)
    assert relief(full, xs + 76.2, edge, 1.0) == pytest.approx(want, abs=TOL)
