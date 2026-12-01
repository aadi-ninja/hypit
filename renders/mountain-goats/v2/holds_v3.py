# Small rock holds under hooves that stand past a ledge edge (like real goats on a cliff face: every hoof on a tiny hold).
# For each goat, wherever a hoof stays still for >= 0.25 s with no rock under it but rock at its own height close by,
# a little knob of ledge rock is added with its top at the sole (contact <= 1 cm). Reports the worst standing gap after.
#   blender -b film.blend --python holds_v3.py -- [save]
import bpy, bmesh, sys, math, random
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def ground(p, up=0.25, dist=3.0):
    dg = bpy.context.evaluated_depsgraph_get(); o = p + V3((0, 0, up))
    for _ in range(30):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=dist)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') in ('fx', 'hold') or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')):
            o = h[1] - V3((0, 0, 1e-4)); continue
        return h
    return None
def sole(h):                       # lowest point of the hoof (pad included) and its centre
    pts = [h.matrix_world @ V3(c) for c in h.bound_box]; pad = O.get(h.get('pad', ''))
    if pad: pts += [pad.matrix_world @ V3(c) for c in pad.bound_box]
    lo = min(p.z for p in pts); c = sum(pts, V3()) / len(pts); return V3((c.x, c.y, lo))
RIGS = [O[n] for n in ('mum_rig', 'kid_rig', 'goat2_rig') if n in O]
need = []                          # (rig, hoof, frame, sole point, nearby rock object, rock point)
for rig in RIGS:
    hooves = [o for o in rig.children if o.name.split('.')[0].endswith('_hoof') and o.parent_bone]
    track = {h.name: [] for h in hooves}
    for f in range(1, sc.frame_end + 1, 4):                    # pass 1: where does each hoof stand still?
        sc.frame_set(f)
        for h in hooves: track[h.name].append((f, sole(h)))
    for h in hooves:
        runs = []; cur = []
        for f, p in track[h.name]:
            if cur and (p - cur[-1][1]).length < 0.004: cur.append((f, p))
            else:
                if len(cur) >= 4: runs.append(cur)
                cur = [(f, p)]
        if len(cur) >= 4: runs.append(cur)
        for run in runs:                                        # pass 2: one ground test per standing spot
            f, p = run[len(run) // 2]; sc.frame_set(f); p = sole(h)
            g = ground(p); gap = p.z - g[1].z if g else 9
            if gap <= 0.012: continue
            best = None
            for k in range(8):
                a = 2 * math.pi * k / 8
                for r in (0.07, 0.15):
                    gg = ground(p + V3((math.cos(a) * r, math.sin(a) * r, 0)), up=0.05, dist=0.12)
                    if gg and abs(gg[1].z - p.z) < 0.035 and (best is None or r < best[0]): best = (r, gg)
            if best: need += [(rig.name, h.name, f, p.copy(), best[1][4], best[1][1].copy())] * 2
# cluster per hoof: one hold per standing spot
spots = []
for rn, hn, f, p, ob, q in need:
    for sp in spots:
        if sp['h'] == hn and (sp['p'] - p).length < 0.035: sp['n'] += 1; sp['zs'].append(p.z); break
    else: spots.append(dict(h=hn, p=p, n=1, zs=[p.z], ob=ob, q=q, f=f))
random.seed(7); made = 0
for sp in spots:
    if sp['n'] < 2: continue
    p = sp['p'].copy(); p.z = min(sp['zs']) - 0.003                       # top just under the sole
    d = sp['q'] - p; d.z = 0; L = max(0.07, d.length + 0.05)                  # reach back into the rock it grows from
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= L * 0.55; v.co.y *= 0.055; v.co.z *= 0.05
        v.co += V3((random.uniform(-1, 1) * 0.006, random.uniform(-1, 1) * 0.006, random.uniform(-1, 1) * 0.004))
        if v.co.z > 0.03: v.co.z = 0.03 + (v.co.z - 0.03) * 0.25              # flat-ish top
    me = bpy.data.meshes.new('hold'); bm.to_mesh(me); bm.free()
    for m in sp['ob'].data.materials: me.materials.append(m)
    o = bpy.data.objects.new('hold', me); sc.collection.objects.link(o); o['kind'] = 'set'
    ang = math.atan2(d.y, d.x) if d.length > 1e-4 else 0.0
    o.rotation_euler = (0, 0, ang); o.location = p + V3((math.cos(ang), math.sin(ang), 0)) * (L * 0.55 - 0.03) - V3((0, 0, 0.03))
    md = o.modifiers.new('ink', 'SOLIDIFY'); src = [m for m in sp['ob'].modifiers if m.type == 'SOLIDIFY']
    if src: md.thickness = src[0].thickness * 0.5; md.material_offset = src[0].material_offset; md.use_flip_normals = src[0].use_flip_normals; md.offset = src[0].offset
    for pl in me.polygons: pl.material_index = 0
    made += 1
print('HOLDS', made, 'from', len(need), 'samples,', len(spots), 'spots')
# report: worst gap of a standing hoof after the holds
worst = {}
for rig in RIGS:
    hooves = [o for o in rig.children if o.name.split('.')[0].endswith('_hoof') and o.parent_bone]
    for t in (9.5, 12.9, 13.5, 14.5, 16.0, 19.0, 21.0, 24.0, 29.0, 34.0, 40.0, 46.0, 52.0, 60.0, 70.0):
        sc.frame_set(F(t))
        for h in hooves:
            s_ = sole(h); g = ground(s_); gap = s_.z - g[1].z if g else 9
            print('GAP %s %.1fs %s %+.3f' % (rig.name, t, h.parent_bone, gap))
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
