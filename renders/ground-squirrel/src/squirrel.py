"""California ground squirrel built on the sadcats Prairie Dog rig (CC BY): slimmer body, new long bushy tail
with its own bone chain, painted coat zones (mottled back, silver shoulder shawl, pale belly, white eye ring),
Lockopia toon (3 bands) + Line Art ready."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
import toon2
import os as _os
ASSETS = _os.environ.get('GS_ASSETS', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'assets'))
FBX = _os.path.join(ASSETS, 'pd', 'source', 'prairie dog export.fbx')
TAIL_GROUPS = ('DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003')
SPINE = ['DEF-spine.004', 'DEF-spine.005', 'DEF-spine.006', 'DEF-spine.007', 'DEF-spine.008', 'DEF-spine.009', 'DEF-spine.010', 'DEF-spine.011']
C = dict(  # linear-ish colours (Standard view transform: these are close to sRGB/2.2)
    back=(0.27, 0.22, 0.18), back2=(0.47, 0.40, 0.33), fleck=(0.86, 0.84, 0.80), belly=(0.80, 0.74, 0.64),
    shawl=(0.64, 0.63, 0.60), dark=(0.24, 0.19, 0.15), head=(0.50, 0.42, 0.34), cheek=(0.76, 0.70, 0.60),
    ring=(0.93, 0.92, 0.88), feet=(0.74, 0.68, 0.58), nose=(0.30, 0.22, 0.20), claw=(0.18, 0.15, 0.13),
    tail=(0.44, 0.38, 0.32), tailedge=(0.82, 0.80, 0.76))
C = {k: tuple(c ** 2.2 for c in v) for k, v in C.items()}   # palette is written in display (sRGB) values
ACT = 'prairie dog rig|prairie dog rig|'

def _act(name): return bpy.data.actions[ACT + name]

def load(name='sq', col=None, pose='base'):
    before = set(bpy.data.objects); acts_before = set(bpy.data.actions); me_before = set(bpy.data.meshes); im_before = set(bpy.data.images); mat_before = set(bpy.data.materials)
    bpy.ops.import_scene.fbx(filepath=FBX)
    # keep memory flat when many squirrels are loaded: reuse the first import's actions
    if any(a.name.startswith(ACT) for a in acts_before):
        for a in [a for a in bpy.data.actions if a not in acts_before]:
            for o in bpy.data.objects:
                if o.animation_data and o.animation_data.action == a: o.animation_data.action = None
            bpy.data.actions.remove(a)
    new = [o for o in bpy.data.objects if o not in before]
    col = col or bpy.context.scene.collection
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    arm = [o for o in new if o.type == 'ARMATURE'][0]; arm.name = name + '_arm'
    for a in bpy.data.actions:   # the clips also key the object transform: drop it so we can place/scale the rig
        for f in [f for f in a.fcurves if f.data_path in ('location', 'rotation_euler', 'rotation_quaternion', 'scale')]: a.fcurves.remove(f)
    for o in list(new):
        if 'short_hair' in o.name or o.name.startswith('Plane'): bpy.data.objects.remove(o, do_unlink=True)
    for m in [m for m in bpy.data.meshes if m not in me_before and m.users == 0]: bpy.data.meshes.remove(m)
    for im in [i for i in bpy.data.images if i not in im_before]: bpy.data.images.remove(im)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    body = [o for o in meshes if 'RETOPO' in o.name][0]; body.name = name + '_body'
    eyes = [o for o in meshes if o.name.startswith('eyes')][0]; eyes.name = name + '_eyes'
    claws = [o for o in meshes if o.name.startswith('claws')][0]; claws.name = name + '_claws'
    teeth = [o for o in meshes if o.name.startswith('rabbit')][0]; teeth.name = name + '_teeth'
    ad = arm.animation_data or arm.animation_data_create(); ad.action = _act('base')   # coat zones + eye shine are measured on the standing pose
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    sq = dict(name=name, arm=arm, body=body, eyes=eyes, claws=claws, teeth=teeth, col=col)
    _paint(sq); _slim(sq); _ears(sq); _cut_tail(sq); _tail(sq); _materials(sq); _eye_shine(sq)
    ad.action = _act(pose)
    for o in (body,):
        o.modifiers.new('sub', 'SUBSURF').levels = 1; o.modifiers['sub'].render_levels = 1
        for p in o.data.polygons: p.use_smooth = True
    return sq

def _posed_coords(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear(); return pts

def _bone_pts(arm):
    return [arm.matrix_world @ arm.pose.bones[b].head for b in SPINE] + [arm.matrix_world @ arm.pose.bones[SPINE[-1]].tail]

def _nearest_on_poly(p, poly):
    best = None
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]; ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
        d = (p - q).length
        if best is None or d < best[0]: best = (d, q, i + t)
    return best

def _weights(o):
    names = {g.index: g.name for g in o.vertex_groups}
    W = []
    for v in o.data.vertices: W.append({names[g.group]: g.weight for g in v.groups})
    return W

def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def _paint(sq):
    """per-vertex zone masks from the 'base' standing pose; the shader thresholds each at 0.5 so the colour
    zones have crisp painted borders (Lockopia flat colour)"""
    body, arm, eyes = sq['body'], sq['arm'], sq['eyes']
    P = _posed_coords(body); W = _weights(body); poly = _bone_pts(arm)
    E = _posed_coords(eyes); eL = [p for p in E if p.x > 0]; eR = [p for p in E if p.x <= 0]
    eyec = [sum(e, Vector()) / len(e) for e in (eL, eR)]
    erad = max((p - eyec[0]).length for p in eL)
    sq['eye_centres'] = eyec; sq['eye_r'] = erad
    snout = arm.matrix_world @ arm.pose.bones['DEF-spine.011'].tail
    M = {k: [] for k in ('m_belly', 'm_shawl', 'm_tri', 'm_head', 'm_cheek', 'm_ring', 'm_nose', 'm_feet', 'fleckmask')}
    for i, p in enumerate(P):
        w = W[i]; d, q, s = _nearest_on_poly(p, poly); off = p - q
        up = off.z / max(off.length, 1e-6); side = abs(off.x) / max(off.length, 1e-6)
        legw = min(1, sum(v for k, v in w.items() if any(t in k for t in ('thigh', 'shin', 'foot', 'toe', 'f_'))))
        lower = min(1, sum(v for k, v in w.items() if any(t in k for t in ('shin', 'foot', 'toe', 'f_'))))
        headw = min(1, w.get('head', 0) + w.get('DEF-spine.011', 0) + w.get('DEF-spine.010', 0) + w.get('jaw', 0))
        y = p.y
        belly = 1 - _smooth(-0.86, -0.62, up)
        shoulder = (1 - _smooth(0.30, 0.42, abs(y + 0.22 - 0.3 * max(0, 0.45 - up))))
        shawl = shoulder * _smooth(-0.15, 0.0, up) * (1 - _smooth(0.62, 0.74, up)) * (1 - headw * 0.6)
        tri = (1 - _smooth(0.16, 0.34, abs(y + 0.14))) * _smooth(0.64, 0.76, up) * (1 - headw)
        cheek = headw * (1 - _smooth(-0.15, 0.35, up))
        ring = 0
        for e in eyec:
            r = (p - e).length / erad; ring = max(ring, _smooth(0.96, 1.02, r) * (1 - _smooth(1.2, 1.28, r)))
        nose = 1 - _smooth(0.03, 0.055, (p - snout).length)
        M['m_belly'].append(belly); M['m_shawl'].append(shawl); M['m_tri'].append(tri); M['m_head'].append(headw)
        M['m_cheek'].append(cheek); M['m_ring'].append(ring); M['m_nose'].append(nose); M['m_feet'].append(lower)
        M['fleckmask'].append((1 - belly) * (1 - headw * 0.92) * (1 - legw * 0.7) * (1 - shawl * 0.3))
    for k, vals in M.items():
        a = body.data.attributes.new(k, 'FLOAT', 'POINT')
        for i, v in enumerate(vals): a.data[i].value = v

def _slim(sq):
    """ground squirrels are leaner than prairie dogs: narrow the trunk sideways (shape key on the rest mesh)"""
    body = sq['body']; W = _weights(body)
    if body.data.shape_keys is None: body.shape_key_add(name='Basis')
    k = body.shape_key_add(name='slim', from_mix=False)
    for i, v in enumerate(body.data.vertices):
        t = sum(W[i].get(g, 0) for g in ('DEF-spine.004', 'DEF-spine.005', 'DEF-spine.006', 'DEF-spine.007', 'DEF-pelvis.L', 'DEF-pelvis.R', 'DEF-breast.L', 'DEF-breast.R', 'DEF-spine.008'))
        t = min(1.0, t)
        k.data[i].co.x = v.co.x * (1 - 0.20 * t)
    k.value = 1.0

def _ears(sq, grow=1.8, R=0.075):
    """find each ear as the head vertices furthest up-and-out, scale them about the ear base (shape key 'ears')"""
    body = sq['body']; W = _weights(body); P = _posed_coords(body)
    hv = [i for i in range(len(P)) if W[i].get('head', 0) > 0.6]
    k = body.data.shape_keys.key_blocks['slim'] if body.data.shape_keys else None
    ek = body.shape_key_add(name='ears', from_mix=False)
    for side in (1, -1):
        ec = sq['eye_centres'][0]
        cand = [i for i in hv if P[i].x * side > 0 and P[i].y > ec.y + 0.07 and P[i].z > ec.z]
        tip = max(cand, key=lambda i: P[i].z + abs(P[i].x) * 0.6)
        T = body.data.vertices[tip].co.copy()
        near = [i for i in cand if (body.data.vertices[i].co - T).length < R]
        if not near: continue
        base = sum((body.data.vertices[i].co for i in near), Vector()) / len(near)
        for i in near:
            v = body.data.vertices[i].co; dd = (v - T).length / R
            f = 1 + (grow - 1) * (1 - dd) ** 0.7
            ek.data[i].co = base + (v - base) * f
    ek.value = 1.0

def _cut_tail(sq):
    body = sq['body']; W = _weights(body)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    kill = [bm.verts[i] for i in range(len(W)) if sum(W[i].get(g, 0) for g in TAIL_GROUPS) > 0.55]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(body.data); bm.free()

def _tail(sq, n=6, length=1.05, rad=0.15):
    """bushy tail with its own 6-bone chain parented to the rump bone. Rest: straight back and slightly down
    (pose it with tail_pose()). Silhouette has fur tufts; colour = brown core + frosted pale edge."""
    arm = sq['arm']; base_bone = arm.pose.bones['DEF-spine.004']
    base = arm.matrix_world @ base_bone.head
    tail_arm_d = bpy.data.armatures.new(sq['name'] + '_tailrig'); ta = bpy.data.objects.new(sq['name'] + '_tailrig', tail_arm_d)
    sq['col'].objects.link(ta)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ta; ta.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    seg = length / n; prev = None; bones = []
    d0 = Vector((0, 1, -0.15)).normalized()
    for i in range(n):
        b = tail_arm_d.edit_bones.new('t%d' % i); b.head = base + d0 * (seg * i - 0.05); b.tail = base + d0 * (seg * (i + 1) - 0.05)
        if prev: b.parent = prev; b.use_connect = True
        prev = b; bones.append(b.name)
    bpy.ops.object.mode_set(mode='OBJECT'); base_bone = arm.pose.bones['DEF-spine.004']
    # parent the tail rig to the rump bone so it follows the body
    ta.parent = arm; ta.parent_type = 'BONE'; ta.parent_bone = base_bone.name
    ta.matrix_basis = Matrix.Identity(4)
    ta.matrix_parent_inverse = (arm.matrix_world @ base_bone.matrix @ Matrix.Translation((0, base_bone.length, 0))).inverted()
    # mesh: lofted rings with tufted radius, flattened a little sideways
    rnd = random.Random(11); bm = bmesh.new(); rings = []; R = 22; N = 46
    for j in range(N + 1):
        t = j / N; s = -0.14 + (length + 0.14) * t
        prof = (0.55 + 0.45 * math.sin(min(1, t * 1.6) * math.pi / 2)) * (1 - _smooth(0.7, 1.0, t) ** 1.5 * 0.95)
        ring = []
        for k in range(R):
            a = k / R * 2 * math.pi
            tuft = 1 + 0.32 * (rnd.random() if (k * 7 + j * 3) % 4 == 0 else 0.25 * rnd.random())
            r = rad * prof * tuft
            x = math.cos(a) * r * 0.82; z = math.sin(a) * r
            pos = base + d0 * s + Vector((x, 0, z))
            ring.append(bm.verts.new(pos))
        rings.append(ring)
    for j in range(N):
        for k in range(R):
            bm.faces.new((rings[j][k], rings[j][(k + 1) % R], rings[j + 1][(k + 1) % R], rings[j + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new(sq['name'] + '_tail'); bm.to_mesh(me); bm.free()
    to = bpy.data.objects.new(sq['name'] + '_tail', me); sq['col'].objects.link(to)
    for p in me.polygons: p.use_smooth = True
    # weights: linear blend between neighbouring bones along the tail; colour: core vs frosted edge
    groups = [to.vertex_groups.new(name=b) for b in bones]
    vals = []
    for v in me.vertices:
        s = (v.co - base).dot(d0) + 0.05; u = max(0, min(n - 1e-3, s / seg - 0.5))
        i0 = int(u); fr = u - i0
        groups[i0].add([v.index], 1 - fr, 'REPLACE')
        if i0 + 1 < n: groups[i0 + 1].add([v.index], fr, 'REPLACE')
        rv = (v.co - base) - d0 * (v.co - base).dot(d0); t = s / length
        prof = (0.55 + 0.45 * math.sin(min(1, max(0, t) * 1.6) * math.pi / 2)) * (1 - _smooth(0.7, 1.0, t) ** 1.5 * 0.95)
        rr = rv.length / max(1e-4, rad * prof)
        edge = _smooth(0.9, 1.08, rr)
        c = Vector(C['tail']).lerp(Vector(C['tailedge']), edge * _smooth(0.08, 0.25, t))
        vals.append((_smooth(0.93, 0.99, t), 1.0))
    a = me.attributes.new('m_edge', 'FLOAT', 'POINT')
    for i, (cc, ff) in enumerate(vals): a.data[i].value = cc
    fmask = me.attributes.new('fleckmask', 'FLOAT', 'POINT')
    for i, (cc, ff) in enumerate(vals): fmask.data[i].value = ff
    to.parent = ta; m = to.modifiers.new('arm', 'ARMATURE'); m.object = ta
    sm_ = to.modifiers.new('sub', 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 1
    sq['tail'] = to; sq['tailrig'] = ta; sq['tailbones'] = bones

def tail_pose(sq, curl_up=0.0, wave=0.0, droop=0.0, flare=1.0):
    """curl_up: radians per bone lifting the tail (positive = up, flag pose); wave: side sway; flare: thickness (tail flag puffs it)"""
    ta = sq['tailrig']
    for i, b in enumerate(sq['tailbones']):
        pb = ta.pose.bones[b]; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (curl_up * (1.0 if i else 1.6) - droop, 0, wave * math.sin(i * 0.9))
        pb.scale = (flare, 1, flare)

def _coat_mat(name, fleck_scale=55.0, tail=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    def rgb(c):
        r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*c, 1); return r.outputs[0]
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    def thr(sock, t=0.5):
        g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = t; L.new(sock, g.inputs[0]); return g.outputs[0]
    def mix(fac, a, b):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(fac, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    def mul(a, b):
        x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; L.new(a, x.inputs[0]); L.new(b, x.inputs[1]); return x.outputs[0]
    tc = N.new('ShaderNodeTexCoord')
    if tail:
        col = mix(thr(attr('m_edge')), rgb(C['tail']), rgb(C['tailedge']))
    else:
        col = rgb(C['back2'])
        col = mix(thr(attr('m_belly')), col, rgb(C['belly']))
        col = mix(thr(attr('m_shawl'), 0.45), col, rgb(C['shawl']))
        col = mix(thr(attr('m_tri'), 0.45), col, rgb(C['dark']))
        col = mix(thr(attr('m_head')), col, rgb(C['head']))
        col = mix(thr(mul(attr('m_cheek'), attr('m_head')), 0.3), col, rgb(C['cheek']))
        col = mix(thr(attr('m_feet')), col, rgb(C['feet']))
        col = mix(thr(attr('m_ring'), 0.45), col, rgb(C['ring']))
        col = mix(thr(attr('m_nose')), col, rgb(C['nose']))
    # white flecks + dark mottles on the back (ID mark of the species)
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = fleck_scale; L.new(tc.outputs['Generated'], vor.inputs['Vector'])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.2; L.new(vor.outputs['Distance'], lt.inputs[0])
    col = mix(thr(mul(lt.outputs[0], attr('fleckmask')), 0.35), col, rgb(C['fleck']))
    v2 = N.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = fleck_scale * 0.42; L.new(tc.outputs['Generated'], v2.inputs['Vector'])
    l2 = N.new('ShaderNodeMath'); l2.operation = 'LESS_THAN'; l2.inputs[1].default_value = 0.22; L.new(v2.outputs['Distance'], l2.inputs[0])
    col = mix(thr(mul(l2.outputs[0], attr('fleckmask')), 0.45), col, rgb(C['back']))
    pr = N.new('ShaderNodeBsdfPrincipled'); L.new(col, pr.inputs['Base Color'])
    out = N.new('ShaderNodeOutputMaterial'); L.new(pr.outputs[0], out.inputs[0])
    return m

def _flat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); return m

TOON = dict(shadow_tint=(0.56, 0.54, 0.64), mid=0.9, light=1.12, cuts=(0.3, 0.62), sat=1.05, val=1.0, hue=0.5)

def _materials(sq):
    cm = _coat_mat(sq['name'] + '_coat'); tm2 = _coat_mat(sq['name'] + '_tailcoat', tail=True)
    sq['body'].data.materials.clear(); sq['body'].data.materials.append(cm)
    sq['tail'].data.materials.clear(); sq['tail'].data.materials.append(tm2); toon2.toonify(tm2, **TOON)
    tm = _flat(sq['name'] + '_teeth', (0.55, 0.35, 0.08)); sq['teeth'].data.materials.clear(); sq['teeth'].data.materials.append(tm)
    clm = _flat(sq['name'] + '_claws', C['claw']); sq['claws'].data.materials.clear(); sq['claws'].data.materials.append(clm)
    toon2.toonify(cm, **TOON); toon2.toonify(tm, **TOON); toon2.toonify(clm, **TOON)
    # eyes: glossy black with no bands
    em = bpy.data.materials.new(sq['name'] + '_eye'); em.use_nodes = True; N = em.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (0.012, 0.01, 0.01, 1); o = N.new('ShaderNodeOutputMaterial'); em.node_tree.links.new(e.outputs[0], o.inputs[0])
    sq['eyes'].data.materials.clear(); sq['eyes'].data.materials.append(em)

def _eye_shine(sq):
    """small white catch-light on each eye (parented to the head bone)"""
    arm = sq['arm']; hb = arm.pose.bones['head']
    m = bpy.data.materials.new(sq['name'] + '_shine'); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    sq['shines'] = []
    for c in sq['eye_centres']:
        side = 1 if c.x > 0 else -1
        me = bpy.data.meshes.new('shine'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=sq['eye_r'] * 0.22); bm.to_mesh(me); bm.free()
        me.materials.append(m)
        s = bpy.data.objects.new(sq['name'] + '_shine', me); sq['col'].objects.link(s)
        s.location = c + Vector((side * sq['eye_r'] * 0.78, -sq['eye_r'] * 0.35, sq['eye_r'] * 0.38))
        mw = s.matrix_world.copy(); s.parent = arm; s.parent_type = 'BONE'; s.parent_bone = 'DEF-spine.011'
        bpy.context.view_layer.update(); s.matrix_world = Matrix.Translation(c + Vector((side * sq['eye_r'] * 0.78, -sq['eye_r'] * 0.35, sq['eye_r'] * 0.38)))
        sq['shines'].append(s)

def objects(sq):
    return [sq['body'], sq['eyes'], sq['claws'], sq['teeth'], sq['tail']] + sq.get('shines', [])

def set_pose(sq, pose):
    sq['arm'].animation_data.action = _act(pose)
