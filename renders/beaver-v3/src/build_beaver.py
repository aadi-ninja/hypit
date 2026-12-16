import bpy, sys, math, numpy as np
sys.path.insert(0, '/tmp/claude-0/v3')
from lib3 import *
def make_beaver(name='beaver', coll=None, tag='beaver', hs=1.0):
    H = lambda c: (0.20 + (c[0] - 0.20) * hs, c[1] * hs, 0.19 + (c[2] - 0.19) * hs)
    d = np.load(f'/tmp/claude-0/v3/chars/{tag}_body.npz')
    pal = ['#9a5a2e', '#c98e5c', '#4a2c1c', '#2a1a14']
    body = mesh_from(name + '_body', d['v'], d['f'], toon('bz', use_attr=True), d['c'], pal, coll=coll); outline(body, 0.0045)
    t = np.load(f'/tmp/claude-0/v3/chars/{tag}_tail.npz')
    tail = mesh_from(name + '_tail', t['v'], t['f'], toon('btail', '#3e3433'), coll=coll); outline(tail, 0.004)
    parts = [body, tail]
    EYE = toon('eye', '#141010', emit=True); HL = toon('hl', '#ffffff', emit=True); TOOTH = toon('tooth', '#f0922c')
    for s in (-1, 1):
        e = prim('uv_sphere', name + '_eye', H((0.355, s * 0.066, 0.248)), tuple(v * hs * (1.15 if hs > 1 else 1) for v in (0.016, 0.016, 0.018)), EYE, segments=16, ring_count=10); parts.append(e)
        h = prim('uv_sphere', name + '_hl', H((0.366, s * 0.074, 0.258)), (0.005 * hs,) * 3, HL, segments=8, ring_count=6); parts.append(h)
    for s in (-1, 1):
        tt = prim('cube', name + '_tooth', H((0.443, s * 0.0085, 0.137)), tuple(v * hs for v in (0.006, 0.0078, 0.016)), TOOTH); tt.rotation_euler.y = math.radians(-12)
        bv = tt.modifiers.new('b', 'BEVEL'); bv.width = 0.003; bv.segments = 2; outline(tt, 0.0018); parts.append(tt)
    return parts
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = scene_setup(res=(1600, 900), samples=16)
    g = prim('plane', 'ground', (0, 0, 0), (3, 3, 1), toon('ground', '#6cc04a'))
    make_beaver()
    k = make_beaver('kit', tag='kit', hs=1.3)
    kr = bpy.data.objects.new('kitroot', None); sc.collection.objects.link(kr)
    for o in k: o.parent = kr
    kr.scale = (0.45,) * 3; kr.location = (0.25, 0.45, 0)
    co, t = camera((0, 0, 0), (0.02, 0, 0.17), lens=60)
    views = {'side': (0.05, -2.2, 0.35), 'front': (2.2, 0, 0.45), 'three_q': (1.5, -1.5, 0.55), 'back': (-2.2, 0.3, 0.45)}
    for k, loc in views.items():
        co.location = loc; sc.render.filepath = f'/tmp/claude-0/v3/chars/beaver_{k}.png'; bpy.ops.render.render(write_still=True)
