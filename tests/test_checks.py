"""Self-tests for the geometry checks: prove they catch what they claim to."""
import trimesh
from trimesh.creation import box

from checks import bad_overhang


def _t_shape():
    stem = box([10, 10, 20]); stem.apply_translation([0, 0, 10])
    cap = box([30, 10, 4]); cap.apply_translation([0, 0, 22])
    return trimesh.util.concatenate([stem, cap])  # overlap is fine for normal checks


def test_flat_ceiling_is_flagged():
    area, _ = bad_overhang(_t_shape(), 45)
    assert area > 100   # two 10x10 ledges under the cap


def test_ceiling_at_declared_bridge_is_allowed():
    area, _ = bad_overhang(_t_shape(), 45, allowed_z=[0, 20])
    assert area < 1e-6


def test_plain_box_is_clean():
    b = box([10, 10, 10]); b.apply_translation([0, 0, 5])
    area, _ = bad_overhang(b, 45, allowed_z=[0])
    assert area < 1e-6


def test_45_degree_chamfer_passes_and_60_fails():
    def wedge(deg):
        import math
        run = 10 * math.tan(math.radians(deg))   # horizontal run for 10 mm rise
        # triangular prism: underside slopes `deg` from vertical
        v = [[0, 0, 0], [0, 10, 0], [run, 0, 10], [run, 10, 10], [0, 0, 10], [0, 10, 10]]
        f = [[0, 2, 1], [1, 2, 3], [0, 1, 4], [1, 5, 4], [2, 4, 5], [2, 5, 3], [0, 4, 2], [1, 3, 5]]
        m = trimesh.Trimesh(v, f); m.fix_normals(); return m
    assert bad_overhang(wedge(45), 45, [0])[0] < 1e-6
    assert bad_overhang(wedge(60), 45, [0])[0] > 10
