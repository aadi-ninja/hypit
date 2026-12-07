# Look board, set tiles (9:16): blender -b --factory-startup --python build_sets.py -- OUT samples MODE [res_x]
#   MODE: day | sunset | storm | drought | acacia | water | night | xray
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); SAMPLES = int(argv[1]); MODE = argv[2]; RX = int(argv[3]) if len(argv) > 3 else 720
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, desert, look, sky
from common import toon, outline, prim
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector
sc = bpy.context.scene
so = desert.setup_scene(SAMPLES, res=(RX, int(RX * 16 / 9)))
cd = bpy.data.cameras.new('cam'); cd.lens = 35; cd.clip_start = 0.01; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
V = []
def shot(fn, loc, tgt, lens=35): V.append((fn, Vector(loc), Vector(tgt), lens))
def furred(rigname, kind):
    m = bpy.data.materials['zone_%s_body' % rigname]
    if kind == 'camel': look.fur(m, along=26, across=80, dark=(0.82, 0.8, 0.84), light=(1.1, 1.08, 1.04))
    else: look.fur(m, along=30, across=90, dark=(0.8, 0.78, 0.82), light=(1.1, 1.08, 1.04))
BODIES = []
def mk_camel(nm, pos, head=0.0, mood='calm'):
    r = cast.camel(nm); set_rest(r, pos, head); furred(nm, 'camel'); BODIES.append(nm + '_body'); cast.set_mood(r, mood); return r
def mk_anc(nm, pos, head=0.0, mood='calm'):
    r = cast.ancestor(nm); set_rest(r, pos, head); furred(nm, 'anc'); BODIES.append(nm + '_body'); set_expression(r, mood); return r
import motion
def pose(r, bone, down=0.0):
    """pitch a bone's tail down (+) or up (-) by `down` radians, using the rig's calibrated pitch sign"""
    sg = motion.info(r)['pitch'][bone]; pb = r.pose.bones[bone]; pb.rotation_euler = (sg * down * 1.0, 0, 0)

if MODE in ('day', 'sunset', 'storm', 'drought', 'acacia', 'water', 'night'):
    G = desert.build_dunes(plain=MODE in ('drought',))
    desert.rock_outcrop((-38, 70, 0), 6.0)
if MODE == 'day':
    desert.sun_disc((60, 260, 120), 4.0)
    a = mk_anc('anc', (0.0, 0.0, -0.015), math.radians(25), 'scared')               # feet pushed into the hot sand
    shot('S1_sahara_wide', (1.2, -6.5, 1.6), (0.2, 6.0, 1.2), 26)
    shot('S2_hot_sand_low', (1.0, -1.25, 0.2), (0.12, 0.0, 0.22), 30)
    c = mk_camel('camel', (5.5, 4.0, 0.0), math.radians(160))
    shot('S3_camel_day', (3.2, -2.6, 1.3), (5.2, 3.8, 1.7), 30)
    for o in [c] + list(c.children_recursive):                    # the camel only appears in its own tile (frame 12)
        if o.type == 'MESH' and not o.get('rib'):
            o.hide_render = True; o.keyframe_insert('hide_render', frame=10); o.hide_render = False; o.keyframe_insert('hide_render', frame=12)
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
elif MODE == 'sunset':
    sky.set_state('desert_sunset'); so.rotation_euler = (math.radians(80), 0, math.radians(170)); so.data.color = (1.0, 0.72, 0.5); so.data.energy = 3.2
    desert.grade_set((1.0, 0.8, 0.72)); desert.sun_disc((-40, 300, 22), 5.0)
    desert.acacia((-7.0, 9.0, G(-7.0, 9.0)), h=4.2, R_=3.2, seed=4)
    c = mk_camel('camel', (0.0, 2.0, 0.0), math.radians(-10), 'happy')
    shot('S4_sunset_dunes', (3.5, -7.5, 1.1), (-1.0, 6.0, 2.2), 26)
