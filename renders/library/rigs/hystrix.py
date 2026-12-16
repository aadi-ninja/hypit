# PORCUPINE rig (Cape crested porcupine, Hystrix africaeaustralis), added for "porcupine vs leopard" (2026-12-02).
#   build(name='porcupine', col=None, scale=1.0, seed=3, **rodent_params) -> armature object
# Body: the rodent base rig with the 'porcupine' preset (stocky, short legs, small blunt head, orange incisors, stub tail).
# On top, three skinned meshes that follow the spine (weights copied from the body vertex each one grows from):
#   <name>_quills : ~380 long quills over the back, sides and rump, banded black and white (two materials, no smear)
#   <name>_crest  : long thin pale bristles along the head, neck and shoulders (the crest)
#   <name>_rattle : a cluster of short, white, open-ended hollow quills on the tail (the rattle)
# Each has ONE shape key 'q_raise' (0 = lying back, 1 = fully raised: quills stand up and fan out, she looks about twice
# as big). rigbase.set_expression() skips 'q_' keys, so moods and quills are keyed separately: set_quills(rig, k, frame).
# Real-animal notes (checked 2026-12-02, Animal Diversity Web / Wikipedia Cape porcupine): quills are modified hairs,
# the longest about 50 cm, mostly white with black bands; thicker shorter spines are black with white bands; the crest is
# long coarse pale bristles from the head to the shoulders; the tail carries hollow white rattle quills; dark coarse hair
# on the face, legs and belly; small eyes and ears; NO barbs on the quills (that is the North American porcupine).
import bpy, bmesh, math, random, json
from mathutils import Vector
from common import toon, srgb
import rodent
from rigbase import whisker_mesh

QW, QK, QC = '#f4efe2', '#211d1b', '#e9e4d6'        # quill white, quill black, crest pale

def _frame(d):
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized(); return a, b

def _spike(bm, root, d, L, r, bands, sides=5, tipr=0.0, open_=False):
    """tapered quill as stacked rings; bands = [(t_end, mat_index)]; returns (verts, faces_with_mat)"""
    a, b = _frame(d); rings = []; ts = [0.0]; mis = []
    for (t1, mi) in bands:                             # r3 (aadi: quills looked low poly): extra rings inside each band, smooth curved taper
        t0 = ts[-1]; n = max(1, int(math.ceil((t1 - t0) / 0.08)))
        for i in range(1, n + 1): ts.append(t0 + (t1 - t0) * i / n); mis.append(mi)
    for t in ts:
        rr = tipr * t + (r - tipr) * (1 - t) ** (0.6 if not open_ else 1.0)
        rings.append([bm.verts.new(root + d * (L * t) + (a * math.cos(2 * math.pi * j / sides) + b * math.sin(2 * math.pi * j / sides)) * rr) for j in range(sides)])
    out = []
    for k in range(len(rings) - 1):
        mi = mis[k]
        for j in range(sides):
            f = bm.faces.new((rings[k][j], rings[k][(j + 1) % sides], rings[k + 1][(j + 1) % sides], rings[k + 1][j])); f.material_index = mi
    if open_:                                          # hollow rattle quill: an open-ended tube with a dark mouth inside
        inner = [bm.verts.new(root + d * (L * 0.85) + (rings[-1][j].co - (root + d * L)) * 0.6) for j in range(sides)]
        for j in range(sides):
            f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], inner[(j + 1) % sides], inner[j])); f.material_index = 1
        return [v for rg in rings for v in rg] + inner
    tip = bm.verts.new(root + d * (L * 1.06))
    for j in range(sides):
        f = bm.faces.new((rings[-1][j], rings[-1][(j + 1) % sides], tip)); f.material_index = bands[-1][1]
    return [v for rg in rings for v in rg] + [tip]

