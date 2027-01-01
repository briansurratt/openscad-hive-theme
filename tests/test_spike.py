"""hive/spike.scad (issue #20), measured on the spike_test plate: bay spikes and half-size
fine ribs, at the foot and mirrored at the top (decisions 111, 114, 116, 117).

Relief is measured by casting a ray at the front: how far it stands in front of the wall."""
import numpy as np
import pytest

from conftest import CONST, render

TOL = 0.03
MARGIN, BAY, OUT = 3.0, 19.05, 3.0
H = CONST["FACADE_H"](CONST["SUPPORT_H_LOW"])
BIG = (2.0, 3.0, H / 3)         # width, out, length
FINE = (1.0, 1.5, H * 2 / 9)
SPIKES = [(MARGIN + i * BAY / 4, BIG if i in (0, 4) else FINE) for i in range(5)]


@pytest.fixture(scope="module")
def plate():
    return render("spike_test")


@pytest.fixture(params=["foot", "top"])
def height(request):
    """Maps a distance from the edge to a print height, for the foot and the top."""
    return (lambda t: t) if request.param == "foot" else (lambda t: H - t)


def relief(r, xs, z):
    xs = np.asarray(xs, dtype=float)
    origins = np.column_stack([xs, np.full(len(xs), -10.0), np.full(len(xs), z)])
    hits, rays, _ = r.mesh.ray.intersects_location(origins, np.tile([0.0, 1.0, 0.0], (len(xs), 1)))
    return np.array([OUT - hits[rays == i][:, 1].min() for i in range(len(xs))])


@pytest.mark.parametrize("x, size", SPIKES)
@pytest.mark.parametrize("along", [0.05, 0.5, 0.9])
def test_crest_tapers_evenly_to_flush(plate, height, x, size, along):
    w, d, h = size
    # 0.001 off the crest, so the ray never runs exactly along an edge
    assert relief(plate, [x + 0.001], height(along * h))[0] == pytest.approx(d * (1 - along), abs=TOL)


@pytest.mark.parametrize("x, size", SPIKES)
@pytest.mark.parametrize("along", [0.05, 0.5])
def test_section_is_a_triangle_that_narrows(plate, height, x, size, along):
    """Halfway out from the crest it is half as proud, and just past its width it is wall."""
    w, d, h = size
    half = w / 2 * (1 - along)
    got = relief(plate, [x - half / 2, x + half / 2, x - half - 0.05, x + half + 0.05],
                 height(along * h))
    want = d * (1 - along) / 2
    assert got == pytest.approx([want, want, 0, 0], abs=TOL)


@pytest.mark.parametrize("x, size", SPIKES)
def test_flush_past_the_point(plate, height, x, size):
    assert relief(plate, [x + 0.001], height(size[2] + 0.1))[0] == pytest.approx(0, abs=TOL)
