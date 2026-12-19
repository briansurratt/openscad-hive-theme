"""Octagon-and-dot (4.8.8) walkway paving (decisions 46-50).

Tiles render in print orientation (standing on edge). TILE_TF maps the use frame to print as
(x, y, z) -> (x, TILE_T - z, y), so a use-frame height zu is the print plane y = TILE_T - zu.
"""
import math

import numpy as np
import pytest
from shapely.ops import unary_union

from conftest import CONST, render

P = CONST["OCT_PITCH"]
W = CONST["OCT_GROOVE_W"]
D = CONST["OCT_GROOVE_D"]
DROP = CONST["OCT_DOT_DROP"]
T = CONST["TILE_T"]
MODULE = CONST["MODULE"]
HALF = CONST["HALF"]
S = P * (math.sqrt(2) - 1)          # tiling edge length
PROBE = 0.05                        # how far below a stone top we section

TILES = {"tile_full": MODULE, "tile_half": HALF}


def octagon_area(af):
    return 2 * (math.sqrt(2) - 1) * af * af


def section(mesh, zu):
    s = mesh.section(plane_origin=[0, T - zu, 0], plane_normal=[0, 1, 0])
    assert s is not None, f"no section at use height {zu}"
    path, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]))
    geom = unary_union(path.polygons_full)
    return list(geom.geoms) if hasattr(geom, "geoms") else [geom]


# --- constants ---------------------------------------------------------------------------

def test_pitch_is_half_inch():
    assert P == pytest.approx(0.5 * CONST["GRID"])


@pytest.mark.parametrize("length", [MODULE, HALF])
def test_pitch_divides_tiles(length):
    n = length / P
    assert n == pytest.approx(round(n)), "pattern must repeat a whole number of times"


def test_groove_flanks_within_45_degrees():
    """Width >= 2 x depth keeps both flanks at 45 degrees or flatter (on-edge printing)."""
    assert W >= 2 * D - 1e-9


def test_groove_and_dot_printable():
    assert W >= CONST["MIN_FEATURE"]
    assert S - W >= CONST["MIN_FEATURE"], "dot top must stay printable"


def test_dot_drop_shallower_than_groove():
    assert 0 < DROP < D


# --- geometry ----------------------------------------------------------------------------

@pytest.fixture(scope="module", params=list(TILES))
def tile(request):
    return request.param, TILES[request.param], render(request.param)


def test_octagon_tops(tile):
    name, length, r = tile
    polys = section(r.mesh, T - PROBE)
    n = round(length / P) * round(MODULE / P)
    assert len(polys) == n, f"{name}: expected {n} octagon tops, got {len(polys)}"
    expect = octagon_area(P - W + 2 * PROBE)
    areas = np.array([p.area for p in polys])
    assert np.allclose(areas, expect, rtol=0.05), f"{name}: octagon areas {areas.min():.1f}..{areas.max():.1f}, expected {expect:.1f}"


def test_dots_sit_below_octagons(tile):
    name, length, r = tile
    polys = section(r.mesh, T - DROP - PROBE)
    octs = round(length / P) * round(MODULE / P)
    dots = (round(length / P) + 1) * (round(MODULE / P) + 1)   # incl. half and quarter dots on edges
    assert len(polys) == octs + dots, f"{name}: expected {octs} octagons + {dots} dots, got {len(polys)}"


def test_no_border_pattern_runs_to_edges(tile):
    """No raised border (decision 48): the first stones sit half a groove in from each edge."""
    name, length, r = tile
    polys = section(r.mesh, T - PROBE)
    minx = min(p.bounds[0] for p in polys)
    maxx = max(p.bounds[2] for p in polys)
    miny = min(p.bounds[1] for p in polys)
    maxy = max(p.bounds[3] for p in polys)
    edge = W / 2 - PROBE
    assert minx == pytest.approx(edge, abs=0.05)
    assert miny == pytest.approx(edge, abs=0.05)
    assert length - maxx == pytest.approx(edge, abs=0.05)
    assert MODULE - maxy == pytest.approx(edge, abs=0.05)


def test_groove_floor_depth(tile):
    """Nothing of the paving reaches below the groove floor; the body is solid there."""
    name, length, r = tile
    polys = section(r.mesh, T - D - PROBE)
    assert len(polys) == 1
    assert polys[0].area == pytest.approx(length * MODULE, rel=0.02)
