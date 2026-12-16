# Shared rig builder for the base rigs: a parametric smooth body (Blender metaballs -> one watertight mesh, no external deps),
# vertex-colour zones, toon look, eyes with expression shape keys (lids + brows), armature with IK legs, flat paws
# (use_inherit_rotation=False), a jaw bone for carrying props, tail chain, and metadata for the motion library.
import bpy, bmesh, math, json, sys, os
from mathutils import Vector, Quaternion, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src')))
from common import toon, outline, srgb, prim, coll
from rig import build_rig          # beaver v3 rig.py: armature + automatic weights + IK
import numpy as np
EXPRESSIONS = ('calm', 'scared', 'determined', 'happy', 'sleepy')
_K = {}

def _kfactor(kind):
    """surface radius / element radius for this Blender's metaball threshold (calibrated once)"""
    if kind in _K: return _K[kind]
    mb = bpy.data.metaballs.new('cal'); mb.resolution = mb.render_resolution = 0.01; mb.threshold = 0.6
    e = mb.elements.new(type='BALL'); e.radius = 1.0; o = bpy.data.objects.new('cal', mb); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    k = max(v.co.x for v in me.vertices); bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb); bpy.data.meshes.remove(me)
    _K[kind] = k; return k

def blob_mesh(name, parts, res=0.006, col=None):
    """parts: ('ell', centre, semi-axes) | ('cap', a, b, radius) | ('sub', centre, semi-axes) -> one smooth mesh"""
    k = _kfactor('ball'); mb = bpy.data.metaballs.new(name + '_mb'); mb.resolution = mb.render_resolution = res; mb.threshold = 0.6
    for p in parts:
        if p[0] in ('ell', 'sub'):
            c, ax = Vector(p[1]), Vector(p[2]); r = max(ax) / k
            e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r
            e.size_x, e.size_y, e.size_z = ax.x / (k * r), ax.y / (k * r), ax.z / (k * r)
            if p[0] == 'sub': e.use_negative = True
        elif p[0] == 'cap':
            a, b, r = Vector(p[1]), Vector(p[2]), p[3]; d = b - a; L = d.length
            e = mb.elements.new(type='CAPSULE'); e.co = (a + b) / 2; e.radius = r / k; e.size_x = L / 2
            e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    o = bpy.data.objects.new(name + '_mbo', mb); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = name
    bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb)
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); return ob

def paint_zones(ob, zone_fn, palette, flat=False):
    """vertex colour attribute 'zone' from zone_fn(x, y, z, nz) -> palette index; material reads it (toon use_attr).
    flat=True: one colour per FACE (corner domain), so patch edges are crisp cel edges, not a blurred gradient"""
    me = ob.data; cols = [(*srgb(c), 1) for c in palette]
    if flat:
        ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'CORNER')
        for pl in me.polygons:
            c = pl.center; col_ = cols[zone_fn(c.x, c.y, c.z, pl.normal.z)]
            for li in pl.loop_indices: ca.data[li].color = col_
        ob.data.materials.append(toon('zone_' + ob.name, use_attr=True)); return ob
    ca = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT')
    me.calc_normals_split() if hasattr(me, 'calc_normals_split') else None
    for i, v in enumerate(me.vertices):
        z = zone_fn(v.co.x, v.co.y, v.co.z, v.normal.z); ca.data[i].color = cols[z]
    ob.data.materials.append(toon('zone_' + ob.name, use_attr=True)); return ob

LIDS = {'calm': (0.7, 0.35, 0.0), 'scared': (0.25, 0.2, -0.3), 'determined': (1.35, 0.5, 0.45),
        'happy': (0.95, 1.45, 0.0), 'sleepy': (1.75, 1.15, 0.0)}      # (upper lid angle, lower lid angle, inner tilt)
