# Wombat film v2, step 2: 12 key-frame stills on the locked look (bru3D style, aadi's refs), one per story beat of script v4.
#   blender -b --factory-startup --python keyframes.py -- OUT_DIR [samples] [only=K01,K05]
# Each beat is its own 2 s segment on one timeline (characters jump between segments); the still is taken near the end.
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
sys.path.insert(0, HERE); sys.path.insert(0, SRC); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src')))
import chars
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out_keys'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
ONLY = set(argv[2].split('=')[1].split(',')) if len(argv) > 2 and argv[2].startswith('only=') else None

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, motion
import set as S, world
from lib3 import key_outlines
from motion import apply
from rigbase import set_expression
FPS = 30
def F(t): return int(round(t * FPS)) + 1
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)

SEG = 2.0
KEYS = ['K01_hook_butt', 'K02_midday_heat', 'K03_digging', 'K04_backwards_pouch', 'K05_midnight_snack', 'K06_dingo_finds_her',
        'K07_chase', 'K08_escape_plan', 'K09_butt_gate', 'K10_iron_butt', 'K11_twerk', 'K12_dingo_waits']
def T(k): return k * SEG                                         # segment start (s)
OUTSIDE = [(T(0), T(2)), (T(4), T(8))]                           # solid ground in front of the cut face outdoors
Wd = world.build(F=F, outside=OUTSIDE); W = Wd['W']; G = W['ground']; YC, FY = Wd['YC'], Wd['FY']
BR, ROOMX = 0.80, 3.2; DOOR = (-0.85, YC); DSTAND = (-0.45, YC); DNEAR = (-0.3, YC); TL = 0.5
TOD = ['day', 'day', 'day', 'day', 'night', 'night', 'night', 'night', 'night', 'night', 'night', 'day']
for k, st in enumerate(TOD):
    S.set_time(st, frame=F(T(k)), W=W)
    if st == 'day': sky.set_state('outback', frame=F(T(k)))

# ---- cast
wom = chars.wombat('wombat', palette=world.WP); din = chars.dingo('dingo')
pj = chars.joey('pouchjoey', palette=['#8f8274', '#b0a392', '#4b4038', '#26211f', '#80725f'])
look.pass2(bodies=('wombat_body', 'dingo_body', 'pouchjoey_body'))
WS = wom.scale[0]
pj.parent = wom; pj.location = (-0.26 / WS, 0, 0.035 / WS); pj.rotation_euler = (0, 0, math.pi); pj.scale = (0.24 / WS,) * 3   # rides in her backwards pouch
set_expression(pj, 'happy', frame=1)
lip = common.prim('uv_sphere', 'pouch_lip', (0, 0, 0), (1, 1, 1), common.toon('pouchlip', '#4b4038'), segments=24, ring_count=12)
lip.parent = wom; lip.location = (-0.29 / WS, 0, 0.095 / WS); lip.scale = (0.02 / WS, 0.085 / WS, 0.06 / WS); common.outline(lip, 0.002)
plate = common.prim('uv_sphere', 'cartilage_plate', (0, 0, 0), (1, 1, 1), common.toon('plate', '#ff9a3c', emit=True), segments=32, ring_count=16)
plate.parent = wom; plate.location = (-0.27, 0, 0.19); plate.scale = (0.035, 0.135, 0.115)      # rump shield (x-ray beat only)

def jump(rig, pos, head, t):
    f = F(t); M = motion.info(rig)
    for k in [k for k in motion._IKPREV if k[0] == rig.name]: motion._IKPREV.pop(k)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    R = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items():
        w = Vector(pos) + R @ (Vector(rest) * M['s']); w.z = G(w.x, w.y) + rest[2] * M['s'] + 0.004 + M.get('clear', 0.0)
        M['ikobj'][ln].location = w; M['ikobj'][ln].keyframe_insert('location', frame=f)
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
def act(rig, a, k, t0, t1, **kw):
    apply(rig, a, (F(T(k) + t0), F(T(k) + t1) - 1), ground=G, **kw)
