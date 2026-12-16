# Signed-distance sculpting: smooth-blended primitives -> one watertight mesh (marching cubes)
import numpy as np
from skimage import measure

def _len(v): return np.sqrt((v * v).sum(-1))
def ellipsoid(c, r, rot=None):
    c = np.array(c, float); r = np.array(r, float)
    def f(P):
        q = P - c
        if rot is not None: q = q @ rot
        k0 = _len(q / r); k1 = _len(q / (r * r))
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    return f
def cone(a, b, r1, r2):
    a = np.array(a, float); b = np.array(b, float)
    def f(P):
        ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
        pa = P - a; y = pa @ ba; z = y - l2
        x2 = ((pa * l2 - y[..., None] * ba) ** 2).sum(-1); y2 = y * y * l2; z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        d = np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2,
            np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1))
        return d
    return f
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)
def ssub(a, b, k):   # a minus b
    h = np.clip(0.5 - 0.5 * (a + b) / k, 0, 1)
    return a * (1 - h) + (-b) * h + k * h * (1 - h)

def build(parts, bbox, step, k=0.03):
    """parts: list of (sdf_fn, k_override or None, 'add'/'sub'). returns verts, faces, normals"""
    (x0, y0, z0), (x1, y1, z1) = bbox
    xs = np.arange(x0, x1, step); ys = np.arange(y0, y1, step); zs = np.arange(z0, z1, step)
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).astype(np.float32)
    D = None
    for (fn, kk, op) in parts:
        d = fn(G)
        if D is None: D = d
        elif op == 'sub': D = ssub(D, d, kk if kk is not None else k)
        else: D = smin(D, d, kk if kk is not None else k)
    v, f, n, _ = measure.marching_cubes(D, 0.0, spacing=(step, step, step))
    v += np.array([x0, y0, z0])
    return v, f, -n
