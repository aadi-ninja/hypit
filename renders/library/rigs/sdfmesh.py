# Crisp SDF sculpt for the base rigs (leopard v2, aadi 2026-12-03: "face too low poly", the metaball blend read as a plush blob).
# The same ('ell' | 'cap' | 'sub') part list the rigs feed to blob_mesh, blended with a SMALL per-part smooth-min, so brow,
# cheekbones, muzzle, whisker pads and toes keep their shape. Marching cubes needs scikit-image, which Blender's Python lacks:
#   mesh(parts, step) -> (verts, faces) from a cache file next to this module (committed, so the laptop never needs skimage);
#   on a miss it bakes with the system python:  python3 sdfmesh.py parts.json out.npz
import os, sys, json, hashlib, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, 'sdf_cache')

def _ell(P, c, r):
    q = (P - c) / r; k0 = np.sqrt((q * q).sum(-1)); k1 = np.sqrt((((P - c) / (r * r)) ** 2).sum(-1))
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)

def _cap(P, a, b, r):
    pa = P - a; ba = b - a; h = np.clip((pa @ ba) / max(ba @ ba, 1e-12), 0, 1)
    return np.sqrt(((pa - h[..., None] * ba) ** 2).sum(-1)) - r

def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

def _ssub(a, b, k):
    h = np.clip(0.5 - 0.5 * (a + b) / k, 0, 1); return a * (1 - h) + (-b) * h + k * h * (1 - h)

def _k(p, kmul):
    if p[0] in ('ell', 'sub') and len(p) > 3: return float(p[3])   # explicit blend radius (v2d: muzzle melts into the cheeks)
    size = min(p[2]) if p[0] in ('ell', 'sub') else p[3]
    return float(np.clip(kmul * size, 0.004, 0.03))

def bake(parts, step, kmul=0.35):
    from skimage import measure
    lo = np.min([np.array(p[1]) - (np.max(p[2]) if p[0] != 'cap' else p[3]) for p in parts] + [np.array(p[2]) - p[3] for p in parts if p[0] == 'cap'], 0) - 0.03
    hi = np.max([np.array(p[1]) + (np.max(p[2]) if p[0] != 'cap' else p[3]) for p in parts] + [np.array(p[2]) + p[3] for p in parts if p[0] == 'cap'], 0) + 0.03
    xs, ys, zs = [np.arange(lo[i], hi[i], step) for i in range(3)]
    D = np.full((len(xs), len(ys), len(zs)), 1.0, np.float32)
    order = [p for p in parts if p[0] != 'sub'] + [p for p in parts if p[0] == 'sub']
    for p in order:                                   # evaluate each part only inside its own box (fast)
        if p[0] == 'cap': a, b, r = np.array(p[1]), np.array(p[2]), p[3]; plo, phi = np.minimum(a, b) - r, np.maximum(a, b) + r
        else: c, r = np.array(p[1]), np.array(p[2]); plo, phi = c - r, c + r
        k = _k(p, kmul); plo = plo - 2 * k - step; phi = phi + 2 * k + step
        i0 = [max(0, int((plo[i] - lo[i]) / step)) for i in range(3)]; i1 = [min(len(v), int((phi[i] - lo[i]) / step) + 2) for i, v in enumerate((xs, ys, zs))]
        G = np.stack(np.meshgrid(xs[i0[0]:i1[0]], ys[i0[1]:i1[1]], zs[i0[2]:i1[2]], indexing='ij'), -1)
        d = _cap(G, a, b, r) if p[0] == 'cap' else _ell(G, c, r)
        sl = (slice(i0[0], i1[0]), slice(i0[1], i1[1]), slice(i0[2], i1[2]))
        D[sl] = (_ssub(D[sl], d, k) if p[0] == 'sub' else _smin(D[sl], d, k)).astype(np.float32)
    v, f, _, _ = measure.marching_cubes(D, 0.0, spacing=(step, step, step))
    v += lo                                           # skimage winding is already outward (reversing it flipped every normal: v2b's cream back)
    return v.astype(np.float32), f.astype(np.int32)

def _key(parts, step, kmul):
    return hashlib.sha1(json.dumps([parts, step, kmul], default=float, sort_keys=True).encode()).hexdigest()[:16]

def mesh(parts, step, kmul=0.35):
    parts = [[p[0]] + [[round(float(c), 5) for c in x] if hasattr(x, '__len__') else round(float(x), 5) for x in p[1:]] for p in parts]   # rounded: the same key on every machine
    os.makedirs(CACHE, exist_ok=True); path = os.path.join(CACHE, _key(parts, step, kmul) + '.npz')
    if not os.path.exists(path):
        try:
            v, f = bake(parts, step, kmul); np.savez_compressed(path, v=v, f=f)
        except ImportError:                           # inside Blender: bake with the system python (needs scikit-image there)
            js = path[:-4] + '.json'; json.dump(dict(parts=parts, step=step, kmul=kmul), open(js, 'w'))
            subprocess.run(['python3', os.path.abspath(__file__), js, path], check=True); os.remove(js)
    z = np.load(path); return z['v'], z['f']

if __name__ == '__main__':
    j = json.load(open(sys.argv[1])); v, f = bake(j['parts'], j['step'], j['kmul']); np.savez_compressed(sys.argv[2], v=v, f=f)
    print('baked', len(v), 'verts', flush=True)