def show(objs, segs):
    for o in objs:
        common.vis(o, 1, False)
        for k in segs: common.vis(o, F(T(k)), True); common.vis(o, F(T(k) + SEG) - 1, False)
def fam(rig): return [rig] + list(rig.children_recursive)

clods = []
for i in range(14):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.026 + 0.008 * (i % 3),) * 3, common.toon('clod', '#b8673f'), subdivisions=1)
    common.outline(c_, 0.003); c_['kind'] = 'fx'; clods.append(c_)

# ---- the beats (k: segment). Still taken at STILL[k] seconds into the segment.
STILL = {}
# K01 hook "...a really good butt": she ambles away, rump to camera, joey peeking out of the pouch
jump(wom, (-16.4, YC + 0.5, 0.0), 0.3, T(0)); act(wom, 'walk', 0, 0, 2.0, path=[(-15.85, YC + 0.67, 0.0)]); STILL[0] = 1.6
# K02 heat: she stands in the open, sun high, too hot
jump(wom, (-16.0, YC + 0.5, 0.0), -2.45, T(1)); act(wom, 'idle_breathe', 1, 0, 2.0); STILL[1] = 1.2
# K03/K04 digging the chamber face (cutaway), clods flying backwards past the pouch
jump(wom, (ROOMX - 0.35, YC, W['ROOM_FLOOR']), 0.0, T(2)); act(wom, 'dig_forward', 2, 0, 4.0, path=[(ROOMX - 0.1, YC, 0.0)], particles=clods, stroke=1.9)
STILL[2] = 1.5; STILL[3] = 1.25
# K05 midnight snack: grazing in the open at night
jump(wom, (-13.0, YC + 0.3, 0.0), 0.35, T(4)); act(wom, 'bite_grass', 4, 0, 2.0); STILL[4] = 1.3
# K06 far from home, a dingo finds her
jump(wom, (-12.7, YC + 1.0, 0.0), 2.6, T(5)); act(wom, 'bite_grass', 5, 0, 2.0)
jump(din, (-16.2, YC + 0.1, 0.0), 0.25, T(5)); act(din, 'stalk', 5, 0, 2.0, path=[(-15.5, YC + 0.3, 0.0)]); STILL[5] = 1.5
# K07 the chase (60 vs 40 km/h)
jump(wom, (-12.0, YC, 0.0), 0.0, T(6)); act(wom, 'gallop', 6, 0, 2.0, path=[(-8.0, YC, 0.0)], flow=True)
jump(din, (-13.9, YC + 0.3, 0.0), 0.0, T(6)); act(din, 'gallop', 6, 0, 2.0, path=[(-9.3, YC + 0.3, 0.0)], flow=True); STILL[6] = 1.6
# K08 the escape plan: she runs for the nearest door (other burrow holes in the scrub behind)
jump(wom, (-4.2, YC, 0.0), 0.0, T(7)); act(wom, 'gallop', 7, 0, 2.0, path=[(-1.3, YC, 0.0)], flow=True)
jump(din, (-6.9, YC + 0.3, 0.0), 0.0, T(7)); act(din, 'gallop', 7, 0, 2.0, path=[(-3.4, YC + 0.3, 0.0)], flow=True); STILL[7] = 1.5
# K09 the butt gate: she plugs the tunnel with her rump; the dingo comes down the door ramp
jump(wom, (BR, YC, G(BR, YC)), 0.0, T(8)); act(wom, 'brace', 8, 0, 2.0)
jump(din, (DSTAND[0], YC, G(*DSTAND)), 0.0, T(8)); act(din, 'poke_head', 8, 0, 2.0, target=(BR, YC, -0.3), tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12)); STILL[8] = 1.4
# K10 the iron butt: it bites the rump plate (x-ray: the cartilage shield glows inside her see-through body)
jump(wom, (BR, YC, G(BR, YC)), 0.0, T(9)); act(wom, 'brace', 9, 0, 2.0)
jump(din, (DSTAND[0], YC, G(*DSTAND)), 0.0, T(9)); act(din, 'bite', 9, 0, 2.0, target=(BR, YC, -0.3), hz=0.75, tilt=0.42, lower=0.14, pitch_add=dict(neck=30, head=12)); STILL[9] = 0.62
# K11 the twerk: its head over her back, she shoves up and squashes it against the roof
jump(wom, (BR, YC, G(BR, YC)), 0.0, T(10)); act(wom, 'brace', 10, 0, 0.9); act(wom, 'shove_up', 10, 0.9, 2.0, rise=0.12, snap=0.06)
jump(din, (DNEAR[0], YC, G(*DNEAR)), 0.0, T(10)); act(din, 'poke_head', 10, 0, 1.0, target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=10, head=-6))
act(din, 'poke_head', 10, 1.0, 2.0, target=(BR + 0.5, YC, -0.2), tilt=0.42, lower=0.12, pitch_add=dict(neck=4, head=-26)); STILL[10] = 1.45
# K12 the wait: the dingo lies down at her door; she sleeps in the chamber, belly full of slow-digesting grass
jump(wom, (1.25, YC, G(1.25, YC)), 0.0, T(11)); act(wom, 'sleep', 11, 0, 2.0, drop=0.07)                 # dozing in the tunnel, just past her plug spot
jump(din, (-1.05, YC + 0.1, 0.0), 0.0, T(11)); act(din, 'lie_down', 11, 0, 2.0, target=DOOR + (0.2,)); STILL[11] = 1.8

