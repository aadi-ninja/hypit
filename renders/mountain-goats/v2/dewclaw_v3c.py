# Dewclaw brake, final (shots 15-17, 28.16-35.22 s). Real-size dewclaws (set low on the fetlock in the rig) TOUCH the slab:
#  a. no round holds on the slab; b. hind hooves held on the slab through the slide (body lowered where legs can't reach);
#  c. per frame pair: the hock drops and the hoof rocks back (pastern flattens, heel low) until the dewclaws reach the rock,
#     hoof kept flat on the slab; d. last millimetres by a tiny reach key (<= 1 cm, invisible); e. HARD CHECK every braking
#     frame: dewclaw lowest vertex to slab in [-5, 0] mm (touching / just pressing in); f. grooves, grit, dust from the
#     contact; g. steady low side-on camera (HL), shot 17 on the near leg (HR).
#   blender -b film_p.blend --python dewclaw_v3c.py -- [save]
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector as V3, Matrix
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']; cam = sc.camera; tgt = cam.constraints[0].target
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def dgr(): return bpy.context.evaluated_depsgraph_get()
def gz(p):
    o = p + V3((0, 0, 0.3)); d_ = dgr()
    for _ in range(30):
        h = sc.ray_cast(d_, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud', 'dust', 'groove')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
def fc(idb, path, i):
    for c in idb.animation_data.action.fcurves:
        if c.data_path == path and c.array_index == i: return c
def pts(o):
    d_ = dgr(); oe = o.evaluated_get(d_); me = oe.to_mesh(); P = [o.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
def low(o, k=1): P = pts(o); P.sort(key=lambda p: p.z); return P[:k]
A, B = F(28.16), F(35.22); S0, S1 = F(30.2), F(33.1)
HOOF = {sd: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == 'hp' + sd][0] for sd in 'LR'}
DEW = {sd: [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw') and o.parent_bone == 'hm' + sd][0] for sd in 'LR'}
IK = {sd: O['mum_ik_H' + sd] for sd in 'LR'}; HP = {sd: mum.pose.bones['hp' + sd] for sd in 'LR'}
def hoofgap(sd): return min(p.z - (gz(p) or -9) for p in low(HOOF[sd], 10))
def dewgap(sd): p = low(DEW[sd])[0]; g = gz(p); return p.z - g if g is not None else 9.0
# a. no round holds on the braking slab
gone = 0
for f in range(A, B + 1, 30):
    sc.frame_set(f); p = mum.matrix_world.translation
    for o in [o for o in O if o.name.startswith('hold')]:
        if (o.location - p).xy.length < 0.9: bpy.data.objects.remove(o); gone += 1
print('HOLDS REMOVED', gone)
# b. hooves on the slab through the slide
cz = fc(mum, 'location', 2); ikz = {sd: fc(IK[sd], 'location', 2) for sd in 'LR'}
for it in range(2):
    drop = {}; pin = {}
    for f in range(S0, S1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update(); g = {sd: hoofgap(sd) for sd in 'LR'}
        drop[f] = max(0.0, min(0.12, max(g.values()) - 0.003)) if max(g.values()) < 0.25 else 0.0
        pin[f] = {sd: (g[sd] - 0.002 if -0.05 < g[sd] < 0.25 else 0.0) for sd in 'LR'}
    def smo(D, f, k=6):
        ks = [q for q in range(f - k, f + k + 1) if q in D]; return sum(D[q] for q in ks) / len(ks) if ks else 0.0
    V = {}
    for f in range(S0, S1 + 1):
        e = max(0.0, min(1.0, (f - S0) / 15, (S1 - f) / 15))
        V[f] = (cz.evaluate(f) - smo(drop, f) * e, {sd: ikz[sd].evaluate(f) - smo({q: pin[q][sd] for q in pin}, f) * e for sd in 'LR'})
    for f, (z, ik) in V.items():
        cz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'})
        for sd in 'LR': ikz[sd].keyframe_points.insert(f, ik[sd], options={'REPLACE', 'FAST'})
    cz.update(); [ikz[sd].update() for sd in 'LR']
    print('PIN pass', it, 'max body drop %.3f' % max(drop.values()))
# c. heel low: drop the hock, rock the hoof back (toe up) so it stays flat, until the dewclaws reach the rock
SIGN = {}
sc.frame_set(F(29.4))
for sd in 'LR':
    r0 = HP[sd].rotation_euler.x; HP[sd].rotation_euler.x = r0 + 0.3; bpy.context.view_layer.update(); a = hoofgap(sd)
    HP[sd].rotation_euler.x = r0 - 0.3; bpy.context.view_layer.update(); b = hoofgap(sd); HP[sd].rotation_euler.x = r0; SIGN[sd] = 1 if a > b else -1
SOL = {sd: {} for sd in 'LR'}
for f in range(A, B + 1, 2):
    sc.frame_set(f)
    for sd in 'LR':
        z0 = IK[sd].location.z; r0 = HP[sd].rotation_euler.x; bpy.context.view_layer.update(); hg = hoofgap(sd); dg_ = dewgap(sd)
        if hg > 0.03 or dg_ > 0.2: SOL[sd][f] = (0.0, 0.0); continue                     # leg not on the slab: leave it
        d = 0.0; b = 0.0
        for _ in range(3):
            d = max(0.0, min(0.07, d + dg_ + 0.002)); IK[sd].location.z = z0 - d; HP[sd].rotation_euler.x = r0 + b; bpy.context.view_layer.update()
            hg = hoofgap(sd)
            if hg < -0.002: b += SIGN[sd] * min(0.8, math.asin(min(1.0, (-hg + 0.001) / 0.06)))
            HP[sd].rotation_euler.x = r0 + b; bpy.context.view_layer.update(); dg_ = dewgap(sd)
            if abs(dg_ + 0.002) < 0.002 and hoofgap(sd) > -0.004: break
        IK[sd].location.z = z0; HP[sd].rotation_euler.x = r0; SOL[sd][f] = (d, b)
for sd in 'LR':
    cp = fc(mum, 'pose.bones["hp%s"].rotation_euler' % sd, 0); V = {}
    for f in range(A, B + 1):
        ks = [q for q in range(f - 4, f + 5) if q in SOL[sd]]; d = sum(SOL[sd][q][0] for q in ks) / len(ks); b = sum(SOL[sd][q][1] for q in ks) / len(ks)
        V[f] = (ikz[sd].evaluate(f) - d, cp.evaluate(f) + b)
    for f, (z, r) in V.items(): ikz[sd].keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); cp.keyframe_points.insert(f, r, options={'REPLACE', 'FAST'})
    ikz[sd].update(); cp.update()
# d. the last millimetres: a tiny reach key on the claw tips (<= 1 cm), solved every frame of the brake
RL = 0.010
for sd in 'LR':
    o = DEW[sd]; sc.frame_set(F(29.4)); bpy.context.view_layer.update()
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    kb = o.data.shape_keys.key_blocks.get('reach') or o.shape_key_add(name='reach', from_mix=False); kb.slider_min, kb.slider_max = -1.0, 1.0
    base = o.data.shape_keys.key_blocks[0]; M = o.matrix_world; dl = M.inverted().to_3x3() @ V3((0, 0, -RL))
    zs = [(M @ v.co).z for v in base.data]; zt, zb = max(zs), min(zs)
    for i, dd in enumerate(base.data): kb.data[i].co = dd.co + dl * (((zt - zs[i]) / max(zt - zb, 1e-6)) ** 1.5)
    kb.value = 0; kb.keyframe_insert('value', frame=A - 6); kb.keyframe_insert('value', frame=B + 6)
BRAKE = {sd: set() for sd in 'LR'}
for it in range(2):
    for f in range(A, B + 1):
        sc.frame_set(f)
        for sd in 'LR':
            kb = DEW[sd].data.shape_keys.key_blocks['reach']; v0 = kb.value; bpy.context.view_layer.update()
            if it == 0 and hoofgap(sd) > 0.03: continue
            g = dewgap(sd)
            if g > 0.03: continue
            BRAKE[sd].add(f)
            if not (-0.005 <= g <= 0.0): kb.value = max(-1.0, min(1.0, v0 + (g + 0.0025) / RL)); kb.keyframe_insert('value', frame=f)
            elif it == 0: kb.keyframe_insert('value', frame=f)
# e. HARD CHECK: every braking frame, each dewclaw's lowest vertex to the slab must be in [-5, 0] mm
rep = {}
for sd in 'LR':
    G = []
    for f in sorted(BRAKE[sd]):
        sc.frame_set(f); bpy.context.view_layer.update(); G.append((f, dewgap(sd)))
    bad = [(f, g) for f, g in G if not (-0.005 <= g <= 0.0005)]
    rep['H' + sd] = dict(frames=len(G), min_mm=round(min(g for f, g in G) * 1000, 1) if G else None, max_mm=round(max(g for f, g in G) * 1000, 1) if G else None,
                         out_of_range=len(bad), worst=[(round((f - 1) / 60, 2), round(g * 1000, 1)) for f, g in sorted(bad, key=lambda x: -abs(x[1]))[:5]])
    for name, (a_, b_) in (('shot15', (28.16, 30.32)), ('shot16', (30.32, 33.78)), ('shot17', (33.78, 35.22))):
        gg = [g for f, g in G if F(a_) <= f < F(b_)]
        rep['H' + sd][name] = (round(min(gg) * 1000, 1), round(max(gg) * 1000, 1), len(gg)) if gg else None
print('DEWCHECK', json.dumps(rep))
json.dump(rep, open(os.path.join(os.path.dirname(bpy.data.filepath), 'dewclaw_check.json'), 'w'), indent=1)
# f. braking marks from the HL/HR contact: rock-tone grooves that grow, grit, dust; no stray pebble at the lens
for o in [o for o in O if o.name.split('.')[0] in ('scrape', 'groove', 'dust_v3')]: bpy.data.objects.remove(o)
gm = bpy.data.materials.get('groove_v3') or bpy.data.materials.new('groove_v3'); gm.use_nodes = True
for n in gm.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (0.62, 0.42, 0.30, 1); n.inputs['Roughness'].default_value = 1.0
dm = bpy.data.materials.get('dust_v3') or bpy.data.materials.new('dust_v3'); dm.use_nodes = True
for n in dm.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (0.95, 0.88, 0.78, 1)
random.seed(5); grit = [o for o in O if o.name.startswith('grit')]; gi = 0; npts = 0
for sd in 'LR':
    path = []
    for f in range(F(30.25), F(33.0) + 1, 3):
        sc.frame_set(f); bpy.context.view_layer.update(); p = low(DEW[sd])[0]; g = gz(p)
        if g is not None and p.z - g < 0.006: path.append((f, V3((p.x, p.y, g + 0.0015))))
    npts += len(path)
    for i in range(len(path) - 1):
        (f0, a), (f1, b) = path[i], path[i + 1]
        if (b - a).length > 0.15 or (b - a).length < 1e-4: continue
        side = (b - a).cross(V3((0, 0, 1))).normalized() * 0.003
        me = bpy.data.meshes.new('groove'); me.from_pydata([a - side, a + side, b + side, b - side], [], [(0, 1, 2, 3)]); me.materials.append(gm)
        o = bpy.data.objects.new('groove', me); sc.collection.objects.link(o); o['kind'] = 'fx'; o.visible_shadow = False
        for f, v in ((1, True), (f1, False), (F(36.2), True)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        if i % 3 == 0:
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.012); m2 = bpy.data.meshes.new('dust_v3'); bm.to_mesh(m2); bm.free(); m2.materials.append(dm)
            d = bpy.data.objects.new('dust_v3', m2); sc.collection.objects.link(d); d['kind'] = 'fx'; d.visible_shadow = False
            for f, s_ in ((f0 - 1, 0.01), (f0, 0.4), (f0 + 14, 1.5), (f0 + 26, 0.01)):
                d.scale = (s_, s_, s_ * 0.7); d.location = a + V3((-0.03 * max(0, f - f0) / 26, 0, 0.008 + 0.025 * max(0, f - f0) / 26)); d.keyframe_insert('scale', frame=f); d.keyframe_insert('location', frame=f)
        if gi < len(grit) and i % 2 == 0:
            o2 = grit[gi]; gi += 1; vx, vy, vz = random.uniform(-0.5, -0.2), random.uniform(-0.15, 0.15), random.uniform(0.3, 0.6)
            o2.animation_data_clear(); o2.location = (0, -40, -300); o2.keyframe_insert('location', frame=f0 - 1)
            for j in range(0, 40, 2):
                tt = j / 60; o2.location = a + V3((vx * tt, vy * tt, 0.01 + vz * tt - 4.9 * tt * tt)); o2.keyframe_insert('location', frame=f0 + j)
            o2.location = (0, -40, -300); o2.keyframe_insert('location', frame=f0 + 42)
print('BRAKE MARKS', npts)
# g. cameras: HL side-on (28.16-33.3), then the near leg HR for shot 17
ac = cam.animation_data.action; at = tgt.animation_data.action
def ev(a_, f): return V3([c.evaluate(f) for c in a_.fcurves if c.data_path == 'location'][:3])
def cen(o): P = pts(o); return sum(P, V3()) / len(P)
PL = {}; PR = {}
for f in range(A - 40, B + 41): sc.frame_set(f); PL[f] = cen(DEW['L']); PR[f] = cen(DEW['R'])
sc.frame_set(F(31.5)); fw = mum.matrix_world.to_3x3() @ V3((1, 0, 0)); fw.z = 0; fw.normalize(); side = V3((fw.y, -fw.x, 0))
def av(P, f, k=30): return sum((P[j] for j in range(f - k, f + k + 1)), V3()) / (2 * k + 1)
K = {}
for f in range(A, B + 1):
    t = (f - 1) / 60; e = sm((t - 28.16) / 0.3) * sm((35.22 - t) / 0.3); u = sm((t - 33.3) / 0.45)
    pl, pr = av(PL, f), av(PR, f)
    cL, gL = pl + side * 0.6 + fw * 0.06 + V3((0, 0, 0.06)), pl + V3((0, 0, 0.02))
    cR, gR = pr + side * 0.48 + fw * 0.08 + V3((0, 0, 0.05)), pr + V3((0, 0, 0.015))
    K[f] = (ev(ac, f).lerp(cL.lerp(cR, u), e), ev(at, f).lerp(gL.lerp(gR, u), e))
for f, (c, g) in K.items(): cam.location = c; tgt.location = g; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
sc.frame_set(F(33.2)); c0 = cam.matrix_world.translation.copy(); hid = 0
for o in [o for o in O if o.name.split('.')[0] in ('pebble',)]:
    if (o.matrix_world.translation - c0).length < 0.9:
        for f, v in ((F(32.9), True), (F(33.9), False)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        hid += 1
print('PEBBLES hidden', hid)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
