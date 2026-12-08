# Pistol shrimp film: animatable cast (units = cm). Built on the approved look board models (look/chars.py) with the
# look-board weak spots fixed:
#   * big claw rebuilt like ref 01/04: fat palm, pollex (fixed finger) and a thick curved dactyl hinged at the top front;
#     cocked = dactyl swung up ~95 deg so the open gap and the plunger socket read from the side
#   * eyes: bigger dark eyes with glints under a clear amber hood dome (the hood is see-through on the real animal)
#   * every limb has its pivot at its joint so poses can be keyed (legs walk, feelers flick, claws dig)
# goby(): every part gets the same SimpleDeform BEND (origin = 'goby_bend' empty) so the whole fish flexes for flick/thrash
# eel():  straight eel along +x deformed by a Curve modifier; slide it along the path by keying eel['slide'] (root x)
import bpy, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
import pslib as P
import chars as C
from pslib import tube, fan, ball, eye, rgb
from lib3 import toon, outline

def pivot(o, p):
    """move object origin to local point p (keeps the mesh where it is)"""
    p = Vector(p); o.data.transform(Matrix.Translation(-p)); o.location = o.location + p
    return o

def _group(name, loc=(0, 0, 0)):
    g = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(g); g.location = loc; return g

# ------------------------------------------------------------------ tiger pistol shrimp v2
def shrimp(name='shrimp', loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    BODY = C.shrimp_body_mat(); CL = C.claw_mat(); TIP = toon('claw_tip', '#e9843f'); LEG = C.legs_mat(); ANT = toon('antenna', '#dc6f36')
    root = _group(name, loc); root.rotation_euler = rot; root.scale = (scale,) * 3
    R = dict(root=root, legs=[], ant=[], objs=[])
    def add(o, par=root):
        o.parent = par; R['objs'].append(o); return o
    body = add(tube(name + '_body', [(-2.45, 0, -0.22), (-1.8, 0, -0.06), (-1.0, 0, 0.05), (0.0, 0, 0.09), (1.0, 0, 0.09), (1.7, 0, 0.03), (2.08, 0, -0.04)],
                    [(0.2, 0.16), (0.32, 0.29), (0.42, 0.39), (0.5, 0.47), (0.53, 0.5), (0.4, 0.36), (0.09, 0.07)], BODY, ring=28, ink=0.035))
    R['body'] = body
    TF = C.fin_mat('tailfan', '#e4ecf5', '#3f63d6', edge_at=0.74, base_col='#ad4f2a')
    c0 = Vector((-2.42, 0, -0.24))
    def arc(a0, a1, r, n=4):
        return [tuple(c0 + Vector((-r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), -0.05 - 0.04 * abs(a) / 60))) for a in [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]]
    def basel(y0, y1): return [(-2.42, y0, -0.24), (-2.42, (y0 + y1) / 2, -0.24), (-2.42, y1, -0.24)]
    tail = _group(name + '_tailfan'); tail.parent = root; tail.location = (-2.42, 0, -0.24); R['tail'] = tail
    for nm, b, a in (('telson', basel(-0.1, 0.1), arc(-12, 12, 1.0)),) + tuple(('uro_in%d' % s, basel(0.05 * s, 0.16 * s), arc(14 * s, 36 * s, 1.05)) for s in (1, -1)) + tuple(('uro_out%d' % s, basel(0.12 * s, 0.22 * s), arc(38 * s, 64 * s, 1.0)) for s in (1, -1)):
        o = fan(name + '_' + nm, b, a, TF, thick=0.03, ink=0.02); o.data.transform(Matrix.Translation(-Vector((-2.42, 0, -0.24)))); add(o, tail)
    # eyes: bigger, glints, under a clear hood (fix: "tiny eyes under the hood")
    hood_m = bpy.data.materials.new('hood'); hood_m.use_nodes = True; nt = hood_m.node_tree
    for x in list(nt.nodes): nt.nodes.remove(x)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb('#ffe9c8'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); f = P._math(nt, 'ADD', P._math(nt, 'MULTIPLY', lw.outputs['Facing'], 0.55), 0.12)
    nt.links.new(f, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0]); P.blended(hood_m)
    for s in (1, -1):
        for o in eye(name + '_eye%d' % s, (1.98, 0.2 * s, 0.12), 0.19, look=(1, 0.55 * s, 0.15), ink=0.018): add(o)
    hood = add(ball(name + '_hood', (2.0, 0, 0.1), (0.42, 0.46, 0.3), hood_m, seg=32)); R['hood'] = hood
    outline(hood, 0.012)
    # walking legs, pivot at the hip
    for i, (x, dx) in enumerate(((1.35, 0.3), (0.95, 0.12), (0.55, -0.1), (0.15, -0.3))):
        for s in (1, -1):
            o = tube('%s_leg%d%d' % (name, i, s), [(x, 0.3 * s, -0.3), (x + dx, 0.85 * s, 0.12), (x + dx * 1.7, 1.25 * s, -0.25), (x + dx * 2.2, 1.42 * s, -0.6)],
                     [0.05, 0.045, 0.035, 0.02], LEG, ring=10, sub=4, ink=0.014, subsurf=0)
            pivot(o, (x, 0.3 * s, -0.3)); add(o); o['phase'] = (i % 2) * math.pi + (0 if s > 0 else math.pi / 2); R['legs'].append(o)
    def local(o, base): o.data.transform(Matrix.Translation(-Vector(base))); return o
    def bigclaw(sg, tag):
        """sg=-1: her right (the original snapper); sg=+1: the regrown one on her left (the switch)"""
        yb = 0.85 * sg; sh = Vector((1.5, 0.3 * sg, -0.22))
        arm = _group(name + '_bigarm' + tag); arm.parent = root; arm.location = sh
        add(local(tube(name + '_arm' + tag, [tuple(sh), (1.95, 0.62 * sg, -0.3), (2.35, yb, -0.22)], [0.11, 0.14, 0.17], CL, ring=14, ink=0.025), sh), arm)
        w0 = Vector((2.35, yb, -0.2))
        claw = _group(name + '_bigclaw' + tag); claw.parent = arm; claw.location = w0 - sh
        palm = tube(name + '_palm' + tag, [(2.25, yb, -0.18), (2.7, yb, -0.1), (3.25, yb, -0.05), (3.75, yb, -0.1)],
                    [(0.26, 0.3), (0.38, 0.52), (0.42, 0.6), (0.36, 0.5)], CL, ring=28, ink=0.035)
        add(local(palm, w0), claw)
        pol = tube(name + '_pollex' + tag, [(3.7, yb, -0.32), (4.1, yb, -0.36), (4.5, yb, -0.3), (4.75, yb, -0.16)], [(0.2, 0.22), (0.17, 0.18), (0.12, 0.12), (0.05, 0.05)], TIP, ring=18, ink=0.024)
        add(local(pol, w0), claw)
        sock = ball(name + '_socket' + tag, (4.05, yb, -0.17), (0.12, 0.12, 0.05), toon('socket', '#5a2414'), seg=16); add(local(sock, w0), claw)
        hinge = Vector((3.72, yb, 0.22))
        dac = _group(name + '_dactyl' + tag); dac.parent = claw; dac.location = hinge - w0
        add(tube(name + '_dactylm' + tag, [(0, 0, 0), (0.45, 0, 0.02), (0.85, 0, -0.08), (1.08, 0, -0.32), (1.06, 0, -0.42)], [(0.2, 0.24), (0.2, 0.22), (0.15, 0.16), (0.08, 0.08), (0.04, 0.04)], TIP, ring=18, ink=0.024), dac)
        add(ball(name + '_plunger' + tag, (0.34, 0, -0.24), (0.1, 0.1, 0.12), TIP, seg=16), dac)
        return arm, claw, dac
    R['bigarm'], R['bigclaw'], R['dactyl'] = bigclaw(-1, '')
    R['bigarmL'], R['bigclawL'], R['dactylL'] = bigclaw(1, 'L')
    # SMALL claw (left = +y): slender, pivot at shoulder; R['smallclaw'] scaled up for the regrowth beat
    ys = 0.56
    sa = _group(name + '_smallarm'); sa.parent = root; sa.location = (1.5, 0.3, -0.22); R['smallarm'] = sa
    b0 = Vector((1.5, 0.3, -0.22))
    for o in (tube(name + '_arm2', [(1.5, 0.3, -0.22), (1.9, 0.48, -0.24), (2.2, ys, -0.2)], [0.08, 0.09, 0.1], CL, ring=12, ink=0.02),
              tube(name + '_palm2', [(2.15, ys, -0.16), (2.5, ys + 0.02, -0.13), (2.85, ys + 0.03, -0.14)], [(0.1, 0.13), (0.14, 0.18), (0.11, 0.13)], CL, ring=16, ink=0.025),
              tube(name + '_pollex2', [(2.82, ys + 0.03, -0.22), (3.15, ys + 0.03, -0.24), (3.45, ys + 0.03, -0.22)], [0.06, 0.045, 0.02], TIP, ring=10, ink=0.015)):
        add(local(o, b0), sa)
    d2 = tube(name + '_dactyl2', [(0, 0, 0), (0.32, 0, 0.0), (0.6, 0, -0.07)], [0.06, 0.045, 0.02], TIP, ring=10, ink=0.015)
    add(d2, sa); d2.location = Vector((2.85, ys + 0.03, -0.07)) - b0; R['dactyl2'] = d2
    # antennae, pivot at the base (feeler flick)
    for s in (1, -1):
        a = tube('%s_ant%d' % (name, s), [(2.0, 0.1 * s, 0.02), (2.8, 0.35 * s, 0.38), (4.0, 0.95 * s, 0.55), (5.6, 1.7 * s, 0.25), (6.6, 2.3 * s, -0.1)],
                 [0.035, 0.03, 0.022, 0.015, 0.008], ANT, ring=8, sub=6, ink=0.01, subsurf=0)
        pivot(a, (2.0, 0.1 * s, 0.02)); add(a); R['ant'].append(a)
        for k, (dy, dz) in enumerate(((0.1, 0.25), (0.25, 0.05))):
            add(tube('%s_aul%d%d' % (name, s, k), [(2.02, 0.06 * s, 0.04), (2.55, (0.12 + dy * 0.5) * s, 0.12 + dz), (3.15, (0.15 + dy) * s, 0.2 + dz)],
                     [0.03, 0.022, 0.01], ANT, ring=8, sub=5, ink=0.008, subsurf=0))
    R['ground'] = -0.62
    shrimp_pose(R, leftbig=False)
    return R