def lid_mesh(name, centre, r, look=Vector((1, 0, 0)), col=None, color='#4a2c1c', side=1, shapes=None, line=None):
    """upper + lower eyelid caps around an eye, with expression shape keys (calm is the basis).
    shapes: per-species override of LIDS; line: colour of a dark lash line along the upper lid edge (reads at Shorts size)"""
    def ring_pts(alpha_up, alpha_lo, tilt=0.0, n=14, m=5):
        pts = []
        for lid, amax, pole in (('up', alpha_up, 1), ('lo', alpha_lo, -1)):
            for j in range(m + 1):
                a = amax * j / m
                for i in range(n):
                    phi = 2 * math.pi * i / n
                    x = math.sin(a) * math.cos(phi); y = math.sin(a) * math.sin(phi); z = pole * math.cos(a)
                    # brow-like tilt: lower the inner side of the upper lid (determined/angry) or raise it (scared)
                    if lid == 'up': z -= tilt * y * side * math.sin(a)
                    pts.append(Vector((x, y, z)) * r * 1.12)
        return pts
    shapes = dict(LIDS, **(shapes or {}))
    n, m = 14, 5; me = bpy.data.meshes.new(name); bm = bmesh.new(); base = ring_pts(*shapes['calm'])
    V = [bm.verts.new(p) for p in base]
    for li in range(2):
        off = li * (m + 1) * n
        for j in range(m):
            for i in range(n):
                a, b = off + j * n + i, off + j * n + (i + 1) % n; c, d = off + (j + 1) * n + (i + 1) % n, off + (j + 1) * n + i
                try: bm.faces.new((V[a], V[b], V[c], V[d]))
                except ValueError: pass
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob)
    me.materials.append(toon('lid' + color, color)); ob.location = centre
    if line:                                         # the last ring of each lid (its edge) is the lash line
        me.materials.append(toon('lidline' + line, line))
        for pl in me.polygons:
            vi = min(pl.vertices); li, rest = divmod(vi, (m + 1) * n)
            if rest // n == m - 1: pl.material_index = 1
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1))).to_euler()
    ob.shape_key_add(name='calm')
    for ex in EXPRESSIONS[1:]:
        sk = ob.shape_key_add(name=ex, from_mix=False)
        for v, p in zip(sk.data, ring_pts(*shapes[ex])): v.co = p
    return ob

BROWS = {'calm': (1.1, 0.0, 0.15), 'scared': (1.55, 0.55, 0.45), 'determined': (0.85, -0.7, -0.05),
         'happy': (1.3, 0.0, 0.5), 'sleepy': (0.9, -0.25, -0.05)}      # (height over the eye in eye radii, front-end raise, arch)
def brow_mesh(name, centre, r, col=None, color='#3a2418', side=1, gain=1.0, thick=0.2, shapes=None):
    """a short dark eyebrow arc on the head above a side-facing eye, with expression shape keys (calm is the basis).
    Brows make the five moods readable at Shorts size (lids alone were too subtle)."""
    def pts(h, raise_, arch, n=8):
        BR = dict(BROWS, **(shapes or {})); c = BR['calm']; h, raise_, arch = c[0] + gain * (h - c[0]), c[1] + gain * (raise_ - c[1]), c[2] + gain * (arch - c[2])
        out = []
        for i in range(n):
            u = i / (n - 1); x = (u - 0.5) * 2.4 * r                       # back (-x) to front (+x, toward the nose)
            z = h * r + raise_ * r * (u - 0.5) * 2 + arch * r * (1 - (2 * u - 1) ** 2)
            out.append(Vector((x, -side * 0.3 * r, z)))      # sunk into the head surface, never floating over it
        return out
    ring = 6; tr = thick * r
    def tube(c):
        vs = []
        for i, p in enumerate(c):
            t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); n1 = Vector((0, 1, 0)); n2 = t.cross(n1).normalized()
            w = tr * (0.55 + 0.45 * math.sin(math.pi * i / (len(c) - 1)))
            vs += [p + (n1 * math.cos(2 * math.pi * j / ring) + n2 * math.sin(2 * math.pi * j / ring)) * w for j in range(ring)]
        return vs
    BR = dict(BROWS, **(shapes or {})); base = tube(pts(*BR['calm'])); me = bpy.data.meshes.new(name); bm = bmesh.new(); V = [bm.verts.new(p) for p in base]; n = len(base) // ring
    for i in range(n - 1):
        for j in range(ring): bm.faces.new((V[i * ring + j], V[i * ring + (j + 1) % ring], V[(i + 1) * ring + (j + 1) % ring], V[(i + 1) * ring + j]))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); me.materials.append(toon('brow' + color, color)); ob.location = centre
    ob.shape_key_add(name='calm')
    for ex in EXPRESSIONS[1:]:
        sk = ob.shape_key_add(name=ex, from_mix=False)
        for v, p in zip(sk.data, tube(pts(*BR[ex]))): v.co = p
    return ob

