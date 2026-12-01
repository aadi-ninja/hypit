# Dewclaw brake, coordinator round 3 (shots 15-17, 28.16-35.22 s):
#  1. through the slide the hind hooves stay ON the slab (body lowered where the legs can't reach) and the dewclaws are pressed
#     0-5 mm INTO the rock the whole time (contact key, re-solved after the body change);
#  2. bigger cartoon dewclaws (1.6x), darker, clear ink, tipped down and back into the slab;
#  3. braking reads: two light rock-coloured grooves that grow behind the dewclaws, grit spray + dust puffs from the contact;
#  4. no stray dark pebble in front of the lens at 33.2 s.
#   blender -b film_d.blend --python dewfix4_v3.py -- [save]
import bpy, bmesh, sys, math, random
from mathutils import Vector as V3, Matrix
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']; cam = sc.camera
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def gz(p):
    o = p + V3((0, 0, 0.3)); d_ = bpy.context.evaluated_depsgraph_get()
    for _ in range(30):
        h = sc.ray_cast(d_, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud', 'dust', 'groove')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def lows(o, k):
    vs = o.data.vertices; st = max(1, len(vs) // 200); P = [o.matrix_world @ vs[i].co for i in range(0, len(vs), st)]; P.sort(key=lambda p: p.z); return P[:k]
def evlow(o):
    d_ = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear()
    return min(P, key=lambda p: p.z)
A, B = F(28.16), F(35.22); S0, S1 = F(30.2), F(33.1)
HOOF = {sd: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'hp' + sd][0] for sd in 'LR'}
DEW = {sd: [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd][0] for sd in 'LR'}
def fc(idb, path, i):
    for c in idb.animation_data.action.fcurves:
        if c.data_path == path and c.array_index == i: return c
# ---- 2. bigger, darker, tipped dewclaws (all four legs; basis and the 'down' key alike) --------------------------------
ink = bpy.data.materials.get('ink')
for o in [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]:
    if o.get('big'): continue
    me = o.data; c = sum((v.co for v in me.vertices), V3()) / len(me.vertices)
    sc.frame_set(1); bpy.context.view_layer.update()
    inv = o.matrix_world.inverted().to_3x3(); fw = inv @ (mum.matrix_world.to_3x3() @ V3((1, 0, 0))); side = inv @ (mum.matrix_world.to_3x3() @ V3((0, 1, 0)))
    R = Matrix.Rotation(math.radians(-28), 3, side.normalized())                    # tip: claw points down and back
    T = lambda p: c + R @ ((p - c) * 1.6)
    keys = me.shape_keys.key_blocks if me.shape_keys else []
    if keys:
        base = keys[0]; b0 = [base.data[i].co.copy() for i in range(len(me.vertices))]
        delta = {kb.name: [kb.data[i].co - b0[i] for i in range(len(me.vertices))] for kb in keys}
        for kb in keys:
            for i, d in enumerate(kb.data): d.co = T(b0[i]) + delta[kb.name][i]
        for i, v in enumerate(me.vertices): v.co = T(b0[i])
    else:
        for v in me.vertices: v.co = T(v.co)
    me.update()
    for m in me.materials:
        if m and m.name != 'ink':
            for n in (m.node_tree.nodes if m.use_nodes else []):
                for inp in n.inputs:
                    if inp.type == 'RGBA' and inp.name.lower() in ('color', 'base color', 'col', 'colour'): inp.default_value = (0.035, 0.026, 0.02, 1)
    if ink and not [md for md in o.modifiers if md.type == 'SOLIDIFY']:
        if 'ink' not in [m.name for m in me.materials]: me.materials.append(ink)
        md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = 0.0022; md.offset = 1; md.use_flip_normals = True; md.material_offset = len(me.materials) - 1
    o['big'] = 1
bpy.context.view_layer.update()
# ---- 1. hooves on the slab through the slide: lower the body where the legs can't reach, then pin the IK targets ------
cz = fc(mum, 'location', 2); ikz = {sd: fc(O['mum_ik_H' + sd], 'location', 2) for sd in 'LR'}
for it in range(2):
    drop = {}; pin = {}
    for f in range(S0, S1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update(); g = {}
        for sd in 'LR':
            P = lows(HOOF[sd], 10); g[sd] = min(p.z - (gz(p) or -9) for p in P)
        drop[f] = max(0.0, min(0.12, max(g.values()) - 0.003)) if max(g.values()) < 0.25 else 0.0
        pin[f] = {sd: (g[sd] - 0.002 if -0.05 < g[sd] < 0.25 else 0.0) for sd in 'LR'}
    def smo(D, f, k=6):
        ks = [q for q in range(f - k, f + k + 1) if q in D]; return sum(D[q] for q in ks) / len(ks) if ks else 0.0
    V = {}
    for f in range(S0, S1 + 1):
        e = min(1.0, (f - S0) / 15, (S1 - f) / 15); d = smo(drop, f) * max(0.0, e)
        V[f] = (cz.evaluate(f) - d, {sd: ikz[sd].evaluate(f) - smo({q: pin[q][sd] for q in pin}, f) * max(0.0, e) for sd in 'LR'})
    for f, (z, ik) in V.items():
        cz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'})
        for sd in 'LR': ikz[sd].keyframe_points.insert(f, ik[sd], options={'REPLACE', 'FAST'})
    cz.update(); [ikz[sd].update() for sd in 'LR']
    print('PIN pass', it, 'max body drop %.3f' % max(drop.values()))
# ---- dewclaw contact key, re-solved for the new pose: 0-5 mm into the rock the whole brake -----------------------------
L = 0.066
for sd in 'LR':
    o = DEW[sd]; kb = o.data.shape_keys.key_blocks['down']; kb.slider_max = 2.0
    for f in range(A, B + 1, 2):
        sc.frame_set(f); kb.value = 0; bpy.context.view_layer.update(); p = evlow(o); g = gz(p); gap = p.z - g if g is not None else 1.0
        kb.value = max(0.0, min(1.9, (gap + 0.003) / L)) if gap < 0.13 else 0.0
        kb.keyframe_insert('value', frame=f)
# ---- 4. stray dark pebble near the lens at 33.2 s ------------------------------------------------------------------------
sc.frame_set(F(33.2)); c0 = cam.matrix_world.translation.copy(); hid = 0
for o in [o for o in O if o.name.split('.')[0] in ('pebble', 'grit')]:
    if (o.matrix_world.translation - c0).length < 0.9:
        for f, v in ((F(32.9), True), (F(33.9), False)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        hid += 1
print('PEBBLES hidden near lens', hid)
# ---- 3. braking marks: grooves that grow behind both dewclaws + grit + dust -------------------------------------------
for o in [o for o in O if o.name.split('.')[0] in ('scrape', 'groove', 'dust')]: bpy.data.objects.remove(o)
gm = bpy.data.materials.get('groove_v3') or bpy.data.materials.new('groove_v3'); gm.diffuse_color = (0.93, 0.78, 0.62, 1)
if not gm.use_nodes: gm.use_nodes = True
bsdf = [n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
if bsdf: bsdf[0].inputs['Base Color'].default_value = (0.93, 0.78, 0.62, 1); bsdf[0].inputs['Roughness'].default_value = 1.0
dm = bpy.data.materials.get('dust_v3') or bpy.data.materials.new('dust_v3'); dm.use_nodes = True; dm.diffuse_color = (0.95, 0.88, 0.78, 1)
db = [n for n in dm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
if db: db[0].inputs['Base Color'].default_value = (0.95, 0.88, 0.78, 1); db[0].inputs['Alpha'].default_value = 0.55
dm.blend_method = 'BLEND' if hasattr(dm, 'blend_method') else None
random.seed(5); grit = [o for o in O if o.name.startswith('grit')]; gi = 0; npts = 0
for sd in 'LR':
    path = []
    for f in range(F(30.25), F(33.0) + 1, 3):
        sc.frame_set(f); bpy.context.view_layer.update(); p = evlow(DEW[sd]); g = gz(p)
        if g is not None and p.z - g < 0.008: path.append((f, V3((p.x, p.y, g + 0.0015))))
    npts += len(path)
    for i in range(len(path) - 1):
        (f0, a), (f1, b) = path[i], path[i + 1]
        if (b - a).length > 0.15 or (b - a).length < 1e-4: continue
        side = (b - a).cross(V3((0, 0, 1))).normalized() * 0.0045
        me = bpy.data.meshes.new('groove'); me.from_pydata([a - side, a + side, b + side, b - side], [], [(0, 1, 2, 3)]); me.materials.append(gm)
        o = bpy.data.objects.new('groove', me); sc.collection.objects.link(o); o['kind'] = 'fx'; o.visible_shadow = False
        for f, v in ((1, True), (f1, False), (F(36.2), True)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        if i % 3 == 0:                                                                   # dust puff from the contact
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.02); m2 = bpy.data.meshes.new('dust'); bm.to_mesh(m2); bm.free(); m2.materials.append(dm)
            d = bpy.data.objects.new('dust', m2); sc.collection.objects.link(d); d['kind'] = 'fx'; d.visible_shadow = False; d.location = a + V3((0, 0, 0.01))
            for f, s_ in ((f0 - 1, 0.01), (f0, 0.4), (f0 + 14, 1.6), (f0 + 26, 0.01)):
                d.scale = (s_, s_, s_ * 0.7); d.location = a + V3((-0.03 * (f - f0) / 26, 0, 0.01 + 0.03 * max(0, f - f0) / 26)); d.keyframe_insert('scale', frame=f); d.keyframe_insert('location', frame=f)
        if gi < len(grit) and i % 2 == 0:                                                # grit flies back off the contact
            o2 = grit[gi]; gi += 1; vx, vy, vz = random.uniform(-0.5, -0.2), random.uniform(-0.15, 0.15), random.uniform(0.3, 0.6)
            o2.animation_data_clear(); o2.location = (0, -40, -300); o2.keyframe_insert('location', frame=f0 - 1)
            for j in range(0, 40, 2):
                tt = j / 60; o2.location = a + V3((vx * tt, vy * tt, 0.01 + vz * tt - 4.9 * tt * tt)); o2.keyframe_insert('location', frame=f0 + j)
            o2.location = (0, -40, -300); o2.keyframe_insert('location', frame=f0 + 42)
print('BRAKE MARKS', npts, 'contact points')
for t in (28.6, 29.4, 30.4, 30.8, 31.2, 31.6, 32.0, 32.4, 32.8, 33.4, 34.2, 35.0):
    sc.frame_set(F(t)); bpy.context.view_layer.update(); s = 'FIX4 %.1fs' % t
    for sd in 'LR':
        h = min(p.z - (gz(p) or -9) for p in lows(HOOF[sd], 10)); p = evlow(DEW[sd]); g = gz(p); s += '  H%s hoof %+.3f dew %+.3f' % (sd, h, p.z - g if g is not None else 9)
    print(s)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
