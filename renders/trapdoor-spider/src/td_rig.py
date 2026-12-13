# Trapdoor spider animatic rigs: the look-v1 characters (tdchars) split into simple FK rigs that can walk, dig, grip and fly.
#  spider_rig(): body mesh (carapace + new round abdomen) + 8 legs, each split at the knee into femur / tibia on pivot empties.
#  wasp_rig():   look-v1 wasp body + 6 two-segment spiny legs on pivots + 4 wing halves on pivots (fold / flap) + 2 antennae.
#  Pose every frame with pose_spider() / pose_wasp(). Scale: 1 unit = 10 cm. Root: front +y, feet at z 0.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tdchars, common
from tdchars import gloss_toon, _import, _join, _tube, _seg_path, WASP, KEEP_W
from lib3 import outline, srgb, toon
M = tdchars.M

def _sc(): return bpy.context.scene.collection
def _empty(name, parent=None, basis=None):
    e = bpy.data.objects.new(name, None); _sc().objects.link(e); e.parent = parent
    if basis is not None: e.matrix_basis = basis
    return e
def _align(dir_h):
    """pivot frame: local Y = leg direction (horizontal), Z = up, X = Y x Z (lift axis)"""
    y = Vector((dir_h.x, dir_h.y, 0)).normalized(); z = Vector((0, 0, 1)); x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed().to_4x4()
def _to_local(o, Mw, parent=None):
    """move mesh data into the pivot's space and parent it there (child basis = identity)"""
    o.data.transform(Mw.inverted())
    if parent is not None: o.parent = parent
    o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Identity(4)