elif MODE == 'night':
    sky.set_state('desert_night'); so.data.color = (0.6, 0.7, 1.0); so.data.energy = 1.6; so.rotation_euler = (math.radians(55), 0, math.radians(30))
    desert.grade_set((0.55, 0.62, 0.9), mixcol=('#2b4a8c', 0.62))
    sky.build('stars', loc=(0, 280, 70), size=6.0, n=120)
    m = sky.build('moon', loc=(-60, 270, 95), size=4.0)
    c = mk_camel('camel', (0.0, 1.0, 0.0), math.radians(-20), 'sleepy')
    desert.grade_set((0.72, 0.78, 1.0), only=('zone_camel', 'camel', 'tuft', 'wool', 'lid', 'brow'))
    shot('S5_cold_night', (3.2, -6.5, 1.0), (0.0, 4.0, 2.4), 26)
elif MODE == 'storm':
    sky.set_state('sandstorm'); so.data.energy = 3.0; so.data.color = (1.0, 0.82, 0.62)
    desert.grade_set((0.97, 0.86, 0.74)); desert.sandstorm(y=48.0)
    c = mk_camel('camel', (1.0, 1.0, 0.0), math.radians(-60), 'scared')
    shot('S6_sandstorm', (4.5, -6.5, 1.1), (0.0, 8.0, 4.8), 24)
elif MODE == 'drought':
    so.data.energy = 4.2; desert.grade_set((1.03, 0.97, 0.9))
    desert.dry_shrubs(n=40, dead=True, ring=(2.5, 24.0), seed=3)
    c = mk_camel('camel', (0.0, 0.0, 0.0), math.radians(20), 'sleepy')
    cast.set_hunger(c, 1.0); cast.set_hump(c, 1.0)
    pose(c, 'neck', 0.25); pose(c, 'neck2', 0.15)
    shot('S7_drought', (5.5, -6.0, 1.4), (0.6, 0.5, 1.4), 30)
elif MODE == 'acacia':
    desert.acacia((2.6, 1.2, 0.0), h=4.6, R_=3.2, seed=2)
    c = mk_camel('camel', (0.0, 0.0, 0.0), math.radians(10), 'determined')
    pose(c, 'neck', -0.55); pose(c, 'neck2', -0.35)
    shot('S8_acacia', (1.0, -9.0, 2.2), (1.6, 1.0, 2.6), 28)
    BR = Vector((2.4, -2.2, 3.2)); n0 = set(bpy.data.objects.keys()); desert.thorn_branch(BR, length=1.1)
    for nm in set(bpy.data.objects.keys()) - n0:          # the close-up branch exists only in its own tile
        o = bpy.data.objects[nm]; o.hide_render = True; o.keyframe_insert('hide_render', frame=10); o.hide_render = False; o.keyframe_insert('hide_render', frame=11)
    shot('S9_thorns_close', BR + Vector((0.55, -1.25, -0.15)), BR + Vector((0.55, 0, 0.0)), 40)
elif MODE == 'water':
    desert.waterhole((2.6, 0.6, 0.0)); desert.dry_shrubs(n=10, ring=(5, 14), seed=21)
    c = mk_camel('camel', (0.0, 0.0, 0.0), math.radians(5), 'happy')
    pose(c, 'neck', 0.75); pose(c, 'neck2', 0.45); pose(c, 'head', 0.3)
    shot('S10_waterhole', (3.8, -5.5, 1.6), (1.6, 0.6, 1.0), 30)