MOODS = {wom: ['happy', 'sleepy', 'determined', 'determined', 'happy', 'calm', 'scared', 'scared', 'determined', 'calm', 'determined', 'sleepy'],
         din: [None] * 5 + ['determined', 'determined', 'determined', 'determined', 'determined', 'scared', 'sleepy']}
for rig, ms in MOODS.items():
    for k, m in enumerate(ms):
        if m: set_expression(rig, m, frame=F(T(k)))
show(fam(din), range(5, 12))
show(fam(pj) + [lip], (0, 3))
show(clods, (2, 3)); show([plate], (9,))
show([o for o in bpy.data.objects if o.name.startswith('turf_lid')], (2, 3, 8, 9, 10, 11))   # the cut-face turf strip only in cutaway beats (outdoors it drew a seam line)

# ---- cameras (9:16). Nothing between the camera and the action; subject fills ~half the frame on explaining beats.
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
def wpos(rig, f):
    sc.frame_set(f); p = rig.pose.bones['hips']; q = rig.pose.bones['chest']
    return (rig.matrix_world @ p.head + rig.matrix_world @ q.tail) / 2
CAMS = {}
def camk(k, loc_off, tgt_off, lens, rig=None, abs_tgt=None):
    f = F(T(k) + STILL[k]); c = abs_tgt if abs_tgt is not None else wpos(rig, f)
    tgt = Vector(c) + Vector(tgt_off); loc = Vector(c) + Vector(loc_off)
    CAMS[k] = (f, loc, tgt, lens)
camk(0, (-1.45, -0.5, 0.2), (0.25, 0, 0.0), 28, wom)                    # low behind her rump
camk(1, (-1.05, -0.75, 0.05), (0.0, 0, 0.12), 24, wom)                      # low in front, big sky and sun above
camk(2, (-0.2, FY - YC - 1.2, 0.08), (0.12, 0, 0.02), 30, wom)             # cutaway: front of the cut face, claws at the chamber wall
camk(3, (-0.45, FY - YC - 1.0, 0.06), (-0.12, 0, -0.03), 30, wom)          # cutaway: her rear, clods flying back over the pouch
camk(4, (0.9, -1.5, 0.12), (0.05, 0, 0.0), 30, wom)                     # low side, nibbling
camk(5, (1.6, -2.9, 0.45), (1.6, 0.4, 0.0), 20, din)                       # the dingo mid-ground left, her grazing beyond
camk(6, (0.8, -2.6, 0.2), (0.8, 0, 0.05), 22, din)                      # side-on tracking: both in frame
camk(7, (2.5, -0.95, 0.25), (-0.4, 0, 0.0), 26, wom)                       # ahead of her near the door, looking back down the chase
camk(8, (-0.5, FY - YC - 2.0, 0.15), (-0.5, 0, -0.05), 26, wom)        # cutaway: rump plug + dingo on the ramp
camk(9, (-0.6, FY - YC - 1.7, 0.22), (-0.55, 0, 0.0), 28, wom)          # cutaway closer: bite on the glowing plate
camk(10, (-0.35, FY - YC - 1.7, 0.12), (-0.35, 0, 0.0), 26, wom)            # cutaway: head pinned under the roof
camk(11, (0, FY - YC - 3.2, 0.2), (0, 0, 0.0), 22, abs_tgt=(0.3, YC, -0.2))             # wide cutaway: dingo waiting above, her asleep below
for k, (f, loc, tgt, lens) in CAMS.items():
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    for fr in (F(T(k)), f):
        cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_euler', frame=fr); cd.keyframe_insert('lens', frame=fr)