def _split(o, co, no):
    """split mesh o by plane -> (near part kept in o, far part new object)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    far = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - co).dot(no) > 0], context='FACES')
    bmesh.ops.delete(far, geom=[f for f in far.faces if (f.calc_center_median() - co).dot(no) <= 0], context='FACES')
    bm.to_mesh(o.data); bm.free()
    me = bpy.data.meshes.new(o.name + '_far'); far.to_mesh(me); far.free()
    for m in o.data.materials: me.materials.append(m)
    o2 = bpy.data.objects.new(o.name + '_far', me); _sc().objects.link(o2); return o2

# ------------------------------------------------------------------ spider
def spider_rig(name='SP', length=0.30, ink=0.0035, palette=None, baby=False):
    P = dict(tdchars.SPIDER); P.update(palette or {})
    objs = _import(os.path.join(M, 'spider.glb'))
    o = objs[0]; bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    parts = [x for x in bpy.data.objects if x.type == 'MESH' and (x == o or x.name.startswith(o.name))]
    big = max(parts, key=lambda x: len(x.data.vertices))
    body_parts, legs = [], []
    for x in parts:
        ys = [v.co.y for v in x.data.vertices]
        if x is not big and max(ys) < -6.0: bpy.data.objects.remove(x); continue
        if len(x.data.vertices) == 495: legs.append(x)
        else: body_parts.append(x)
    bm = bmesh.new(); bm.from_mesh(big.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -6.0], context='VERTS'); bm.to_mesh(big.data); bm.free()
    sfx = '_b' if baby else ''
    body = gloss_toon('sp_body' + sfx, P['body'], hi=P['hi'], hi_k=0.45, cut=0.82, rim='#8aa6c8')
    eye = gloss_toon('sp_eye', P['eye'], hi='#ffffff', hi_k=0.9, cut=0.3)
    for x in body_parts + legs:
        x.data.materials.clear()
        small_eye = len(x.data.vertices) > 1000 and max(v.co.x for v in x.data.vertices) - min(v.co.x for v in x.data.vertices) < 1.5
        x.data.materials.append(eye if small_eye else body)
        for p in x.data.polygons: p.use_smooth = True
    abd = common.prim('uv_sphere', 'abd', (0, -21.5, 27.0), (14.5, 18.0, 13.0), gloss_toon('sp_abd' + sfx, P['abd'], hi='#c89a7c', hi_k=0.05, cut=0.95, rim='#8aa6c8'),
                      rot=(math.radians(-12), 0, 0), segments=48, ring_count=24)
    abd.data.transform(abd.matrix_basis); abd.matrix_basis = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(abd.data)
    for v in bm.verts:
        if v.co.z < 25: v.co.z = 25 + (v.co.z - 25) * 0.8
        if v.co.y < -28: v.co.z += (v.co.y + 28) * -0.08
    bm.to_mesh(abd.data); bm.free()
    allm = body_parts + legs + [abd]
    lo = min(v.co.z for x in allm for v in x.data.vertices); s = length / 88.0
    T = Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -lo))
    for x in allm: x.data.transform(T)
    root = _empty(name)
    # abdomen on its own pivot (pulses when starving / pumping silk)
    apiv = _empty(name + '_pabd', root, Matrix.Translation(Vector((0, -6.0, 26.0 - lo)) * s))
    _to_local(abd, apiv.matrix_world, apiv); abd.name = name + '_abd'
    bodym = _join(body_parts, name + '_body'); bodym.parent = root
    for m in (bodym, abd): outline(m, ink); m['own_ink'] = 1
    legd = []
    for lg in legs:
        vs = [v.co.copy() for v in lg.data.vertices]
        hip = min(vs, key=lambda c: abs(c.x)); tip = max(vs, key=lambda c: (c - hip).length)
        dirh = Vector((tip.x - hip.x, tip.y - hip.y, 0)).normalized()
        knee = max(vs, key=lambda c: c.z)
        sk = (knee - hip).dot(dirh)
        A = _align(dirh)
        hp = _empty(name + '_hip', root, Matrix.Translation(hip) @ A)
        kco = hip + dirh * sk; kco.z = knee.z
        far = _split(lg, Vector((kco.x, kco.y, 0)), dirh)
        kp = _empty(name + '_knee', hp, A.inverted() @ Matrix.Translation(kco - hip) @ A)
        bpy.context.view_layer.update()
        _to_local(lg, hp.matrix_world, hp)
        _to_local(far, kp.matrix_world, kp)
        for m in (lg, far): outline(m, ink * 0.8); m['own_ink'] = 1
        side = 1 if hip.x > 0 else -1
        legd.append(dict(hip=hp, knee=kp, hb=hp.matrix_basis.copy(), kb=kp.matrix_basis.copy(), side=side, fy=hip.y, ang=math.atan2(dirh.y, abs(dirh.x))))
    # order legs front -> back per side: index 0..3 = L1..L4, 4..7 = R1..R4
    L = sorted([d for d in legd if d['side'] < 0], key=lambda d: -d['ang']); R = sorted([d for d in legd if d['side'] > 0], key=lambda d: -d['ang'])
    root['kind'] = 'char'
    return dict(root=root, body=bodym, abd=abd, apiv=apiv, abd0=apiv.matrix_basis.copy(), legs=L + R, length=length)

def pose_spider(S, Mw, t=0.0, walk=0.0, phase=None, lift=None, yaw=None, bend=None, abd_s=1.0, abd_p=0.0, front_up=0.0, spread=0.0, dig=0.0):
    """walk: cycles/s along +y (0 = standing). front_up: raise legs 1 (grab). spread: legs brace outward. dig: front legs rake."""
    S['root'].matrix_world = Mw
    S['apiv'].matrix_basis = S['abd0'] @ Matrix.Rotation(abd_p, 4, 'X') @ Matrix.Scale(abd_s, 4)
    ph = (t * walk) if phase is None else phase
    for i, d in enumerate(S['legs']):
        k = i % 4; side = d['side']
        grp = (k + (0 if side < 0 else 1)) % 2               # alternating tetrapod
        p = (ph + 0.5 * grp) % 1.0
        y_ = l_ = b_ = 0.0
        if walk or phase is not None:
            if p < 0.5: s_ = p / 0.5; y_ = -0.22 + 0.44 * s_; l_ = 0.38 * math.sin(math.pi * s_)
            else: s_ = (p - 0.5) / 0.5; y_ = 0.22 - 0.44 * s_
            y_ *= -side
        if dig and k < 2:
            q = (t * 3.2 + 0.5 * (k + (side > 0))) % 1.0
            l_ += 0.55 * math.sin(2 * math.pi * q) * dig; y_ += -side * 0.35 * math.cos(2 * math.pi * q) * dig; b_ -= 0.4 * dig
        if front_up and k == 0: l_ += 0.9 * front_up; b_ += 0.5 * front_up; y_ += -side * 0.25 * front_up
        if front_up and k == 1: l_ += 0.45 * front_up
        if spread: l_ += 0.35 * spread; y_ += side * 0.05 * spread; b_ += 0.35 * spread
        if lift: l_ += lift[i]
        if yaw: y_ += yaw[i]
        if bend: b_ += bend[i]
        d['hip'].matrix_basis = d['hb'] @ Matrix.Rotation(y_, 4, 'Z') @ Matrix.Rotation(l_, 4, 'X')
        d['knee'].matrix_basis = d['kb'] @ Matrix.Rotation(-0.6 * l_ + b_, 4, 'X')

def hide(S, on):
    for o in [S['root']] + list(S['root'].children_recursive): o.hide_render = not on

# ------------------------------------------------------------------ wasp
def wasp_rig(name='WA', length=0.30, ink=0.003):
    P = dict(WASP)
    objs = _import(os.path.join(M, 'wasp.glb'))
    part = {}
    for o in objs:
        if o.type != 'MESH': continue
        if o.name in KEEP_W: part[KEEP_W[o.name]] = o
        elif min(v.co.y for v in o.data.vertices) > 1450 or o.name.startswith(('Icosphere', 'Plane.013')): part.setdefault('head', []).append(o)
        else: bpy.data.objects.remove(o)
    th, ab = part['thorax'], part['abdomen']
    piv = Vector((0, 960, 470))
    tip = max((v.co for v in ab.data.vertices), key=lambda c: (c - piv).length)
    a0 = math.atan2((tip - piv).z, (tip - piv).y); a1 = math.atan2(-0.02, -1.0)
    ab.data.transform(Matrix.Translation(piv) @ Matrix.Rotation(a1 - a0, 4, 'X') @ Matrix.Translation(-piv))
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(ab.data); bm.free()
    dmax = max((v.co - piv).length for v in ab.data.vertices)
    for v in ab.data.vertices:
        k = ((v.co - piv).length / dmax) ** 1.6
        v.co = piv + Matrix.Rotation(math.radians(-22) * k, 3, 'X') @ (v.co - piv)
    BODY = gloss_toon('w_body', P['body'], hi=P['hi'], hi_k=0.5, cut=0.74, shade_mul=0.75, dark=0.7, rim='#5fc8ff')
    WING = gloss_toon('w_wing', P['wing'], hi='#8fa2e8', hi_k=0.25, cut=0.8, alpha=0.78)
    LEG = gloss_toon('w_leg', P['leg'], hi='#7f8cc0', hi_k=0.35, cut=0.8, rim='#9fb0d8')
    for o in [th, ab] + part.get('head', []):
        o.data.materials.clear(); o.data.materials.append(BODY)
        for p in o.data.polygons: p.use_smooth = True
    z_floor = -120.0; s = length / 2100.0; lo = z_floor - 10
    T = Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -lo))
    def W(v): return T @ Vector(v)
    root = _empty(name)
    # wings: split halves (spread = flight pose of the model), pivots at the wing bases
    wings = []
    for key in ('wingF', 'wingH'):
        w = part[key]; w.data.materials.clear(); w.data.materials.append(WING)
        bpy.context.view_layer.objects.active = w
        for x in bpy.context.selected_objects: x.select_set(False)
        w.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for v in w.data.vertices: v.select = v.co.x < 0
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
        for h in [x for x in bpy.data.objects if x.name.startswith(w.name)]:
            sx = 1 if sum(v.co.x for v in h.data.vertices) > 0 else -1
            base = Vector((sx * 170, 1330 if key == 'wingF' else 1180, 760))
            h.data.transform(T); e = _empty(name + '_wp', root, Matrix.Translation(W(base)))
            bpy.context.view_layer.update(); _to_local(h, e.matrix_world, e)
            wings.append(dict(piv=e, b=e.matrix_basis.copy(), sx=sx, rz=math.radians(-72 if key == 'wingF' else -66), dz=(-60 if key == 'wingF' else -120) * s))
    for o in [th, ab] + part.get('head', []): o.data.transform(T)
    _hv = [v.co.copy() for o in part.get('head', []) for v in o.data.vertices]
    headbb = (Vector((min(v.x for v in _hv), min(v.y for v in _hv), min(v.z for v in _hv))), Vector((max(v.x for v in _hv), max(v.y for v in _hv), max(v.z for v in _hv)))) if _hv else None
    body = _join([th, ab] + part.get('head', []), name + '_body'); body.parent = root; outline(body, ink); body['own_ink'] = 1
    # legs: femur on the hip pivot, tibia+tarsus (spined) on the knee pivot
    LEGS = [(1560, 0.62, 45, 640), (1360, 0.7, -5, 760), (1160, 0.85, -50, 980)]
    legs = []
    for (y0, reach, ang, Ll) in LEGS:
        for sx in (1, -1):
            hip = Vector((sx * 110, y0, 420)); a = math.radians(ang)
            knee = hip + Vector((sx * 0.45 * Ll * reach, 0.45 * Ll * reach * math.sin(a), 300))
            ank = Vector((sx * 0.9 * Ll * reach, y0 + 0.85 * Ll * reach * math.sin(a) * 1.3, z_floor + 90))
            foot = ank + Vector((sx * 0.22 * Ll, 0.22 * Ll * math.sin(a) * 1.4 + (60 if ang > 0 else -60), -90))
            fem = _tube(name + '_fem', [W(p) for p in _seg_path([hip, hip.lerp(knee, 0.25) + Vector((0, 0, 10)), knee], 5)], [s * r for r in (42, 40, 38, 36, 34, 32, 31, 30, 29, 28, 27)], LEG, None)
            tpts = _seg_path([knee, ank, foot], 6); tib_parts = [_tube(name + '_tib', [W(p) for p in tpts], [s * max(11.0, 27 * (1 - i / len(tpts)) ** 0.7) for i in range(len(tpts))], LEG, None)]
            for kk in range(9):                       # big spines on the hind legs, visible at film scale (aadi v1)
                q = knee.lerp(ank, 0.1 + kk * 0.1); d_ = (ank - knee).normalized(); sd = 1 if kk % 2 else -1
                tib_parts.append(_tube(name + '_spn', [W(q), W(q + (d_ * 0.55 + Vector((0, 0, -0.45)) + Vector((sx * 0.45 * sd, 0, 0))).normalized() * (250 if ang < 0 else 170))], [14.0 * s, 2.5 * s], LEG, None, seg=5))
            tib = _join(tib_parts, name + '_tib')
            dirh = Vector((knee.x - hip.x, knee.y - hip.y, 0)).normalized(); A = _align(dirh)
            hp = _empty(name + '_hip', root, Matrix.Translation(W(hip)) @ A)
            kp = _empty(name + '_knee', hp, A.inverted() @ Matrix.Translation(W(knee) - W(hip)) @ A)
            bpy.context.view_layer.update()
            _to_local(fem, hp.matrix_world, hp); _to_local(tib, kp.matrix_world, kp)
            for m in (fem, tib): outline(m, ink * 0.7); m['own_ink'] = 1
            legs.append(dict(hip=hp, knee=kp, hb=hp.matrix_basis.copy(), kb=kp.matrix_basis.copy(), side=sx, k=LEGS.index((y0, reach, ang, Ll)), hipL=W(hip), kneeL=W(knee), ankL=W(ank), footL=W(foot), fem=fem, tib=tib))
    ants = []
    for sx in (1, -1):
        b0 = Vector((sx * 70, 1960, 640)); pts = [b0]; d_ = Vector((sx * 0.35, 1.0, 0.55)).normalized()
        for i in range(26):
            d_ = (Matrix.Rotation(math.radians(-6.5 if i > 10 else -2.5), 3, Vector((sx, 0, 0))) @ d_).normalized(); pts.append(pts[-1] + d_ * 42)
        an = _tube(name + '_ant', [W(p) for p in pts], [s * (16.0 - 6.0 * i / len(pts)) for i in range(len(pts))], gloss_toon('w_ant', '#e8861c', hi='#ffd08a', hi_k=0.5, cut=0.75), None, seg=8)   # orange: readable tapping
        e = _empty(name + '_ap', root, Matrix.Translation(W(b0))); bpy.context.view_layer.update(); _to_local(an, e.matrix_world, e)
        outline(an, ink * 0.6); an['own_ink'] = 1; ants.append(dict(piv=e, b=e.matrix_basis.copy(), sx=sx))
    root['kind'] = 'char'
    return dict(root=root, body=body, wings=wings, legs=legs, ants=ants, length=length, headbb=headbb, s=s)

def pose_wasp(Wd, Mw, t=0.0, walk=0.0, fold=1.0, flap=0.0, tuck=0.0, tap=0.0, pry=0.0, droop=0.0, phase=None):
    """fold 1 = wings flat over the back, 0 = spread; flap 0..1 wingbeat; tuck legs for flight; tap antennae; pry = front legs hooked forward"""
    Wd['root'].matrix_world = Mw
    for w in Wd['wings']:
        sx = w['sx']; f = w['rz'] * fold * sx
        fl = math.radians(55) * math.sin(2 * math.pi * 26.0 * t + (0.6 if w['dz'] < -0.01 else 0)) * flap
        w['piv'].matrix_basis = w['b'] @ Matrix.Translation((0, 0, w['dz'] * fold)) @ Matrix.Rotation(f, 4, 'Z') @ Matrix.Rotation(sx * (math.radians(-8) * fold + fl), 4, 'Y')
    for d in Wd['legs']:
        k = d['k']; side = d['side']; grp = (k + (0 if side < 0 else 1)) % 2
        p = ((t * walk if phase is None else phase) + 0.5 * grp) % 1.0; y_ = l_ = b_ = 0.0
        if walk:
            if p < 0.5: s_ = p / 0.5; y_ = -0.38 + 0.76 * s_; l_ = 0.5 * math.sin(math.pi * s_)
            else: s_ = (p - 0.5) / 0.5; y_ = 0.38 - 0.76 * s_
            y_ *= side
        l_ += 0.2 * tuck; b_ += -0.7 * tuck; y_ += side * 0.3 * tuck * (1 if k == 2 else -0.4)
        if pry and k == 0: l_ += -0.15 * pry; y_ += -side * 0.55 * pry; b_ += -0.5 * pry
        if droop: l_ -= 0.12 * droop
        d['hip'].matrix_basis = d['hb'] @ Matrix.Rotation(y_, 4, 'Z') @ Matrix.Rotation(l_, 4, 'X')
        d['knee'].matrix_basis = d['kb'] @ Matrix.Rotation(-0.5 * l_ + b_, 4, 'X')
    for a in Wd['ants']:
        sx = a['sx']; tp = tap * (0.75 * max(0.0, math.sin(2 * math.pi * 3.0 * t + (0 if sx > 0 else 1.6))) + 0.35)
        a['piv'].matrix_basis = a['b'] @ Matrix.Rotation(-tp - 0.15 * droop, 4, 'X') @ Matrix.Rotation(sx * 0.1 * math.sin(t * 3), 4, 'Z')

def ink_list():
    """objects whose ink follows the camera: characters + small set pieces (big ground/bank pieces keep their built width)"""
    out = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or 'ink' not in o.modifiers: continue
        if o.get('own_ink') or max(o.dimensions) < 1.2: out.append((o, o.modifiers['ink'], o.modifiers['ink'].thickness))
    return out
def ink_px(cam, px, objs):
    sc = bpy.context.scene; cw = cam.matrix_world.translation; lens = cam.data.lens; sw = cam.data.sensor_width
    resx = max(sc.render.resolution_x, sc.render.resolution_y)
    for o, m, w0 in objs:
        if o.hide_render: continue
        d = max(0.05, (o.matrix_world.translation - cw).length)
        w = px * d * sw / lens / resx * o.get('inkk', 1.0)
        if not o.get('own_ink'): w = min(w, w0 * 1.5)
        m.thickness = w / max(max(o.matrix_world.to_scale()), 1e-6)
