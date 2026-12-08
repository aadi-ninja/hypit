# Hamster vs whip snake: staging helpers shared by the key frames, motion test, animatic and film (2026-12-06).
#   pose_rigid(rig, f, pos, head, pitch, feet_off, squash): key a hamster rig as a rigid body (dive down the shaft, standing
#       up in the shaft) with its IK feet carried along (tucked or reaching), so legs never stretch back to the ground.
#   SlideSnake: one snake that slithers along a route (Curve modifier: the body slides along the curve, the head leads,
#       every segment follows the exact path the head took, like real lateral undulation).
#   glass(rig, frames_on): Zack D x-ray of the hamster body (see-through shell, light rim) keyed only on the given frames.
#   project(points, frame): world -> pixel positions for 2D labels in post.
import bpy, math, json
from mathutils import Vector, Euler, Matrix
import motion
from common import toon, outline, prim

FPS = 30
def F(t): return int(round(t * FPS)) + 1

def _clear_ik_memory(rig):
    for k in [k for k in motion._IKPREV if k[0] == rig.name]: motion._IKPREV.pop(k)

def pose_rigid(rig, f, pos, head=0.0, pitch=0.0, feet_off=None, squash=1.0, roll=0.0):
    """pitch: radians, + = nose down. feet_off: {leg: (dx, dy, dz)} in rig rest space (4x units) added to each foot's rest
    point (e.g. front paws reaching up). squash: body width/height scale (squeezing through the 5 cm door)."""
    M = motion.info(rig); s0 = 0.25
    rig.location = pos; rig.rotation_euler = (roll, pitch, head); rig.scale = (s0, s0 * squash, s0 * squash)
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f); rig.keyframe_insert('scale', frame=f)
    Mw = Matrix.Translation(Vector(pos)) @ Euler((roll, pitch, head)).to_matrix().to_4x4() @ Matrix.Diagonal((s0, s0 * squash, s0 * squash, 1))
    for ln, rest in M['legs'].items():
        o = Vector((feet_off or {}).get(ln, (0, 0, 0)))
        M['ikobj'][ln].location = Mw @ (Vector(rest) + o); M['ikobj'][ln].keyframe_insert('location', frame=f)
    for pb in rig.pose.bones:
        pb.rotation_euler = (M['ikbend'].get(pb.name, 0.0), 0, 0); pb.keyframe_insert('rotation_euler', frame=f)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    _clear_ik_memory(rig)

def unsquash(rig, f):
    rig.scale = (0.25,) * 3; rig.keyframe_insert('scale', frame=f)

def bone_pitch(rig, f, d):
    """extra pose: {bone: degrees down} keyed at f (on top of the IK bend)"""
    M = motion.info(rig)
    for b, v in d.items():
        pb = rig.pose.bones[b]; pb.rotation_euler = (math.radians(v) * M['pitch'].get(b, 1) + M['ikbend'].get(b, 0.0), 0, 0); pb.keyframe_insert('rotation_euler', frame=f)

def jump_to(rig, pos, head, f, ground=None):
    """teleport a rig between story segments (feet planted under it)"""
    _clear_ik_memory(rig); M = motion.info(rig)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    R = Euler((0, 0, head)).to_matrix(); g = ground or (lambda x, y: pos[2])
    for ln, rest in M['legs'].items():
        w = Vector(pos) + R @ (Vector(rest) * M['s']); w.z = g(w.x, w.y) + rest[2] * M['s'] + 0.002
        M['ikobj'][ln].location = w; M['ikobj'][ln].keyframe_insert('location', frame=f)
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig.scale = (0.25,) * 3
    for p in ('location', 'rotation_euler', 'scale'): rig.keyframe_insert(p, frame=f)

# ------------------------------------------------------------------ snake that slides along a route
def _polylen(P): P = [Vector(p) for p in P]; return sum((b - a).length for a, b in zip(P[:-1], P[1:]))
def _resample(P, step=0.05):
    P = [Vector(p) for p in P]; out = [P[0]]; acc = 0.0
    for a, b in zip(P[:-1], P[1:]):
        L = (b - a).length; n = max(1, int(L / step))
        for k in range(1, n + 1): out.append(a.lerp(b, k / n))
    return out