def pupil_patch(name, centre, er, side, look, mat, col=None, half_w=46.0, half_h=12.0, nu=14, nv=4):
    """goat / ibex pupil: a wide horizontal BAR with rounded ends, lying ON the eye surface (a buried ellipsoid only showed a dot)"""
    d0 = Vector((math.sin(look * math.pi / 2), side * math.cos(look * math.pi / 2), 0.0)); up = Vector((0, 0, 1))
    t1 = up.cross(d0).normalized(); tw, th = math.tan(math.radians(half_w)), math.tan(math.radians(half_h))
    me = bpy.data.meshes.new(name); bm = bmesh.new(); G = []
    for i in range(nu + 1):
        u = -1 + 2 * i / nu; ext = (1 - abs(u) ** 4) ** 0.25                         # rounded ends
        row = []
        for j in range(nv + 1):
            v = (-1 + 2 * j / nv) * ext; d = (d0 + t1 * u * tw + up * v * th).normalized()
            row.append(bm.verts.new(Vector((d.x * er, d.y * er, d.z * er * 1.1)) * 1.018))
        G.append(row)
    for i in range(nu):
        for j in range(nv): bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); me.materials.append(mat); ob.location = centre
    return ob

def tuft_mesh(name, root, direction, length, width, color, n=4, spread=0.7, col=None, ink=0.0025, seed=0):
    """a fur tuft: n tapered spikes fanning out from one root along `direction` (rig space), same colour as the fur, inked"""
    import random as _r
    rnd = _r.Random(seed); d = Vector(direction).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    t1 = d.cross(up).normalized(); t2 = d.cross(t1).normalized(); V = []; F = []; m = 6
    for k in range(n):
        a = (k - (n - 1) / 2) / max(1, (n - 1) / 2) * spread; L = length * rnd.uniform(0.7, 1.0)
        dd = (d + t1 * a * 0.6 + t2 * rnd.uniform(-0.15, 0.15)).normalized(); r = width * rnd.uniform(0.8, 1.1); b0 = len(V)
        for i in range(m):
            ph = 2 * math.pi * i / m; V.append(tuple(Vector(root) + (t1 * math.cos(ph) + t2 * math.sin(ph)) * r))
        V.append(tuple(Vector(root) + dd * L + t2 * (0.15 * L * rnd.uniform(-1, 1))))
        for i in range(m): F.append((b0 + i, b0 + (i + 1) % m, b0 + m))
        F.append(tuple(b0 + i for i in range(m))[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(toon('tuft' + color, color))
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); outline(ob, ink); return ob

def whisker_mesh(name, root, side, length, color='#2a2b31', col=None, back=0.45):
    """three thin curved whiskers fanning out sideways and back from a muzzle point"""
    V = []; F = []; m = 4
    for k, (ang, dz) in enumerate(((0.25, 0.25), (0.0, 0.0), (-0.2, -0.25))):
        b0 = len(V); pts = []
        for j in range(6):
            u = j / 5; pts.append(Vector(root) + Vector((-back * u * length, side * u * length, (dz * u + ang * u * u * 0.3) * length)))
        for j, p_ in enumerate(pts):
            r = 0.0016 * (1 - 0.8 * j / 5)
            for i in range(m): ph = 2 * math.pi * i / m; V.append(tuple(p_ + Vector((0, math.cos(ph) * r, math.sin(ph) * r))))
        for j in range(5):
            for i in range(m): F.append((b0 + j * m + i, b0 + j * m + (i + 1) % m, b0 + (j + 1) * m + (i + 1) % m, b0 + (j + 1) * m + i))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(toon('whisker' + color, color, emit=True))
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob); return ob

def set_expression(rig, name, frame=None, weight=1.0):
    """switch every lid/brow of a rig to an expression (keys if frame given)"""
    for o in rig.children_recursive:
        if o.data and getattr(o.data, 'shape_keys', None):
            for kb in o.data.shape_keys.key_blocks[1:]:
                if kb.name.startswith('q_'): continue        # quill/crest keys (porcupine) are driven separately, not by moods
                kb.value = weight if kb.name == name else 0.0
                if frame is not None: kb.keyframe_insert('value', frame=frame)

