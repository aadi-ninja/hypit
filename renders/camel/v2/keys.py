# Camel v2 (Lockopia rebuild), gate KEY: one still per upgrade beat on the approved look v3 (real rigged camel, toon2 ink).
#   blender -b --factory-startup --python keys.py -- OUT [res=1080] [samples=16] [only=K01,K05]
# Writes OUT/<key>.png + OUT/<key>.json (caption, red label + its 2D anchor) for post_keys2.py.
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in (HERE, os.path.join(R, 'camel', 'src'), os.path.join(R, 'library', 'motion'), os.path.join(R, 'library'), os.path.join(R, 'wombat', 'src'), os.path.join(R, 'beaver-v3', 'src')): sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 1080)); SAMPLES = int(OPT.get('samples', 16))
ONLY = OPT['only'].split(',') if 'only' in OPT else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=False, mul=1.0, dark=0.74)
import desert, toon2, camel2, pose2, fx, sky
from lib3 import key_outlines, toon, outline, prim
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
desert.SAND = '#f6dcb0'; desert.SAND_FAR = '#f9e6c6'
so = desert.setup_scene(SAMPLES, res=(RES, RES * 16 // 9))
SUN_ROT = (math.radians(50), 0, math.radians(-35))
so.rotation_euler = SUN_ROT; so.data.angle = math.radians(0.6); so.data.energy = 4.2
desert.PAD[:] = [24.0, 8.0]; desert.build_dunes()
for o in bpy.data.objects:
    if o.name.startswith('dunes'):
        for md in list(o.modifiers):
            if md.type == 'SOLIDIFY': o.modifiers.remove(md)
desert.acacia((-6.0, 9.0, desert.G(-6.0, 9.0)), h=4.2, R_=3.2, seed=4); desert.dry_shrubs(n=18, ring=(4, 22), seed=5)
for o in [o for o in bpy.data.objects if o.name.startswith(('fgpatch', 'fgridge', 'Icosphere'))]: bpy.data.objects.remove(o, do_unlink=True)
toon2.quiet(('shrub', 'leaf', 'bush', 'acacia', 'canopy', 'green'), 0.4, 0.9)
toon2.decals((4.0, 1.0), 9.0, n=1400, G=desert.G); toon2.grass_tufts((4.0, 1.0), 10.0, n=90, G=desert.G)
desert.waterhole((7.5, 6.0, 0.0), rx=2.2, ry=1.4)
BASE = set(bpy.data.objects)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
BASE.add(cam)
TOON = dict(val=1.55, sat=1.6, hue=0.49, cuts=(0.9, 1.6), shadow_tint=(0.6, 0.45, 0.55), mid=0.88, light=1.05)
ANC = dict(leg=0.6, neck=0.5, hump=0.0, muzzle=0.8, foot=0.6)

def camel(nm, col, pos, heading, size, stage, clip='WalkCycle', frame=1, coat=False, pose=None, eyes=True):
    root, arm, meshes = camel2.load_camel(nm, col, keep_coat=coat)
    if eyes: camel2.eye_kit(arm, meshes[0], nm, col)
    for m in meshes[1:]:                       # the fleece shell: flat light tan, toon + ink give the lumps
        for mt in m.data.materials:
            for n in mt.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    for l in list(n.inputs['Base Color'].links): mt.node_tree.links.remove(l)
                    n.inputs['Base Color'].default_value = (0.36, 0.25, 0.15, 1)
                    for l in list(n.inputs['Alpha'].links): mt.node_tree.links.remove(l)
    root.scale = tuple(v * size for v in root.scale); camel2.turn(root, heading); root.location = Vector(pos)
    camel2.set_stage(root, arm, meshes[0], **stage)
    arm.animation_data.action = None
    if pose: pose(arm)
    else: camel2.play(arm, clip, offset=0)
    sc.frame_set(frame); camel2.ground(root, meshes)
    root.location.z += desert.G(pos[0], pos[1]) if abs(pos[0]) < 20 else 0
    return root, arm, meshes

def bone(arm, n, tail=False):
    pb = arm.pose.bones[n]; return arm.matrix_world @ (pb.tail if tail else pb.head)

def muzzle(a, fwd):
    """the muzzle tip = the body vertex furthest along the facing direction (bone tails of the lip/nose chain are unreliable)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = a[2][0].evaluated_get(dg)
    vs = [be.matrix_world @ v.co for v in be.data.vertices]; f = Vector(fwd).normalized()
    m = max(vs, key=lambda v: v.dot(f)); near = [v for v in vs if (v - m).length < 0.06]
    return sum(near, Vector()) / len(near)

def planted(a, bn, frames=range(1, 41)):
    """walk-clip frame where this foot is flat on the ground mid-stance (lowest and slowest)"""
    z = []
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update(); h = bone(a[1], bn); t = bone(a[1], bn, True); z.append((h.z + abs(h.z - t.z) * 0.5, f))
    return min(z)[1]

def fx_col(objs, col):
    """fx (sand, shimmer) go in an un-inked child collection"""
    fc = bpy.data.collections.get(col.name + '_fx') or bpy.data.collections.new(col.name + '_fx')
    if fc.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(fc)
    for o in objs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        fc.objects.link(o)
        try: o.lineart.usage = 'EXCLUDE'          # fx never hide the ink lines behind them
        except Exception: pass
        for m in (o.data.materials if o.type == 'MESH' else []):
            if m: m.use_backface_culling = True    # a haze slab vanishes when the camera is inside it
    return objs

def look(l, t, lens):
    cam.location = Vector(l); cam.rotation_euler = (Vector(t) - Vector(l)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens

def p2d(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return (round(v.x, 4), round(1 - v.y, 4))

def glass_region(body, test, cam_side):
    """Zack-D see-through cutaway: faces of the real mesh passing test(world centre) on the camera side become glass"""
    GL = fx._glass_mat(); body.data.materials.append(GL); gi = len(body.data.materials) - 1
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); mw = be.matrix_world
    ev = be.data
    hit = set()
    for pl in ev.polygons:
        c = mw @ pl.center
        if test(c) and (c - cam_side[0]).dot(cam_side[1]) > 0: hit.add(pl.index)
    for pl in body.data.polygons:
        if pl.index in hit: pl.material_index = gi
    return len(hit)

def blob(name, c, r, hexcol, col):
    o = prim('uv_sphere', name, Vector(c), r, toon(name, hexcol), segments=32, ring_count=16)
    for cc in list(o.users_collection): cc.objects.unlink(o)
    col.objects.link(o); return o

def tube(name, pts, r, hexcol, col, sides=8):
    o = fx._tube(name, [Vector(p) for p in pts], [r] * len(pts), toon(name, hexcol), sides=sides)
    for cc in list(o.users_collection): cc.objects.unlink(o)
    col.objects.link(o); return o

def finish(col, toon_objs):
    done = set()
    for o in toon_objs:
        for m in (o.data.materials if o.type == 'MESH' else []):
            if m and 'glass' not in m.name.lower() and m.name not in done: m.use_nodes = True; toon2.toonify(m, **TOON); done.add(m.name)
    return toon2.ink(col, thickness=max(2, round(3 * RES / 1080)), crease_deg=100)

def rim(rot=(math.radians(10), 0, math.radians(150)), energy=3.0, color=(0.75, 0.85, 1.0)):
    d = bpy.data.lights.new('rim', 'SUN'); d.energy = energy; d.color = color; d.angle = math.radians(1)
    o = bpy.data.objects.new('rim', d); sc.collection.objects.link(o); o.rotation_euler = rot; return o

def clear_near_cam(r=2.2):
    """no pebble/rock between camera and the action"""
    for o in list(bpy.data.objects):
        if o.name.startswith(('pebble', 'rock')) and (o.matrix_world.translation - cam.location).length < r: o.hide_render = True

def wool(a, col, z_frac=0.5, depth=0.045, hexcol='#a8743f'):
    """shaggy winter fleece: a copy of the body skin on the back, hump, shoulders and neck pushed out with lumpy noise,
    so Line Art draws inked tufts; follows the body (same armature)"""
    import bmesh
    body = a[2][0]; w = body.copy(); w.data = body.data.copy(); w.name = 'woolcoat'; col.objects.link(w)
    w.data.materials.clear(); w.data.materials.append(toon('wool', hexcol))
    if w.data.shape_keys: w.shape_key_clear()
    zs = [v.co for v in w.data.vertices]
    up = lambda co: camel2.GROUND_Y - co.y      # rest space: height above ground
    hmax = max(up(c) for c in zs)
    b = bmesh.new(); b.from_mesh(w.data)
    zmax = max(c.z for c in zs)
    dead = [f for f in b.faces if up(f.calc_center_median()) < hmax * z_frac or f.calc_center_median().z > zmax - 0.42]
    bmesh.ops.delete(b, geom=dead, context='FACES'); b.to_mesh(w.data); b.free()
    vg = w.vertex_groups.new(name='shag')                # displacement fades to 0 at the border: no hard saddle edge
    for v in w.data.vertices:
        t = min(1.0, max(0.0, (up(v.co) - hmax * z_frac) / (hmax * 0.25))) * min(1.0, max(0.0, (zmax - 0.42 - v.co.z) / 0.3))
        vg.add([v.index], t, 'REPLACE')
    tex = bpy.data.textures.new('woolnoise', 'CLOUDS'); tex.noise_scale = 0.035; tex.noise_depth = 2
    d = w.modifiers.new('lumps', 'DISPLACE'); d.texture = tex; d.strength = depth; d.mid_level = 0.15; d.texture_coords = 'LOCAL'; d.vertex_group = 'shag'
    sm = w.modifiers.new('soft', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 4; sm.vertex_group = 'shag'; sm.invert_vertex_group = True
    w.modifiers.move(len(w.modifiers) - 1, 1)
    w.modifiers.move(len(w.modifiers) - 1, 0)
    return w

KEYS = {}
def key(k):
    def d(f): KEYS[k] = f; return f
    return d

# ---------------------------------------------------------------- shots (VO times: camel_vo_take3_words.json)
@key('K01')      # S01 "If you dropped the camel's first ancestor into the Sahara": overhead map, tiny ancestor lands in a sand puff
def k01(col):
    a = camel('anc', col, (0.0, 0.0, 0.0), math.radians(-60), 0.5, ANC, frame=6)
    pf = fx_col([prim('uv_sphere', 'puff', (math.cos(t) * 0.42, math.sin(t) * 0.3, 0.05), (0.16, 0.13, 0.07), desert._soft('puffdust', '#e8cc98', 0.55), segments=16, ring_count=8) for t in [i * 0.75 for i in range(9)]], col)
    look((1.2, -2.2, 4.6), (0.1, 0.2, 0.0), 30)
    return a[2], dict(cap=[('if you dropped', 'w')], label=None)

@key('K02')      # S07 "It's under a metre long": side profile, real walk, 1 m stick in the sand
def k02(col):
    a = camel('anc', col, (0.0, 0.0, 0.0), math.radians(-90), 0.5, ANC, frame=14)
    W = toon('stick_w', '#fbf6ea'); Rd = toon('stick_r', '#d83a2e'); objs = []
    for i in range(10):
        s = prim('cube', 'stick', (-0.5 + 0.1 * i + 0.05, -0.32, 0.015), (0.05, 0.02, 0.012), Rd if i % 2 else W); outline(s, 0.003)
        for cc in list(s.users_collection): cc.objects.unlink(s)
        col.objects.link(s); objs.append(s)
    look((0.1, -2.6, 0.5), (0.05, 0.0, 0.32), 34)
    return a[2], dict(cap=[('under a metre', 'w')], label=('1 METRE', (0.0, -0.32, 0.05)))

@key('K03')      # S12 "and they start to burn": low macro on the soft little feet in 70-degree sand, heat shimmer, yank
def k03(col):
    a = camel('anc', col, (0.0, 0.0, 0.0), math.radians(-90), 0.5, ANC, frame=22)
    f = bone(a[1], 'FrontFoot_R_07', True)
    f.z = 0.0
    fx_col(fx.heat_wisps([f + Vector((d, -0.1, 0)) for d in (-0.5, -0.25, 0.05, 0.25)], height=0.1), col)
    fx_col(fx.heat_patches_at([f + Vector((d, 0.0, 0)) for d in (-0.42, 0.0)], r=0.09), col)
    look(f + Vector((0.45, -1.25, 0.14)), f + Vector((-0.2, 0, 0.2)), 36)
    return a[2], dict(cap=[('start to ', 'w'), ('burn', 'r')], label=None)

@key('K04')      # S14 "toes on a wide leather pad": the new sand shoe planted flat, not sinking
def k04(col):
    st = dict(ANC); st['foot'] = 1.0
    a = camel('anc', col, (0.0, 0.0, 0.0), math.radians(-90), 0.5, st, frame=8)
    fr = planted(a, 'FrontFoot_L_012'); sc.frame_set(fr); camel2.ground(a[0], a[2])
    f = bone(a[1], 'FrontFoot_L_012'); f.z = 0.0
    look(f + Vector((0.12, -0.62, 0.07)), f + Vector((0.0, 0, 0.09)), 36)
    return a[2], dict(cap=[('sand shoe', 'w')], label=('SAND SHOE', f + Vector((0.05, 0, 0.12))))

@key('K05')      # S20 "lift it into cooler air": long legs, belly above the orange hot layer
def k05(col):
    st = dict(ANC); st['leg'] = 1.0; st['foot'] = 1.0
    a = camel('mid', col, (0.0, 0.0, 0.0), math.radians(-90), 0.62, st, frame=12)
    fx_col(fx.hot_layer((0.0, 0.0), 2.4, 0.22), col)
    b = bone(a[1], 'Belly.002_08')
    look((0.3, -3.4, 0.45), (0.0, 0.0, 0.62), 30)
    return a[2], dict(cap=[('cooler air', 'w')], label=('STILTS', bone(a[1], 'FrontLeg.002_R_011') + Vector((0.25, -0.1, 0))))

@key('K06')      # S26 night: couched on chest + knee pads, belly off the warm sand
def k06(col):
    st = dict(ANC); st.update(leg=1.0, foot=1.0)
    sky.set_state('night'); sc.view_settings.exposure = -0.35; so.data.energy = 3.0; so.data.color = (0.7, 0.78, 1.0)
    mo = sky.build('moon', loc=sky.skypos(-20, 24), size=1.4); stars = sky.build('stars', loc=(0, 52, 22), size=1.4, n=70)
    a = camel('mid', col, (0.0, 0.0, 0.0), math.radians(-90), 0.62, st, pose=pose2.couch)
    bpy.context.view_layer.update(); k = bone(a[1], 'FrontLeg.002_R_011')
    ks = [bone(a[1], n) for n in ('FrontLeg.002_R_011', 'FrontLeg.002_L_06')]
    pads = [blob('kneepad', p, (0.055, 0.06, 0.035), '#8a6a52', col) for p in ks]     # thick dark callus on each knee
    rim((math.radians(14), 0, math.radians(160)), 4.0, (0.7, 0.8, 1.0))
    look(k + Vector((0.55, -1.25, 0.06)), k + Vector((-0.2, 0, 0.12)), 30); clear_near_cam(2.5)
    return a[2], dict(cap=[('kneepads', 'w')], label=('KNEEPADS', k + Vector((0.05, -0.1, 0.1))), night=[mo, stars])

@key('K07')      # S31-33 "thick wool ... soak up heat like a sponge": full camel, coat on, warm glow
def k07(col):
    st = dict(leg=1.0, neck=1.0, hump=0.0, muzzle=1.0, foot=1.0)
    a = camel('woolly', col, (0.0, 0.0, 0.0), math.radians(-70), 0.85, st, clip='Idle_01', frame=30)
    wl = wool(a, col)
    h = bone(a[1], 'Back.001_02')
    look((1.3, -3.6, 1.3), (0.75, 0.0, 1.15), 28); clear_near_cam(3.5)
    return a[2], dict(cap=[('thick wool', 'w')], label=('HEAT STORAGE', h + Vector((0.55, -0.3, 0.05))))

@key('K08')      # S41 "a maze of cool tunnels": see-through snout, curled tunnels, drops running back in
def k08(col):
    st = dict(leg=1.0, neck=1.0, hump=0.0, muzzle=1.0, foot=1.0)
    a = camel('nose', col, (0.0, 0.0, 0.0), math.radians(-90), 1.0, st, clip='Idle_02', frame=20)
    root, arm, meshes = a
    eye = (bone(arm, 'Eye_L_051') + bone(arm, 'Eye_R_046')) / 2; tip = muzzle(a, (1, 0, 0))
    ax = (tip - eye); L = ax.length; ax.normalize(); camdir = Vector((0, -1, 0))
    n = glass_region(meshes[0], lambda c: (c - eye).dot(ax) > 0.3 * L, (eye, camdir))
    TM = []; rnd = random.Random(2)
    for kk, dz in enumerate((-0.02, -0.045, -0.07)):
        pts = []
        for j in range(30):
            u = j / 29; base = eye + ax * (0.35 + 0.55 * u) * L
            a_ = u * 7 * math.pi + kk * 2.1
            pts.append(base + Vector((0.0, -0.02 + 0.012 * math.cos(a_), 0.01 + dz * 0.6 + 0.016 * math.sin(a_))))
        TM.append(tube('noseturb', pts, 0.008, '#f2b6b0', col))
    for kk in range(6):
        p = eye + ax * (0.5 + 0.07 * kk) * L + Vector((0, -0.03, -0.01 - 0.015 * (kk % 3)))
        TM.append(blob('drop', p, (0.01, 0.01, 0.013), '#4fb2ff', col))
    look(eye + ax * 0.5 * L + Vector((0.0, -0.75, 0.05)), eye + ax * 0.45 * L, 45)
    return meshes, dict(cap=[('cool tunnels', 'w')], label=('WATER RECYCLING', eye + ax * 0.6 * L + Vector((0, 0, 0.14))))

@key('K09')      # S48 sandstorm: slit nostrils, double lashes, sand bouncing off the eye
def k09(col):
    st = dict(leg=1.0, neck=1.0, hump=1.0, muzzle=1.0, foot=1.0)
    sky.set_state('dawn'); so.data.energy = 3.6; so.data.color = (1.0, 0.88, 0.7)
    a = camel('storm', col, (0.0, 0.0, 0.0), math.radians(-90), 1.0, st, clip='Idle_02', frame=40)
    rim((math.radians(18), 0, math.radians(165)), 5.0, (1.0, 0.95, 0.85))
    e = bone(a[1], 'Eye_L_051')
    ss = fx.sand_stream(e + Vector((0.05, -0.08, 0.0)), wind=(1.0, 0.3, 0.05), n=900, bounce=True)
    fx_col(ss, col)
    st_ = desert.sandstorm(y=12.0, height=30.0, width=120.0)
    fx_col([o for o in bpy.data.objects if o not in BASE and o.name.startswith(('storm', 'sandstorm', 'dust'))], col)
    look(e + Vector((0.25, -0.85, 0.05)), e + Vector((0.12, 0, -0.06)), 42)
    return a[2], dict(cap=[('sand guard', 'w')], label=('SAND GUARD', e + Vector((0.05, -0.05, 0.13))))

@key('K10')      # S56 "up to 36 kilos of fat": see-through hump packed with yellow fat
def k10(col):
    st = dict(leg=1.0, neck=1.0, hump=1.0, muzzle=1.0, foot=1.0)
    a = camel('hump', col, (0.0, 0.0, 0.0), math.radians(-90), 1.0, st, clip='Idle_01', frame=20)
    root, arm, meshes = a
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); be = meshes[0].evaluated_get(dg)
    vs = [be.matrix_world @ v.co for v in be.data.vertices]; zmax = max(v.z for v in vs)
    top = [v for v in vs if v.z > zmax - 0.08]; pk = sum(top, Vector()) / len(top)
    n = glass_region(meshes[0], lambda c: c.z > pk.z - 0.42 and abs(c.x - pk.x) < 0.55, (pk - Vector((0, 0.02, 0)), Vector((0, -1, 0))))
    fat = [blob('humpfat', pk + Vector((0.0, 0, -0.24)), (0.34, 0.13, 0.15), '#f5cf6a', col), blob('humpfat', pk + Vector((0.04, 0, -0.14)), (0.22, 0.1, 0.09), '#f8dc85', col),
           blob('humpfat', pk + Vector((-0.1, 0, -0.32)), (0.26, 0.12, 0.08), '#efc357', col)]
    look((pk.x + 0.5, -3.3, 1.3), (pk.x + 0.15, 0.0, 1.3), 32)
    return meshes, dict(cap=[('36 kilos of fat', 'w')], label=('HUMP', pk + Vector((-0.25, 0, 0.3))), strike=('WATER', pk + Vector((0.45, 0, 0.5))))

@key('K11')      # S60 "the first bite stabs its mouth": neck up into a thorny acacia twig
def k11(col):
    st = dict(leg=1.0, neck=1.0, hump=1.0, muzzle=1.0, foot=1.0)
    a = camel('thorn', col, (0.0, 0.0, 0.0), math.radians(-90), 1.0, st, pose=pose2.reach)
    m = muzzle(a, (1, 0, 0.3))
    desert.thorn_branch(m + Vector((-0.06, 0.08, 0.02)), length=0.9, seed=8)
    look(m + Vector((-0.05, -1.45, 0.0)), m + Vector((-0.05, 0.0, -0.12)), 38)
    return a[2], dict(cap=[('stabs its ', 'w'), ('mouth', 'r')], label=None)

@key('K12')      # S62 "line its mouth with tough cones that push the thorns straight down": inside the mouth
def k12(col):
    objs = fx.mouth_cones((-60.0, 0.0, 40.0))
    for o in objs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        col.objects.link(o)
    look((-60.0, -6.0, 40.0), (-60.0, 0.0, 40.0), 30)
    return [], dict(cap=[('tough cones', 'w')], label=('THORN-PROOF MOUTH', (-61.2, 0.0, 41.6)))

@key('K13')      # S69 "squash them into flat ovals that slide right through": inside the vein
def k13(col):
    objs = fx.vein((60.0, 0.0, 40.0))
    for o in objs:
        for cc in list(o.users_collection): cc.objects.unlink(o)
        col.objects.link(o)
    look((60.0, -4.6, 40.0), (60.0, 0.0, 40.0), 32)
    return [], dict(cap=[('flat ovals', 'w')], label=('DESERT-PROOF BLOOD', (60.0, 0.0, 40.75)))

@key('K14')      # S73 "gulps 100 litres in ten minutes": legs straight, neck curved down to the water
def k14(col):
    st = dict(leg=1.0, neck=1.0, hump=1.0, muzzle=1.0, foot=1.0)
    a = camel('drink', col, (7.5, 3.4, 0.0), math.radians(0), 1.0, st, pose=pose2.drink)
    a[0].location.z = 0.0; camel2.ground(a[0], a[2])
    m = muzzle(a, (0, 1, -0.6)); a[0].location.y += (5.15 - m.y); m = muzzle(a, (0, 1, -0.6))
    fx_col(fx.ripples(Vector((m.x, m.y, 0.0)), n=3, r0=0.1), col)
    look((10.2, 2.2, 1.0), (7.6, 4.2, 0.9), 28)
    for o in bpy.data.objects:
        if o.name.startswith('water') and o.type == 'MESH': outline(o, 0.012)
    return a[2], dict(cap=[('100 litres', 'w')], label=('100 LITRES', m + Vector((0.0, 0.0, 0.5))))

# ---------------------------------------------------------------- render loop
for k in sorted(KEYS):
    if ONLY and k not in ONLY: continue
    col = bpy.data.collections.new('cast_' + k); sc.collection.children.link(col)
    sky.set_state('day'); so.data.energy = 4.2; so.data.color = (1.0, 0.97, 0.9); so.rotation_euler = SUN_ROT
    objs, meta = KEYS[k](col)
    ink = finish(col, objs)
    key_outlines([sc.frame_current], px=2.0)
    sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True)
    J = dict(key=k, cap=meta['cap'])
    if meta.get('label'): J['label'] = [meta['label'][0], p2d(meta['label'][1])]
    if meta.get('strike'): J['strike'] = [meta['strike'][0], p2d(meta['strike'][1])]
    json.dump(J, open(os.path.join(OUT, k + '.json'), 'w'))
    print('KEY', k, flush=True)
    for o in list(bpy.data.objects):
        if o not in BASE: bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith(('pebble', 'rock')): o.hide_render = False
    for c in [c for c in bpy.data.collections if c.name.startswith('cast_')]: bpy.data.collections.remove(c)