def shrimp_pose(R, f=None, armL=None, clawL=None, leftbig=None, claw=None, small=None, legs=None, ant=None, arm=None, sarm=None, pitch=None, bigvis=None, smallscale=None, tail=None):
    """claw: dactyl open deg (0 shut, 95 cocked). legs: walk phase (rad). arm/sarm: (pitch, yaw) deg of big/small arm.
    ant: (yaw, pitch) deg for her right feeler (the one on the goby). bigvis False hides the big claw (lost)."""
    def k(o, path, val):
        setattr(o, path, val) if not isinstance(val, tuple) else None
        if f is not None: o.keyframe_insert(path, frame=f)
    if claw is not None:
        R['dactyl'].rotation_euler = (0, -math.radians(claw), 0)
        if f is not None: R['dactyl'].keyframe_insert('rotation_euler', frame=f)
    if armL is not None:
        R['bigarmL'].rotation_euler = (0, -math.radians(armL[0]), math.radians(armL[1]))
        if f is not None: R['bigarmL'].keyframe_insert('rotation_euler', frame=f)
    if clawL is not None:
        R['dactylL'].rotation_euler = (0, -math.radians(clawL), 0)
        if f is not None: R['dactylL'].keyframe_insert('rotation_euler', frame=f)
    if leftbig is not None:          # the switch: regrown snapper on her left replaces the small claw
        for o in R['bigarmL'].children_recursive:
            o.hide_render = not leftbig; o.hide_viewport = not leftbig
            if f is not None: o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        for o in R['smallarm'].children_recursive:
            o.hide_render = leftbig; o.hide_viewport = leftbig
            if f is not None: o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    if small is not None:
        R['dactyl2'].rotation_euler = (0, math.radians(8 - small), 0)
        if f is not None: R['dactyl2'].keyframe_insert('rotation_euler', frame=f)
    if legs is not None:
        for o in R['legs']:
            ph = legs + o['phase']; o.rotation_euler = (0.12 * math.sin(ph), 0, 0.28 * math.cos(ph) * (1 if o.location.y > 0 else -1))
            if f is not None: o.keyframe_insert('rotation_euler', frame=f)
    if ant is not None:
        a = R['ant'][1]; a.rotation_euler = (0, -math.radians(ant[1]), math.radians(ant[0]))
        if f is not None: a.keyframe_insert('rotation_euler', frame=f)
    if arm is not None:
        R['bigarm'].rotation_euler = (0, -math.radians(arm[0]), math.radians(arm[1]))
        if f is not None: R['bigarm'].keyframe_insert('rotation_euler', frame=f)
    if sarm is not None:
        R['smallarm'].rotation_euler = (0, -math.radians(sarm[0]), math.radians(sarm[1]))
        if f is not None: R['smallarm'].keyframe_insert('rotation_euler', frame=f)
    if tail is not None:
        R['tail'].rotation_euler = (0, math.radians(tail), 0)
        if f is not None: R['tail'].keyframe_insert('rotation_euler', frame=f)
    if bigvis is not None:
        for o in R['bigarm'].children_recursive:
            o.hide_render = not bigvis; o.hide_viewport = not bigvis
            if f is not None: o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    if smallscale is not None:
        R['smallarm'].scale = (smallscale,) * 3
        if f is not None: R['smallarm'].keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------ goby with whole-body bend