def _skinned(name, rig, body, items, mats, ink):
    """items: [(root_vertex_index, rest_dirs, raised_dirs, length, raised_length, radius, bands, sides)] -> mesh with q_raise key"""
    bm = bmesh.new(); owners = []; raised = []
    for it in items:
        (vi, d0, d1, L0, L1, r, bands, sides), op = it[:8], (it[8] if len(it) > 8 else False)
        root = body.data.vertices[vi].co.copy() - body.data.vertices[vi].normal * r * 1.5     # root sunk a little into the body
        vs = _spike(bm, root, d0, L0, r, bands, sides, tipr=(r * 0.9 if op else 0.0), open_=op)
        owners += [vi] * len(vs)
        bm2 = bmesh.new(); vs2 = _spike(bm2, root, d1, L1, r, bands, sides, tipr=(r * 0.9 if op else 0.0), open_=op); raised += [v.co.copy() for v in vs2]; bm2.free()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); body.users_collection[0].objects.link(ob)
    ob.parent = rig; ob.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    # skin: copy the body weights of the vertex each quill grows from
    vg = {g.index: g.name for g in body.vertex_groups}; groups = {}
    for i, vi in enumerate(owners):
        for ge in body.data.vertices[vi].groups:
            gn = vg[ge.group]
            if gn not in groups: groups[gn] = ob.vertex_groups.new(name=gn)
            groups[gn].add([i], ge.weight, 'REPLACE')
    ob.shape_key_add(name='Basis'); sk = ob.shape_key_add(name='q_raise', from_mix=False)
    for v, p in zip(sk.data, raised): v.co = p
    am = ob.modifiers.new('arm', 'ARMATURE'); am.object = rig
    if ink:                                            # fixed thin ink (named 'qink', so key_outlines doesn't fatten it)
        from lib3 import ink_mat
        ob.data.materials.append(ink_mat())
        s = ob.modifiers.new('qink', 'SOLIDIFY'); s.thickness = ink; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
        s.material_offset = len(ob.data.materials) - 1
    ob['kind'] = 'char'
    return ob

