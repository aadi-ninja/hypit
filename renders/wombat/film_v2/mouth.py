# A real opening mouth for the dingo (aadi, animatic v2 note 19: "build the mouth of the dingo first").
# The library canine's jaw bone only had soft, smeared weights, so opening it stretched the muzzle like goo.
# Here the muzzle skin is cut along the lip line: everything under the cut (in front of the mouth corner) becomes a rigid
# lower jaw on the jaw bone, the corners stay joined with a short stretchy web, and the opening shows a dark mouth with a
# tongue, gums and two rows of teeth (big canines). Closed, the dingo looks exactly as before.
#   rebuild(rig, body) -> dict(teeth=[...], parts=[...])   (rig at rest, before any animation)
import bpy, bmesh, math
from mathutils import Vector as V, Matrix
import common

# rest-space numbers for the 'dingo' preset (canine.py, scale 0.92 on the rig; mesh coords are pre-scale)
CORNER_X = 0.688          # mouth corner: in front of it the lips part
WEB_X = 0.672             # behind the corner: the cheek web ramps from head to jaw
def lip_z(x):             # the closed lip line, mouth corner -> under the nose
    return 0.684 + 0.07 * max(0.0, x - 0.665)        # a little higher than v1: a thicker lower jaw

def _set_only(v, groups, gi_keep, w=1.0, deform=None):
    for g in list(v.groups):
        if g.group != gi_keep: g.weight = 0.0
    return

