"""Pure geometry checks, kept separate so they can be unit-tested on synthetic meshes."""
import math

import numpy as np

Z_EPS = 0.02


def bad_overhang_mask(mesh, max_overhang_deg, slack_deg=0.5):
    """Boolean mask of downward faces steeper than max_overhang_deg from vertical,
    ignoring faces lying flat on the bed (z = 0)."""
    limit = math.radians(max_overhang_deg + slack_deg)
    nz = mesh.face_normals[:, 2]
    angle_from_vertical = np.arcsin(np.clip(-nz, 0, 1))
    steep = (nz < 0) & (angle_from_vertical > limit)
    on_bed = np.all(np.abs(mesh.triangles[:, :, 2]) < Z_EPS, axis=1)
    return steep & ~on_bed


def bad_overhang(mesh, max_overhang_deg, exempt=None):
    """Return (area_mm2, sample_centres) of steep downward faces, excluding faces whose
    centre satisfies exempt(centres) -> bool mask (e.g. inside a slot envelope)."""
    bad = bad_overhang_mask(mesh, max_overhang_deg)
    if exempt is not None and bad.any():
        idx = np.where(bad)[0]
        bad[idx[exempt(mesh.triangles_center[idx])]] = False
    return float(mesh.area_faces[bad].sum()), mesh.triangles_center[bad][:5].round(2)


def in_slot_envelope(slot, pts, half_w, depth, half_h, tol=0.1):
    """Mask of points inside a slot's envelope (local u, v, w box)."""
    l = slot.local(pts)
    return (np.abs(l[:, 0]) <= half_w + tol) & (l[:, 1] >= -tol) & (l[:, 1] <= depth + tol) \
        & (np.abs(l[:, 2]) <= half_h + tol)