class SlideSnake:
    """route: travel order (where the head goes, start -> end). The curve runs from the route's END back to its start, so a body
    offset d puts the head at curve distance d from the end. Moving the head forward along the route = decreasing d."""
    def __init__(self, cast, name, route, tail_extra=2.2, twist='Z_UP'):
        R = [Vector(p) for p in route]
        back = (R[0] - R[1]).normalized(); R = [R[0] + back * tail_extra] + R           # room for the body behind the start
        self.route = R; pts = list(reversed(R))
        self.body, self.curve = cast.snake(name, [tuple(p) for p in pts], twist=twist)
        self.parts = [self.body] + [bpy.data.objects[n] for n in self.body['parts']]
        bpy.context.view_layer.update()
        me = self.curve.to_mesh(); V = [self.curve.matrix_world @ v.co for v in me.vertices]; self.curve.to_mesh_clear()
        self.L = _polylen(V) if len(V) > 1 else _polylen(pts)
        self.L0 = _polylen([tuple(p) for p in self.route[:2]])     # distance from route start to the original first point
        self.tongue = bpy.data.objects.get(name + '_tongue')
    def head_at(self, s, f):
        """key the head at route distance s (0 = the given route's first point)"""
        d = self.L - (self.L0 + s)
        for o in self.parts: o.location.x = d; o.keyframe_insert('location', index=0, frame=f)
    def head_d(self, d, f):
        """key the head at curve distance d back from the route's END point (d = 0: snout exactly on the last route point)"""
        for o in self.parts: o.location.x = d; o.keyframe_insert('location', index=0, frame=f)
    def flick(self, f0, n=2, gap=10):
        if not self.tongue: return
        self.tongue.hide_render = True; self.tongue.keyframe_insert('hide_render', frame=1)
        for k in range(n):
            a = f0 + k * gap
            self.tongue.hide_render = False; self.tongue.keyframe_insert('hide_render', frame=a)
            self.tongue.hide_render = True; self.tongue.keyframe_insert('hide_render', frame=a + 5)
    def linear(self):
        for o in self.parts:
            if o.animation_data and o.animation_data.action:
                for fc in o.animation_data.action.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ------------------------------------------------------------------ x-ray glass on the hamster (Zack D dissection)