elif MODE == 'xray':
    sky.STATES['xray'] = ('#fde7c4', '#6fb9ee', 0.0); sky.set_state('desert')
    G = desert.build_dunes(plain=True)
    # (1) glass hump: the hump wall turns to glass on the camera side, showing creamy-yellow fat lobes inside (aadi ref 08, fat only)
    c = mk_camel('camel', (0.0, 0.0, 0.0), 0.0)
    body = bpy.data.objects['camel_body']; GL = bpy.data.materials.new('glass'); GL.use_nodes = True; nt = GL.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.85, 0.95, 1.0, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.12
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: GL.surface_render_method = 'BLENDED'
    except Exception: GL.blend_method = 'BLEND'
    body.data.materials.append(GL); gi = len(body.data.materials) - 1
    for pl in body.data.polygons:
        cx, cy, cz = pl.center
        if cy < -0.02 and cz > 0.93 and -0.33 < cx < 0.36: pl.material_index = gi
    from rigbase import blob_mesh
    fat = blob_mesh('humpfat', [('ell', (0.0, 0, 1.03), (0.285, 0.125, 0.175)), ('ell', (0.02, 0, 1.165), (0.175, 0.095, 0.105)), ('ell', (0.04, 0, 1.25), (0.085, 0.055, 0.04))], 0.006)
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(fat.data); _bm.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.97], context='VERTS'); bm.to_mesh(fat.data); bm.free()
    FM = toon('humpfat', '#f5cf6a'); fat.data.materials.append(FM)
    look.speckle(FM, scale=16.0, dark=(0.74, 0.62, 0.42), light=(1.12, 1.1, 1.05))     # lobes of packed fat (voronoi cells)
    fat.matrix_world = c.matrix_world.copy(); outline(fat, 0.004)
    lab = None
    shot('S11_hump_fat_xray', (0.3, -5.2, 2.2), (0.05, 0, 2.0), 35)
    # (2) blood: a vein cut open (side view), round cells jammed vs flat ovals sliding in a line (ref 11)
    VX = 40.0; VZ = 60.0
    VE = toon('veinwall', '#c94a4a'); VI = toon('veinin', '#f0a8a0'); PL = toon('plasma', '#f6d3c2', emit=True)
    TIS = toon('tissue', '#7a1f2a', emit=True)
    prim('plane', 'tissue_bg', (VX, 1.2, VZ), (30.0, 30.0, 1.0), TIS, rot=(math.radians(90), 0, 0))
    prim('plane', 'vein_bg', (VX, 0.35, VZ), (6.0, 0.5, 1.0), VI, rot=(math.radians(90), 0, 0))
    for zz in (VZ - 0.5, VZ + 0.5):
        w = prim('cylinder', 'vein_wall', (VX, 0.0, zz), (0.07, 0.07, 6.0), VE, rot=(0, math.radians(90), 0)); outline(w, 0.01)
    RC = toon('rbc', '#d8343a'); RCd = toon('rbcdip', '#a51f2a')
    rnd = random.Random(5)
    for k in range(26):     # left: round discs piled up and jammed (thick blood)
        x = VX - 3.2 + rnd.uniform(0, 2.7); z = VZ + rnd.uniform(-0.3, 0.3)
        rot = (math.radians(90) + rnd.uniform(-0.35, 0.35), rnd.uniform(-0.4, 0.4), 0)
        d = prim('cylinder', 'rbc_round', (x, -0.05 + rnd.uniform(-0.08, 0.08), z), (0.19, 0.19, 0.05), RC, rot=rot, vertices=28)
        bev = d.modifiers.new('b', 'BEVEL'); bev.width = 0.035; bev.segments = 3; outline(d, 0.008)
        dp = prim('cylinder', 'rbc_dip', (0, 0, 0), (0.09, 0.09, 0.052), RCd, vertices=20); dp.parent = d; dp.scale = (0.47, 0.47, 1.02)
    for k in range(7):      # right: flat ovals in single file, sliding through
        x = VX + 0.6 + k * 0.42; z = VZ + 0.04 * math.sin(k)
        d = prim('cylinder', 'rbc_oval', (x, -0.05, z), (0.2, 0.1, 0.03), RC, rot=(math.radians(90), 0, 0), vertices=28)
        bev = d.modifiers.new('b', 'BEVEL'); bev.width = 0.02; bev.segments = 3; outline(d, 0.008)
        dp = prim('cylinder', 'rbc_dip', (0, 0, 0), (1, 1, 1), RCd, vertices=20); dp.parent = d; dp.scale = (0.55, 0.4, 1.05)
    shot('S12_blood_vein', (VX, -4.2, VZ), (VX, 0, VZ), 35)
mk = [b for b in BODIES]
if mk: look.pass2(bodies=tuple(mk))
desert.black_ink()
sc.frame_set(1)
for i, (fn, loc, tgt, lens) in enumerate(V):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=3.4)
for i, (fn, *_r) in enumerate(V):
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('SETS DONE', flush=True)