def goby(name='goby', loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, dorsal_up=1.0):
    """the look-board goby merged into ONE mesh (fins + eyes included) so a single bend deforms it as one body:
    no parts can drift apart on a thrash (SimpleDeform limits are per object)"""
    import bmesh
    G = C.goby(name + '_src', loc=(0, 0, 0), dorsal_up=dorsal_up)
    for o in G['objs']:
        if o.type != 'MESH': continue
        ink = o.modifiers.get('ink')
        if ink: ink.show_render = ink.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in G['objs']:
        if o.type != 'MESH': continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        for i, m in enumerate(me.materials):
            if m and m.name.startswith('ink'): me.materials[i] = me.materials[0]
        p = bpy.data.objects.new(name + '_part', me); bpy.context.scene.collection.objects.link(p); parts.append(p)
    for o in list(G['objs']) + [G['root']]: bpy.data.objects.remove(o, do_unlink=True)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    body = parts[0]; body.name = name + '_body'; me = body.data
    for p in me.polygons: p.use_smooth = True
    root = _group(name, loc); root.rotation_euler = rot; root.scale = (scale,) * 3
    body.parent = root
    org = bpy.data.objects.new(name + '_bend', None); bpy.context.scene.collection.objects.link(org)
    org.parent = root; org.location = (1.8, 0, 0)
    m = body.modifiers.new('bend', 'SIMPLE_DEFORM'); m.deform_method = 'BEND'; m.deform_axis = 'Z'; m.origin = org; m.angle = 0.0
    outline(body, 0.035)
    return dict(root=root, objs=[body], ground=-1.3, bend=[m], org=org)