def make_rig(name, body_parts, zone_fn, palette, bones, legs, head_pts, extra_parts=(), col=None, meta=None, res=0.006, body_keys=None, flat_zones=False):
    """body_parts -> mesh; bones: [(name, head, tail, parent)]; legs: [(leg, ik_bone, chain, foot_pt, pole_pt)];
    head_pts: dict(eye=(x,y,z) right-eye centre, eye_r, mouth=(x,y,z)); extra_parts: [(obj, bone)] rigidly parented."""
    col = col or coll(name)
    body = blob_mesh(name + '_body', body_parts, res, col); paint_zones(body, zone_fn, palette, flat=flat_zones); outline(body, 0.0045)
    if body_keys:                                    # expression shape keys on the body itself (e.g. ears flatten when scared)
        body.shape_key_add(name='calm')
        for ex, fn in body_keys.items():
            sk = body.shape_key_add(name=ex, from_mix=False)
            for v in sk.data: v.co = fn(v.co.copy())
    attach = list(extra_parts)
    iris = head_pts.get('iris')                     # optional coloured iris + pupil ('bar' = goat horizontal pupil, 'round' = cat)
    EYE = toon('eye' + (iris or ''), iris or '#141010', emit=True); HL = toon('hl', '#ffffff', emit=True); PUP = toon('pupil', '#120d0a', emit=True)
    er = head_pts['eye_r']
    for s in (-1, 1):
        ex, ey, ez = head_pts['eye']; c = (ex, s * ey, ez)
        e = prim('uv_sphere', name + '_eye', c, (er, er, er * 1.1), EYE, segments=16, ring_count=10, col=col)
        if iris:
            lk = head_pts.get('look', 0.0); dx_, dy_ = math.sin(lk * math.pi / 2), math.cos(lk * math.pi / 2)
            h = prim('uv_sphere', name + '_hl', (ex + er * (0.78 * dx_ - 0.12), s * (ey + er * 0.78 * dy_), ez + er * 0.42), (er * 0.24,) * 3, HL, segments=10, ring_count=8, col=col)
        else:
            h = prim('uv_sphere', name + '_hl', (ex + er * 0.7, s * (ey + er * 0.3), ez + er * 0.5), (er * 0.36,) * 3, HL, segments=10, ring_count=8, col=col)
        lid = lid_mesh(name + '_lid', c, er, col=col, color=palette[0], side=s, shapes=head_pts.get('lid_shapes'), line=head_pts.get('lid_line'))
        attach += [(e, 'head'), (h, 'head'), (lid, 'head')]
        if iris:                                     # pupil sits on the outer (sideways-facing) surface of the eye
            look = head_pts.get('look', 0.0)          # 0 = eye looks straight out to the side, 1 = straight forward
            dx, dy = math.sin(look * math.pi / 2), math.cos(look * math.pi / 2)
            if head_pts.get('pupil', 'bar') == 'bar':
                pu = pupil_patch(name + '_pupil', c, er, s, look, PUP, col=col)
            else:
                pc = (ex + dx * er * 0.93, s * (ey + dy * er * 0.93), ez + er * 0.08)   # r6: sits on the surface as a round disc (deeper it read as a teardrop)
                pu = prim('uv_sphere', name + '_pupil', pc, ((er * 0.1, er * 0.07, er * 0.34) if head_pts.get('pupil') == 'slit' else (er * 0.25, er * 0.07, er * 0.25)), PUP, rot=(0, 0, -s * look * math.pi / 2), segments=12, ring_count=8, col=col)
            attach.append((pu, 'head'))
        if head_pts.get('brows', True): attach.append((brow_mesh(name + '_brow', c, er, col=col, color=palette[2], side=s,
                                                                  gain=head_pts.get('brow_gain', 1.0), thick=head_pts.get('brow_thick', 0.2), shapes=head_pts.get('brow_shapes')), 'head'))
    ao, tg = build_rig(name, [body], bones, legs, attach)
    ao.data.display_type = 'STICK'
    # flat paws: feet keep their world orientation (no toe-dragging when legs swing)
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    paw_names = [l[1] for l in legs]
    for b in ao.data.edit_bones:
        if b.parent and b.parent.name in paw_names: b.use_inherit_rotation = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
    # metadata for the motion library
    m = dict(meta or {}); m.update(legs={ln: list(tg[ln][1]) for ln in tg}, ik={ln: tg[ln][0].name for ln in tg}, mouth=list(head_pts['mouth']))
    ao['rigmeta'] = json.dumps(m)
    for ln, (t, rest) in tg.items(): t.parent = None; col.objects.link(t) if t.name not in col.objects else None
    return ao