ADS = [cam.animation_data, cd.animation_data, sc.world.node_tree.animation_data]
ADS += [m.node_tree.animation_data for m in bpy.data.materials if m.node_tree]
ADS += [o.animation_data for o in bpy.data.objects if o.type == 'LIGHT'] + [l.animation_data for l in bpy.data.lights]
for ad in ADS:                                                   # stills: time of day, sky and camera hold (no blending between beats)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path.startswith('pose.'): continue
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def clear_sightlines(cams, r=0.4, upto=0.8):
    """nothing blocks the action (aadi 2026-12-03): delete grass blades on the ground between each camera and its subject"""
    import bmesh
    segs = [(Vector((l.x, l.y)), Vector((l.x, l.y)).lerp(Vector((t.x, t.y)), upto)) for (_f, l, t, _ln) in cams.values()]
    for o in [o for o in bpy.data.objects if o.name.startswith('tallgrass') and o.type == 'MESH']:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; kill = []
        for fa in bm.faces:
            c = mw @ fa.calc_center_median(); p = Vector((c.x, c.y))
            for a_, b_ in segs:
                d = b_ - a_; u = max(0.0, min(1.0, (p - a_).dot(d) / max(d.length_squared, 1e-9)))
                if (a_ + d * u - p).length < r: kill.append(fa); break
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
clear_sightlines(CAMS)
SOIL = [o for o in bpy.data.objects if o.type == 'MESH' and 'ink' in o.modifiers and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) < -3.0]   # the cut-face soil block
print('SOIL INK', [o.name for o in SOIL], flush=True)
STILLF = [CAMS[k][0] for k in range(12)]
key_outlines(STILLF, px=3.0)
for k in (0, 1, 4, 5, 6, 7):                                     # outdoors the cut-face block's top edge must not draw a seam line
    for o in SOIL:
        o.modifiers['ink'].thickness = 0.0; o.modifiers['ink'].keyframe_insert('thickness', frame=CAMS[k][0])

def xray(on):
    """Zack D see-through body for the iron-butt beat: her body turns to soft blue glass, the plate glows inside"""
    o = bpy.data.objects['wombat_body']; m = o.data.materials[0]; nt = m.node_tree; N = nt.nodes; L = nt.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    if on:
        m.surface_render_method = 'BLENDED'; src = out.inputs[0].links[0].from_socket
        tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeEmission'); gl.inputs[0].default_value = (0.45, 0.62, 0.95, 1)
        mx = N.new('ShaderNodeMixShader'); mx.name = 'XR'; mx.inputs[0].default_value = 0.62
        add = N.new('ShaderNodeMixShader'); add.inputs[0].default_value = 0.55; L.new(src, add.inputs[1]); L.new(gl.outputs[0], add.inputs[2])
        L.new(add.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])

for k in [i for i in range(12) if i != 9] + [9]:                 # the x-ray beat last (its material change stays on)
    name = KEYS[k]
    if ONLY and name[:3] not in ONLY: continue
    if k == 9: xray(True)
    sc.frame_set(STILLF[k]); sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('KEY', name, STILLF[k], flush=True)
print('KEYS DONE', flush=True)
