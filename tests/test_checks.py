"""Unit tests for the overhang checker on synthetic meshes."""
import numpy as np
import trimesh

from checks import bad_overhang


def _wedge(angle_from_vertical_deg):
    """A block whose underside slopes at the given angle from vertical, lifted off the bed."""
    a = np.radians(angle_from_vertical_deg)
    run = 10 / np.tan(np.pi / 2 - a) if angle_from_vertical_deg < 89.9 else None
    if run is None:
        return trimesh.creation.box([10, 10, 2], trimesh.transformations.translation_matrix([0, 0, 6]))
    prof = [[0, 5], [10, 5 + 10 / np.tan(a)], [10, 30], [0, 30]]
    pts = [[x, y, z] for x, z in prof for y in (0, 10)]
    return trimesh.Trimesh(vertices=pts).convex_hull


def test_flat_ceiling_is_flagged():
    area, _ = bad_overhang(_wedge(90), 45)
    assert area > 50


def test_60_degree_slope_is_flagged():
    area, _ = bad_overhang(_wedge(60), 45)
    assert area > 50


def test_45_degree_slope_passes():
    area, _ = bad_overhang(_wedge(45), 45)
    assert area < 0.5


def test_exemption_removes_faces():
    m = _wedge(90)
    area, _ = bad_overhang(m, 45, exempt=lambda c: np.ones(len(c), dtype=bool))
    assert area == 0
