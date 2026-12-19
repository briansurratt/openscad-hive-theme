"""Pure geometry checks, kept separate so they can be unit-tested on synthetic meshes."""
import math

import numpy as np

Z_EPS = 0.02


def bad_overhang(mesh, max_overhang_deg, allowed_z=(), slack_deg=0.5):
    """Return (area_mm2, sample_z_levels) of downward faces steeper than
    max_overhang_deg from vertical, ignoring faces lying flat at any allowed z."""
    limit = math.radians(max_overhang_deg + slack_deg)
    nz = mesh.face_normals[:, 2]
    angle_from_vertical = np.arcsin(np.clip(-nz, 0, 1))
    steep = (nz < 0) & (angle_from_vertical > limit)
    zs = mesh.triangles[:, :, 2]
    allowed = np.zeros(len(mesh.faces), dtype=bool)
    for z in allowed_z:
        allowed |= np.all(np.abs(zs - z) < Z_EPS, axis=1)
    bad = steep & ~allowed
    levels = sorted(set(np.round(mesh.triangles_center[bad][:, 2], 2)))[:10]
    return float(mesh.area_faces[bad].sum()), levels