def glass(rig, on_ranges, head_only=None):
    body = [o for o in rig.children if o.name.endswith('_body')][0]
    m = body.data.materials[0]; nt = m.node_tree; N = nt.nodes; L = nt.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs[0].links[0].from_socket
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    rim = N.new('ShaderNodeMath'); rim.operation = 'MULTIPLY_ADD'; rim.inputs[1].default_value = 0.8; rim.inputs[2].default_value = 0.12
    L.new(lw.outputs['Facing'], rim.inputs[0])
    gl = N.new('ShaderNodeEmission'); gl.inputs[0].default_value = (0.62, 0.85, 1.0, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); gm = N.new('ShaderNodeMixShader'); L.new(rim.outputs[0], gm.inputs[0]); L.new(tr.outputs[0], gm.inputs[1]); L.new(gl.outputs[0], gm.inputs[2])
    mx = N.new('ShaderNodeMixShader'); L.new(src, mx.inputs[1]); L.new(gm.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    # aadi after v5 ('weird lines on the hamster'): BLENDED render sorting drew stripes over her whole body on every frame;
    # BLENDED with transparency overlap OFF + backface culling keeps the see-through cheeks without them
    try:
        m.surface_render_method = 'BLENDED'; m.use_transparency_overlap = False   # no self-overlap sorting -> no stripes
        m.use_backface_culling = True
    except Exception: m.blend_method = 'HASHED'
    fac = mx.inputs[0]; ink = body.modifiers.get('ink')
    if head_only:      # v5 (aadi: x-ray only on the cheeks in the close-up): glass only from generated x >= head_only (0..1, head = +x)
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = head_only; mr.inputs['From Max'].default_value = head_only + 0.06
        L.new(sp.outputs[0], mr.inputs['Value']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        L.new(mr.outputs['Result'], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0]); fac = mu.inputs[0]
    fac.default_value = 0.0; fac.keyframe_insert('default_value', frame=1)
    if ink: ink.show_render = True; ink.keyframe_insert('show_render', frame=1)
    for a, b in on_ranges:
        for f, v in ((a - 1, 0.0), (a, 1.0), (b, 1.0), (b + 1, 0.0)):
            fac.default_value = v; fac.keyframe_insert('default_value', frame=f)
        if ink:
            for f, v in ((a, False), (b + 1, True)): ink.show_render = v; ink.keyframe_insert('show_render', frame=f)
    return mx

def pouch_organs(rig, name='pouchorgan'):
    """the cheek pouches seen through her glass body (x-ray beat, animatic v2): on each side one long tapered sac that starts
    at the mouth corner, swells out under the cheek and runs back along the neck to the shoulder, lying inside the full-pouch
    bulge (cast.py q_pouch). The sac is packed with seeds that bulge its skin, so it reads as a bag stuffed with food."""
    import bmesh
    mat = toon(name, '#ff9a3c', emit=True); sm = toon(name + 'seed', '#ffe3a0', emit=True); out = []
    path = [(0.268, 0.042, 0.118, 0.008), (0.24, 0.075, 0.118, 0.02), (0.2, 0.108, 0.12, 0.033), (0.15, 0.13, 0.122, 0.042),
            (0.1, 0.138, 0.124, 0.045), (0.05, 0.134, 0.126, 0.04), (0.01, 0.122, 0.128, 0.028), (-0.012, 0.112, 0.128, 0.01)]
    def interp(u):
        n = len(path) - 1; i = min(n - 1, int(u * n)); k = u * n - i; a, b = path[i], path[i + 1]
        return [a[j] + (b[j] - a[j]) * k for j in range(4)]
    rnd = __import__('random').Random(4)
    for s in (-1, 1):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); NU, NV = 40, 18; rings = []
        for iu in range(NU + 1):
            u = iu / NU; x, y, z, r = interp(u); x2, y2, z2, _ = interp(min(1.0, u + 0.01)); x1, y1, z1, _ = interp(max(0.0, u - 0.01))
            t = Vector((x2 - x1, (y2 - y1) * s, z2 - z1)).normalized(); up = Vector((0, 0, 1)); side = t.cross(up).normalized(); up2 = side.cross(t)
            ring = []
            for iv in range(NV):
                a = 2 * math.pi * iv / NV; rz = r * (0.82 if math.sin(a) > 0 else 0.9)
                ring.append(bm.verts.new(Vector((x, y * s, z)) + side * (r * math.cos(a)) + up2 * (rz * math.sin(a))))
            rings.append(ring)
        for iu in range(NU):
            for iv in range(NV): bm.faces.new((rings[iu][iv], rings[iu][(iv + 1) % NV], rings[iu + 1][(iv + 1) % NV], rings[iu + 1][iv]))
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
        o.parent = rig; outline(o, 0.004); out.append(o)
        for k in range(26):                       # seeds packed against the sac skin (half outside it: the sac looks stuffed)
            u = 0.12 + 0.8 * rnd.random(); x, y, z, r = interp(u); a = rnd.uniform(-0.3, 2 * math.pi - 0.3)
            p = Vector((x, y * s, z)) + Vector((0, s * math.cos(a) * r * 0.85, math.sin(a) * r * 0.8))
            q = prim('uv_sphere', name + 'seed', tuple(p), (0.017, 0.01, 0.011), sm, rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)), segments=8, ring_count=5)
            q.parent = rig; outline(q, 0.0015); out.append(q)
    return out

# ------------------------------------------------------------------ 2D projection for labels in post
def project(points, frame):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; sc.frame_set(frame); W, H = sc.render.resolution_x, sc.render.resolution_y; out = {}
    for k, p in points.items():
        c = world_to_camera_view(sc, sc.camera, Vector(p)); out[k] = (c.x, 1.0 - c.y, c.z)
    return out