def build(name='porcupine', col=None, scale=1.0, seed=3, n_quills=700, **params):
    rnd = random.Random(seed)
    ao = rodent.build('porcupine', name=name, col=col, scale=scale, **params)
    body = next(o for o in ao.children if o.name.startswith(name + '_body'))
    meta = json.loads(ao['rigmeta']); P = dict(rodent.PRESETS['porcupine']); P.update(params)
    L, G, LG, HS = P['length'], P['girth'], P['legs'], P['head']
    hz = P.get('hz') or 0.19 * (0.6 + 0.4 * LG); neck_x = 0.20 * L; head_x = neck_x + (0.31 - 0.20) * HS
    V = body.data.vertices
    W, K = toon('quillW', QW), toon('quillK', QK)
    # ---- quills: back, sides and rump (behind the shoulders, above mid-flank) ----
    cand = [v for v in V if v.co.x < 0.10 * L and v.co.z > hz - 0.035 and v.normal.z > -0.15 and v.co.x > -0.36 * L]
    rnd.shuffle(cand); picked = []
    for v in cand:
        if all((v.co - V[q].co).length > 0.015 for q in picked): picked.append(v.index)
        if len(picked) >= n_quills: break
    items = []
    for vi in picked:
        v = V[vi]; n = v.normal.copy(); back = Vector((-1, 0, 0))
        mid = max(0.0, 1 - abs(v.co.x + 0.12 * L) / (0.26 * L))                 # longest over the mid-back and rump
        top = max(0.0, min(1.0, (v.co.z - (hz - 0.03)) / 0.14))
        L0 = (0.16 + 0.24 * mid * (0.5 + 0.5 * top)) * rnd.uniform(0.8, 1.1)       # long: the photos show quills nearly as long as the body is tall
        d0 = (back * 1.0 + n * 0.32 + Vector((0, 0, 0.12))).normalized()       # lying back along the body
        fan = Vector((rnd.uniform(-0.25, 0.1), 0, 0))
        d1 = (n * 1.0 + Vector((-0.30, 0, 0.35)) + fan).normalized()            # raised: standing out from the body, fanned
        thick = rnd.random() < 0.3                                              # short thick spines: black with white bands
        if thick:
            L0 *= 0.7; r = 0.0055
            bands = [(0.18, 1), (0.42, 0), (0.62, 1), (0.82, 0), (1.0, 1)]
        else:
            r = 0.0034
            bands = [(0.12, 1), (0.42, 0), (0.52, 1), (0.66, 0), (0.74, 1), (1.0, 0)]     # long quills: mostly white with black bands
        items.append((vi, d0, d1, L0, L0 * 1.12, r, bands, 8))
    q = _skinned(name + '_quills', ao, body, items, [W, K], 0.0011)
    # ---- crest: long pale bristles from the top of the head over the neck to the shoulders ----
    cand = [v for v in V if 0.02 * L < v.co.x < head_x + 0.045 and v.normal.z > 0.4 and abs(v.co.y) < 0.07 * G]      # from the forehead (r2)
    rnd.shuffle(cand); picked = []
    for v in cand:
        if all((v.co - V[q_].co).length > 0.01 for q_ in picked): picked.append(v.index)
        if len(picked) >= 140: break
    items = []
    for vi in picked:
        v = V[vi]; n = v.normal.copy(); u = (v.co.x - 0.02 * L) / (head_x - 0.02 * L)      # 0 shoulders .. 1 head top
        L0 = (0.17 + 0.13 * (1 - abs(u - 0.45) * 1.6)) * rnd.uniform(0.85, 1.1)   # the crest: long coarse pale bristles
        d0 = (Vector((-1, 0, 0.35)) + n * 0.7).normalized()          # semi-erect mane even at rest (r1: crest invisible with quills down)
        d1 = (n + Vector((-0.15, v.co.y * 4, 0.6))).normalized()
        items.append((vi, d0, d1, L0, L0 * 1.3, 0.003, [(0.25, 1), (1.0, 0)], 6))
    c = _skinned(name + '_crest', ao, body, items, [toon('crestW', QC), K], 0.0009)
    # ---- rattle: hollow white quills on the stubby tail ----
    tv = [v for v in V if v.co.x < -0.30 * L - 0.02 and v.co.z > 0.04]
    rnd.shuffle(tv); items = []
    for v in tv[:40]:
        n = v.normal.copy(); d0 = (Vector((-1, 0, 0.35)) + n * 0.5).normalized(); d1 = (Vector((-0.6, 0, 1.0)) + n * 0.7).normalized()
        items.append((v.index, d0, d1, 0.065 * rnd.uniform(0.85, 1.15), 0.075, 0.007, [(0.15, 1), (1.0, 0)], 12, True))   # open tubes
    t = _skinned(name + '_rattle', ao, body, items, [toon('rattleW', '#fbf8f0'), K], 0.0012)
    # whiskers (long, dark), parented to the head
    for s_ in (-1, 1):
        wpt = (head_x + 0.06 * P['snout'], s_ * 0.05, hz - 0.012)   # r3: on the cheek pads (was on the nose tip: read as a stray strand)
        w = whisker_mesh(name + '_whisk', wpt, s_, 0.09, color='#2a2422', col=body.users_collection[0])
        bpy.context.view_layer.update(); w.matrix_world = ao.matrix_world.copy(); bpy.context.view_layer.update()
        mw = w.matrix_world.copy(); w.parent = ao; w.parent_type = 'BONE'; w.parent_bone = 'head'; w.matrix_world = mw
        w['kind'] = 'char'
    # claws: three pale horn claws on each foot (r2: toeless paddle feet), parented to the foot bones
    from mathutils import Matrix
    CL = toon('claw', '#cdbfa8'); bpy.context.view_layer.update()
    for s_, sd in ((1, 'L'), (-1, 'R')):
        for bone, (fx, fy, fz) in (('fh' + sd, (0.225 * L + 0.034, s_ * 0.095 * G, 0.012)), ('hf' + sd, (0.0 * L + 0.068, s_ * 0.15 * G, 0.008))):
            for k in (-1, 0, 1):
                from common import prim, outline as _ol
                cl = prim('cone', name + '_claw', (0, 0, 0), (0.0045, 0.0045, 0.011), CL, rot=(0, math.radians(110), 0), vertices=6, col=body.users_collection[0])
                _ol(cl, 0.0012)
                cl.matrix_world = ao.matrix_world @ Matrix.Translation((fx, fy + k * 0.011, fz)) @ Matrix.Rotation(math.radians(110), 4, 'Y') @ Matrix.Diagonal((0.0045, 0.0045, 0.011, 1.0))   # keep the claw's size
                bpy.context.view_layer.update(); mw = cl.matrix_world.copy(); cl.parent = ao; cl.parent_type = 'BONE'; cl.parent_bone = bone; cl.matrix_world = mw
                cl['kind'] = 'char'
    meta['quills'] = [q.name, c.name, t.name]; meta['family'] = 'rodent'; meta['preset'] = 'porcupine'
    ao['rigmeta'] = json.dumps(meta)
    return ao

def set_quills(rig, k, frame=None, crest=None, rattle=None):
    """raise the quills (0 lying back .. 1 fully raised); crest/rattle default to the same value"""
    vals = {'_quills': k, '_crest': k if crest is None else crest, '_rattle': k if rattle is None else rattle}
    for o in rig.children:
        for suf, val in vals.items():
            if o.name.endswith(suf) or o.name.rsplit('.', 1)[0].endswith(suf):
                kb = o.data.shape_keys.key_blocks['q_raise']; kb.value = val
                if frame is not None: kb.keyframe_insert('value', frame=frame)
