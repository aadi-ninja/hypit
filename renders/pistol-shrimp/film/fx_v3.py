# Animatic v3 FX that need the baked cast (exec'd from animatic.py before cam_v2.py):
#   note 4: the goby's droppings are big, dark and clear; she picks each one up with her small claw and eats it.
#           Her digging stirs up WORMS; the goby swims down and eats one.
#   note 7: "she lets it break off at the joint": x-ray (her shell turns see-through blue glass, the joint glows orange).
def _R(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def spos(t, loc):
    p, y, pi_, ro = ST.sample(t); return p + _R(y) @ Vector(loc)
def gpos(t, loc):
    p, y, pi_, ro = GT.sample(t); return p + _R(y) @ Vector(loc)
# ---- droppings (3 dark pellets in front of her; each goes to her mouth)
DM = toon('dropping', '#4a2e1a')
PELLETS = []
for i, (fwd, side, tp) in enumerate(((2.9, 0.7, 72.85), (3.2, -0.2, 73.3), (2.8, -0.9, 73.75))):
    g0 = spos(72.75, (fwd, side, 0)); g0.z = H(g0.x, g0.y) + 0.18
    d = P.ball('dropping%d' % i, (0, 0, 0), (0.42, 0.24, 0.22), DM, ink=0.025, seg=16)
    d.rotation_euler = (0, 0, math.radians(30 * i)); d.location = g0; PELLETS.append((g0.copy(), tp))
    for t, p in ((0.0, g0), (tp, g0), (tp + 0.22, spos(tp + 0.22, (2.5, -0.35, -0.05))), (tp + 0.4, spos(tp + 0.4, (2.35, 0.0, -0.1)))):
        d.location = p; d.keyframe_insert('location', frame=F(t))
    key_scale(d, [(0.0, 0.001), (71.7, 0.001), (71.9, 1.0), (tp + 0.3, 1.0), (tp + 0.45, 0.001)])
    sp(tp, sarm=(10, -30)); sp(tp + 0.22, sarm=(-30, 10)); sp(tp + 0.4, sarm=(-6, -12))
# ---- worms stirred up by her digging; the goby eats one
WM = toon('worm', '#ef8fa4')
EAT_T = 75.5
mouth = gpos(EAT_T, (3.6, 0, 0.2))
WORMS = []
for i, (dx, dy) in enumerate(((0.0, 0.0), (1.6, 0.9), (-1.4, 1.2))):
    base = Vector((mouth.x + dx, mouth.y + dy, 0)); base.z = H(base.x, base.y)
    w = tube('worm%d' % i, [(0, 0, 0), (0.12, 0, 0.35), (-0.1, 0, 0.7), (0.08, 0, 1.05), (0, 0, 1.3)], [0.15, 0.15, 0.14, 0.13, 0.1], WM, ring=10, subsurf=0, ink=0.03)
    w.location = base + Vector((0, 0, -1.4)); w.keyframe_insert('location', frame=F(74.3))
    w.location = base + Vector((0, 0, -0.1)); w.keyframe_insert('location', frame=F(74.75))
    t = 74.75; k = 0
    while t < 76.6:
        w.rotation_euler = (math.radians(14 * (1 if k % 2 else -1)), math.radians(10 * (1 if k % 2 == 0 else -1)), 0); w.keyframe_insert('rotation_euler', frame=F(t)); t += 0.14; k += 1
    if i == 0:      # eaten: up into his mouth
        for t, p in ((EAT_T - 0.2, base + Vector((0, 0, -0.1))), (EAT_T, mouth + Vector((0, 0, -0.9)))): w.location = p; w.keyframe_insert('location', frame=F(t))
        key_scale(w, [(0.0, 1.0), (EAT_T, 1.0), (EAT_T + 0.12, 0.001)])
    else:           # the others wriggle back down
        w.location = base + Vector((0, 0, -0.1)); w.keyframe_insert('location', frame=F(76.4)); w.location = base + Vector((0, 0, -1.5)); w.keyframe_insert('location', frame=F(76.9))
    WORMS.append(w)
    vis([w], 0.0, False); vis([w], 74.3, True); vis([w], 77.0, False)
WORM_PT = Vector((mouth.x, mouth.y, H(mouth.x, mouth.y)))
# ---- x-ray at the joint (99.85-100.75): every shrimp material mixes into see-through blue glass, the joint glows
XR = (99.9, 101.25)                                       # v5: longer, the break shown slowly
smeshes = [o for o in RS.children_recursive if o.type == 'MESH']
done = {}
for o in smeshes:
    for i, m in enumerate(o.data.materials):
        if m is None or m.name.startswith('ink') or 'hood' in m.name: continue
        if m.name not in done:
            c = m.copy(); c.name = 'xr_' + m.name; nt = c.node_tree
            out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
            if not out.inputs[0].links: done[m.name] = c; continue
            src = out.inputs[0].links[0].from_socket
            em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb('#8fd6ff'); em.inputs[1].default_value = 1.0
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeMixShader'); gl.inputs[0].default_value = 0.35
            nt.links.new(tr.outputs[0], gl.inputs[1]); nt.links.new(em.outputs[0], gl.inputs[2])
            mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(src, mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
            for t, v in ((0.0, 0.0), (XR[0], 0.0), (XR[0] + 0.15, 1.0), (XR[1] - 0.15, 1.0), (XR[1], 0.0)):
                mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert('default_value', frame=F(t))
            try: c.surface_render_method = 'BLENDED'
            except Exception: pass
            done[m.name] = c
        o.data.materials[i] = done[m.name]
sc.frame_set(Fi(99.9)); bpy.context.view_layer.update()
jw = S['bigclaw'].matrix_world.translation.copy()
jg = P.ball('jointglow', (0, 0, 0), (0.42, 0.42, 0.42), toon('jointglow', '#ff8a2a', emit=True), seg=20)
jg.parent = RS; jg.matrix_parent_inverse = Matrix.Identity(4); jg.location = RS.matrix_world.inverted() @ jw
key_scale(jg, [(0.0, 0.001), (XR[0] + 0.1, 0.001), (XR[0] + 0.2, 1.0), (100.2, 1.4), (100.45, 1.0), (100.65, 1.5), (CLAW_OFF, 1.8), (XR[1], 0.001)])
JOINT_W = jw