def bone_world(rig, bone, frame, end='head'):
    bpy.context.scene.frame_set(frame); pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.head if end == 'head' else pb.tail)

def hide_except(objs, ranges, F_):
    """objects visible only inside the given (start_s, end_s) story ranges"""
    for o in objs:
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
        for a, b in ranges:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=F_(a))
            o.hide_render = True; o.keyframe_insert('hide_render', frame=F_(b))

# ------------------------------------------------------------------ framing: fit the camera to the subjects (hand-picked points)
def fit_camera(points, az, el, lens, fill=0.86, band=(0.06, 0.62), res=(9, 16), roll=0.0):
    """camera looking at the points from azimuth az / elevation el (radians, the direction FROM the subjects TO the camera).
    The subjects are fitted inside the horizontal width*fill and the vertical band (fractions from the top; captions own
    the area below ~0.62). Returns (loc, rot_euler, shift_y)."""
    P = [Vector(p) for p in points]; c = sum(P, Vector()) / len(P)
    back = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    fwd = -back; right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd).normalized()
    sw = 36.0; th = (sw * res[0] / res[1]) / 2 / lens; tv = sw / 2 / lens      # tan of half FOV (portrait: sensor fits the height)
    mid = (band[0] + band[1]) / 2; half = (band[1] - band[0]) / 2               # band centre / half-height as fractions of the height
    shift_y = -(0.5 - mid)                                                        # optical axis lands on the band centre
    need = 0.0
    for p in P:
        r = p - c; x, y, z = r.dot(right), r.dot(up), r.dot(fwd)
        need = max(need, abs(x) / (th * fill) + z, abs(y) / (tv * 2 * half) + z)
    loc = c + back * need
    rot = fwd.to_track_quat('-Z', 'Y').to_euler()
    return loc, rot, shift_y

def corridor_clear(cam, targets, objs_mesh, small_objs, cam_rot=None, lens=30, shift_y=0.0, pad=0.06, behind=False, near=0.3):
    """remove only the stubble/grass that sits IN FRONT of the subjects on screen (lesson: nothing may block the action);
    everything else stays, so the ground keeps its dense foreground layer."""
    import bmesh
    from mathutils import Matrix
    sc = bpy.context.scene; W_, H_ = sc.render.resolution_x, sc.render.resolution_y
    R = cam_rot.to_matrix(); inv = (Matrix.Translation(cam) @ R.to_4x4()).inverted()
    tv = 18.0 / lens; th = tv * W_ / H_
    def scr(p):
        q = inv @ Vector(p); z = -q.z
        if z <= 1e-4: return None
        return (q.x / z / th, q.y / z / tv - 2 * shift_y * 0 + (-shift_y) * 2 / 1.0 * 0, z)
    S = [scr(p) for p in targets]; S = [s for s in S if s]
    if not S: return
    x0 = min(s[0] for s in S) - pad; x1 = max(s[0] for s in S) + pad; y0 = min(s[1] for s in S) - pad; y1 = max(s[1] for s in S) + pad * 2
    zmin = min(s[2] for s in S)
    def blocked(p):
        q = scr(p)
        if q is None: return False
        if q[2] < near and abs(q[0]) < 1.2 and abs(q[1]) < 1.2: return True          # stalks right at the lens read as giant posts
        return x0 < q[0] < x1 and y0 < q[1] < y1 and (behind or q[2] < zmin + 0.02)
    for o in objs_mesh:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
        kill = [v for v in bm.verts if blocked(mw @ v.co)]
        if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data)
        bm.free()
    for o in list(small_objs):
        try: nm = o.name
        except ReferenceError: continue
        if any(blocked(o.matrix_world @ Vector(c)) for c in o.bound_box): bpy.data.objects.remove(o)

def eval_bbox(obj, frame):
    bpy.context.scene.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg)
    me = ev.to_mesh(); V = [obj.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
    lo = Vector([min(v[i] for v in V) for i in range(3)]); hi = Vector([max(v[i] for v in V) for i in range(3)])
    return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)], V
