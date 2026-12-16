import bpy, sys, math, numpy as np
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
def make_wolf(name='wolf', coll=None):
    d = np.load('/tmp/claude-0/v3/chars/wolf_body.npz')
    pal = ['#8d8f98', '#ece3d0', '#55565f', '#1c1c20', '#2e2f36']
    body = mesh_from(name + '_body', d['v'], d['f'], toon('wz', use_attr=True), d['c'], pal, coll=coll); outline(body, 0.006)
    parts = [body]
    EYE = toon('weye', '#e0a52a', emit=True); PUP = toon('eye', '#141010', emit=True); HL = toon('hl', '#ffffff', emit=True)
    for s in (-1, 1):
        parts.append(prim('uv_sphere', name + '_eye', (0.705, s * 0.058, 0.865), (0.011, 0.016, 0.011), EYE, segments=16, ring_count=10))
        parts.append(prim('uv_sphere', name + '_pupil', (0.714, s * 0.064, 0.866), (0.006, 0.009, 0.008), PUP, segments=12, ring_count=8))
        parts.append(prim('uv_sphere', name + '_hl', (0.716, s * 0.068, 0.871), (0.0028,) * 3, HL, segments=8, ring_count=6))
    return parts