def goby_bend(G, deg, f=None):
    for m in G['bend']:
        m.angle = math.radians(deg)
        if f is not None: m.keyframe_insert('angle', frame=f)

# ------------------------------------------------------------------ snake eel on a curve
def path_curve(name, pts):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.hide_render = True
    return o

def eel(name, curve, length=96.0, r=1.55):
    """straight eel from x=-length (tail) to x=0 (snout base), deformed along `curve`. Key root.location.x (slide along the curve).
    Lower jaw is its own mesh with an 'open' shape key (0..1 = 0..32 deg)"""
    n = 14; pts = []; radii = []
    for i in range(n):
        t = i / (n - 1); pts.append((-length + length * t, 0, 0))
        radii.append(max(0.12, r * min(1.0, (t / 0.25) ** 0.6 * 0.9 + 0.1)) if t < 0.25 else r)
    pts += [(2.2, 0, 0.1), (3.6, 0, 0.05), (4.6, 0, -0.1)]; radii += [(r * 0.85, r * 0.8), (r * 0.5, r * 0.42), (0.22, 0.2)]
    E = C.eel_mat(length + 4.6)
    root = _group(name)
    body = tube(name + '_body', pts, radii, E, ring=28, sub=4, ink=0.12); body.parent = root
    objs = [body]
    side = Vector((0, 1, 0))
    for s in (1, -1):
        for o in eye('%s_eye%d' % (name, s), (1.9, 0.98 * s, 0.82), 0.42, look=(0.6, s, 0.1), iris='#d9c75a', ink=0.04): o.parent = root; objs.append(o)
        nb = Vector((4.2, 0.18 * s, -0.2))
        o = tube('%s_nost%d' % (name, s), [tuple(nb), tuple(nb + Vector((0.08, 0, -0.38)))], [0.09, 0.07], toon('eel_nost', '#efe39b'), ring=8, subsurf=0, ink=0.02); o.parent = root; objs.append(o)
    # mouth interior + lower jaw (hinge under the eye)
    inside = ball(name + '_mouthin', (2.4, 0, -0.55), (2.0, 0.8, 0.28), toon('eel_mouthin', '#7a2c34'), seg=24); inside.parent = root; objs.append(inside)
    jaw = tube(name + '_jaw', [(0.4, 0, -0.9), (1.8, 0, -0.95), (3.2, 0, -0.85), (4.2, 0, -0.62)], [(1.25, 0.42), (1.05, 0.36), (0.65, 0.26), (0.2, 0.1)], E, ring=20, ink=0.06)
    jaw.parent = root; objs.append(jaw)
    sk = jaw.shape_key_add(name='basis'); sk2 = jaw.shape_key_add(name='open', from_mix=False)
    hz = Vector((0.4, 0, -0.55)); a = math.radians(-32)
    for v in sk2.data:
        p = v.co - hz; v.co = hz + Vector((p.x * math.cos(a) - p.z * math.sin(a), p.y, p.x * math.sin(a) + p.z * math.cos(a)))
    for o in objs:
        if o.type != 'MESH': continue
        m = o.modifiers.new('path', 'CURVE'); m.object = curve; m.deform_axis = 'POS_X'
        o.modifiers.move(o.modifiers.find('path'), 0)
    return dict(root=root, body=body, jaw=jaw, objs=objs, curve=curve, length=length)

def eel_pose(E, slide=None, jaw=None, f=None):
    if slide is not None:
        E['root'].location.x = slide
        if f is not None: E['root'].keyframe_insert('location', index=0, frame=f)
    if jaw is not None:
        kb = E['jaw'].data.shape_keys.key_blocks['open']; kb.value = jaw
        if f is not None: kb.keyframe_insert('value', frame=f)