def rebuild(rig, body):
    me = body.data
    # the jaw hinges at the mouth corner (the library bone pivoted back in the throat, so the jaw joint dropped low)
    vl = bpy.context.view_layer; prev = vl.objects.active
    for o_ in bpy.context.selected_objects: o_.select_set(False)
    vl.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    eb = rig.data.edit_bones['jaw']; eb.head = V((CORNER_X - 0.012, 0.0, lip_z(CORNER_X) - 0.002))
    bpy.ops.object.mode_set(mode='OBJECT'); rig.select_set(False); vl.objects.active = prev
    gj = body.vertex_groups['jaw']; gh = body.vertex_groups['head']
    # 1) cut the head region along the lip line so the split runs on clean edges
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    region = [f for f in bm.faces if f.calc_center_median().x > WEB_X - 0.03]
    geom = list({e for f in region for e in f.edges}) + list({v for f in region for v in f.verts}) + region
    p0 = V((0.70, 0.0, lip_z(0.70))); nrm = V((-0.075, 0.0, 1.0)).normalized()
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=nrm, dist=0.0006)
    cut_edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    # 2) split the lips apart in front of the corner
    split = [e for e in cut_edges if min(v.co.x for v in e.verts) > CORNER_X and not e.is_boundary]
    bmesh.ops.split_edges(bm, edges=split)
    # 3) weights: under the lip line and in front of the corner -> jaw only; the corner web ramps; nothing else follows the jaw
    for v in bm.verts:
        w = v[dl]
        under = (v.co - p0).dot(nrm) < 0.0004
        if v.co.x > WEB_X and under and abs(v.co.y) < 0.13:
            # which side of the cut does it belong to? verts exactly on the cut: decide by the faces they use
            if abs((v.co - p0).dot(nrm)) < 0.0006 and v.co.x > CORNER_X:
                fz = [f.calc_center_median() for f in v.link_faces]
                if fz and sum((c - p0).dot(nrm) for c in fz) / len(fz) > 0: under = False
        if v.co.x > WEB_X and under and abs(v.co.y) < 0.13:
            k = 1.0 if v.co.x >= CORNER_X else (v.co.x - WEB_X) / (CORNER_X - WEB_X)
            k = k * k * (3 - 2 * k)
            for gi in list(w.keys()): del w[gi]
            w[gj.index] = k
            if k < 1.0: w[gh.index] = 1.0 - k
        elif gj.index in w:
            jw = w[gj.index]; del w[gj.index]; w[gh.index] = w.get(gh.index, 0.0) + jw
    # faces that still join the two lips (the nose tip) would stretch like goo: drop them
    def jw(v): return v[dl].get(gj.index, 0.0)
    goo = [f for f in bm.faces if f.calc_center_median().x > CORNER_X and max(jw(v) for v in f.verts) > 0.99 and min(jw(v) for v in f.verts) < 0.01]
    bmesh.ops.delete(bm, geom=goo, context='FACES')
    # the lip rim (both copies of the cut line), used to cap the palate and the jaw floor so you never look inside the skin
    RIM = {'head': [], 'jaw': []}
    for v in bm.verts:
        if v.is_boundary and v.co.x > CORNER_X - 0.004 and abs((v.co - p0).dot(nrm)) < 0.0012:
            RIM['jaw' if jw(v) > 0.5 else 'head'].append(v.co.copy())
    bm.to_mesh(me); bm.free(); me.update()

    # the inside of the skin (cheeks seen through the open mouth) reads as dark mouth, never as orange fur
    for m in me.materials:
        if m is None or not m.use_nodes or m.name.startswith('ink') or 'backface_dark' in m.node_tree.nodes: continue
        nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output] or [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
        if not out or not out[0].inputs[0].links: continue
        out = out[0]; src = out.inputs[0].links[0].from_socket
        geo = nt.nodes.new('ShaderNodeNewGeometry'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.06, 0.012, 0.018, 1)
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.name = 'backface_dark'
        nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    # 4) the inside of the mouth, teeth and tongue (rigid parts on the head / jaw bones)
    def attach(o, bone):
        b = rig.data.bones[bone]
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
        o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    DARK = common.toon('dingo_mouth', '#5a1e2b'); PAL = common.toon('dingo_palate', '#8a3446'); GUM = common.toon('dingo_gum', '#c9646a'); TONG = common.toon('dingo_tongue', '#c9587a')
    TOOTH = common.toon('dingo_tooth', '#fbf7ee', emit=True)
    parts = []; teeth = []
    # the dark mouth: a closed bag between the lips; its top skin follows the head, its bottom the jaw, so opening the jaw
    # stretches it into a dark wedge (you never see through the mouth)
    bm = bmesh.new(); ring = []
    xs = [WEB_X + 0.004 + (0.705 - WEB_X - 0.004) * k / 6 for k in range(7)]      # only the cheek corner: the front of the mouth is an open GAP
    for x in xs:
        hw = 0.5 * (0.006 + 0.03 * min(1.0, (0.835 - x) / 0.07)) * (0.35 + 0.65 * min(1.0, max(0.0, (x - WEB_X) / 0.05)))   # inside the lips, never wider
        z = lip_z(x)
        ring.append([bm.verts.new((x, -hw, z + 0.003)), bm.verts.new((x, hw, z + 0.003)), bm.verts.new((x, hw, z - 0.003)), bm.verts.new((x, -hw, z - 0.003))])
    for a_, b_ in zip(ring[:-1], ring[1:]):
        for k in range(4): bm.faces.new((a_[k], b_[k], b_[(k + 1) % 4], a_[(k + 1) % 4]))
    bm.faces.new(list(reversed(ring[0]))); bm.faces.new(ring[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb = bpy.data.meshes.new('dmouth_bag'); bm.to_mesh(mb); bm.free(); mb.materials.append(DARK)
    bag = bpy.data.objects.new('dmouth_bag', mb); bpy.context.scene.collection.objects.link(bag); bag.parent = rig
    vgh = bag.vertex_groups.new(name='head'); vgj = bag.vertex_groups.new(name='jaw')
    for v in mb.vertices:
        top = v.co.z > lip_z(v.co.x)
        k = 1.0 if v.co.x >= CORNER_X else max(0.0, (v.co.x - WEB_X) / (CORNER_X - WEB_X))
        if top: vgh.add([v.index], 1.0, 'REPLACE')
        else:
            vgj.add([v.index], k, 'REPLACE')
            if k < 1: vgh.add([v.index], 1 - k, 'REPLACE')
    am = bag.modifiers.new('arm', 'ARMATURE'); am.object = rig; parts.append(bag)
    tng = common.prim('uv_sphere', 'dmouth_tongue', (0.75, 0, lip_z(0.75) - 0.0005), (0.075, 0.025, 0.008), TONG, segments=24, ring_count=12); attach(tng, 'jaw'); parts.append(tng)
    # gums along both lips + teeth: incisors at the front, a big canine on each side, small cheek teeth behind
    def row(upper):
        bone = 'head' if upper else 'jaw'; out = []
        for s in (-1, 1):
            xs = [0.826, 0.816, 0.797, 0.781, 0.767, 0.753, 0.739, 0.725, 0.711]   # 2 incisors, the long canine, a row of small cheek teeth
            for i, x in enumerate(xs):
                y = s * (0.006 + 0.026 * min(1.0, (0.835 - x) / 0.07)) * ((0.66 if upper else 0.6) if i == 2 else (0.84 if upper else 0.74))   # canines tucked in: hidden when the mouth is shut
                z = lip_z(x) + (0.0025 if upper else -0.0025)
                big = (i == 2)
                h = (0.026 if upper else 0.022) if big else (0.006 if i < 2 else 0.0065)
                r = (0.0072 if big else (0.0028 if i < 2 else 0.0036))
                kind = 'cone' if big or i >= 3 else 'cylinder'
                c = common.prim(kind, 'dtooth', (x, y, z - h * 0.55 if upper else z + h * 0.55), (r, r * (1.0 if big else 0.8), h * 0.55), TOOTH,
                                rot=((math.pi if upper else 0.0) + s * (0.1 if big else 0.0), (-0.12 if upper else 0.12) if big else 0.0, 0), vertices=10)
                attach(c, bone); common.outline(c, 0.0008); out.append(c)
        return out
    teeth = row(True) + row(False)
    LIP = common.toon('dingo_lip', '#151112', emit=True)
    for bone, pts in RIM.items():                                  # black lips (a real dingo's lip edge is black)
        for side in (1, -1):
            sp_ = sorted([p for p in pts if p.y * side >= 0], key=lambda p: p.x)
            if len(sp_) < 3: continue
            cv = bpy.data.curves.new('dlip', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.002; cv.bevel_resolution = 2
            spl = cv.splines.new('POLY'); spl.points.add(len(sp_) - 1)
            for k_, p in enumerate(sp_): spl.points[k_].co = (p.x, p.y, p.z, 1)
            cv.materials.append(LIP); lo_ = bpy.data.objects.new('dlip', cv); bpy.context.scene.collection.objects.link(lo_); attach(lo_, bone); parts.append(lo_)
    for bone, pts in RIM.items():                                  # pink gums just inside the black lips (like the photo)
        for side in (1, -1):
            sp_ = sorted([p for p in pts if p.y * side >= 0], key=lambda p: p.x)
            if len(sp_) < 3: continue
            cv = bpy.data.curves.new('dgum', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.0034; cv.bevel_resolution = 2
            spl = cv.splines.new('POLY'); spl.points.add(len(sp_) - 1)
            dz = -0.0045 if bone == 'head' else 0.0045
            for k_, p in enumerate(sp_): spl.points[k_].co = (p.x, p.y * 0.8, p.z + dz, 1)
            cv.materials.append(GUM); go_ = bpy.data.objects.new('dgum', cv); bpy.context.scene.collection.objects.link(go_); attach(go_, bone); parts.append(go_)
    for bone, pts in RIM.items():                                  # dark palate (head) and jaw-floor (jaw) caps, rigid: nothing stretches
        if len(pts) < 6: continue
        L_ = sorted([p for p in pts if p.y >= 0], key=lambda p: p.x); R_ = sorted([p for p in pts if p.y < 0], key=lambda p: -p.x)
        ring_ = L_ + R_; dz = 0.0015 if bone == 'head' else -0.0015
        bm = bmesh.new(); vs = [bm.verts.new((p.x, p.y * 0.9, p.z + dz)) for p in ring_]
        cen = bm.verts.new((sum(p.x for p in ring_) / len(ring_), 0.0, sum(p.z for p in ring_) / len(ring_) + dz))
        for i in range(len(vs)): bm.faces.new((cen, vs[i], vs[(i + 1) % len(vs)]))
        mc = bpy.data.meshes.new('dmouth_cap'); bm.to_mesh(mc); bm.free(); mc.materials.append(PAL if bone == 'head' else DARK)
        cap = bpy.data.objects.new('dmouth_cap_' + bone, mc); bpy.context.scene.collection.objects.link(cap); attach(cap, bone); parts.append(cap)
    # everything is placed in rest-mesh space: put them under the rig the same way the body is (the body has identity parenting)
    return dict(teeth=teeth, parts=parts)
