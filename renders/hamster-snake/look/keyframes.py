# Hamster vs whip snake, gate: 12 key-frame stills on the approved look (one per story beat of the locked script).
#   blender -b --factory-startup --python keyframes.py -- OUT mode=surface|cutaway|dawn [samples] [only=K01,K04] [res=720]
# Each beat is its own 2 s segment on one timeline; the still is taken at STILL[k]. Writes OUT/<key>.png + OUT/<key>.json
# (2D anchor points for labels/captions, used by post_keys.py).
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); MODE = OPT.get('mode', 'surface')
SAMPLES = int(OPT.get('samples', 16)); ONLY = OPT['only'].split(',') if 'only' in OPT else None; RES = int(OPT.get('res', 720))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, field, sky, look, common, motion, stage
from lib3 import key_outlines
from rigbase import set_expression
from motion import apply, set_rest
from stage import F, pose_rigid, jump_to, bone_pitch, SlideSnake, glass, pouch_organs, project, hide_except
from mathutils import Vector, Euler
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 30
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.STATES['colddawn'] = ('#ffd7b8', '#6f9bd6', -0.15)
sky.build('world'); sky.set_state('colddawn' if MODE == 'dawn' else 'field')
SEG = 2.0
def T(k): return k * SEG
G = field.G
ham = cast.hamster('hamster'); look.fur(bpy.data.materials['zone_hamster_body'], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06))
look.pass2(bodies=('hamster_body',))
STILL, CAMS, LABELS, CAPS, SNAKES = {}, {}, {}, {}, {}
def act(rig, a, k, t0, t1, **kw): apply(rig, a, (F(T(k) + t0), F(T(k) + t1) - 1), ground=kw.pop('ground', G), **kw)
def snake_still(name, k, pts_head_first):
    b, c = cast.snake(name, pts_head_first); SNAKES[k] = SNAKES.get(k, []) + [b] + [bpy.data.objects[n] for n in b['parts']]; return b
VIEWS = {}
def view(k, az, el, lens, subj=('ham',), fill=0.86, band=(0.08, 0.62)):
    VIEWS[k] = (math.radians(az), math.radians(el), lens, subj, fill, band)
def hold(rig, k, fn, *a, **kw):
    """key a rigid pose at the segment start AND at the still (no interpolation toward the next beat)"""
    fn(rig, F(T(k)), *a, **kw); fn(rig, F(T(k) + STILL[k]), *a, **kw); fn(rig, F(T(k) + SEG) - 1, *a, **kw)
ESC = [Vector(p + (0.0,)) for p in field.ESC_PATH]
def coil_path(cx, cy, head_dir=0.0, turns=2.3):
    """head-first path of a resting coiled snake: the head rests on the ground at the outer edge facing head_dir, the body
    winds inward in loops with a visible gap between them (ink shows each loop; touching loops read as a black disc)"""
    R0, grow = 0.04, 0.078; amax = turns * 2 * math.pi; sp = []; a = 0.0
    while a < amax:
        r = R0 + grow * a / (2 * math.pi); sp.append((cx + r * math.cos(a), cy + r * math.sin(a), 0.0)); a += 0.22
    sp.reverse()                                                          # outer -> inner
    ox, oy = sp[0][0] - cx, sp[0][1] - cy; on = math.hypot(ox, oy)
    hx, hy = math.cos(head_dir), math.sin(head_dir)
    head = [(sp[0][0] + hx * 0.2, sp[0][1] + hy * 0.2, 0.012), (sp[0][0] + hx * 0.1, sp[0][1] + hy * 0.1, 0.008)]
    return head + sp
HD_HOME = math.atan2(-0.58, -0.81)                       # heading of her run home (toward the door at the origin)

if MODE in ('surface', 'dawn'):
    W = field.build_surface(dawn=(MODE == 'dawn'))
    if MODE == 'dawn':
        sun.color = (1.0, 0.86, 0.75); sun.energy = 2.6; so.rotation_euler = (math.radians(74), 0, math.radians(-60))
        for m in bpy.data.materials:                     # cold-morning grade on the set (and the cold snake), hamster untinted so she pops
            if m.name.startswith(('zone_hamster', 'hamster', 'ink', 'pouch')): continue
            nt = m.node_tree
            if not nt: continue
            em = [n for n in nt.nodes if n.type == 'EMISSION']
            if not em or not em[0].inputs[0].is_linked: continue
            src = em[0].inputs[0].links[0].from_socket; nt.links.remove(em[0].inputs[0].links[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            mx.inputs[7].default_value = (0.72, 0.82, 1.0, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], em[0].inputs[0])
        look.speckle(bpy.data.materials['fieldsoil'], scale=260.0, dark=(1.0, 1.0, 1.0), light=(1.4, 1.5, 1.7))
    if MODE == 'surface':
        KEYS = {0: 'K01_hook', 1: 'K02_only_15cm', 2: 'K03_cheek_pouch', 3: 'K04_snake_slides_out', 4: 'K05_13x_longer', 5: 'K06_escape_route'}
        # K01 "every trip out for food could be her last": alone in the open stubble, small against the big field
        jump_to(ham, (-1.3, -0.45, 0.0), 0.5, F(T(0))); act(ham, 'walk', 0, 0, 2.0, path=[(-1.05, -0.3, 0.0)]); STILL[0] = 1.7
        set_expression(ham, 'calm', frame=F(T(0)))
        view(0, -60, 22, 28, ('ham',), fill=0.42, band=(0.3, 0.6))
        CAPS[0] = [('last', 'red')]
        # K02 "and she's only 15 centimeters long": nibbling a seed out in the open, low side view, yellow 15 cm bar under her
        jump_to(ham, (-1.1, -0.2, 0.0), 0.0, F(T(1))); act(ham, 'idle_breathe', 1, 0, 2.0, pitch_add={'head': 12}); STILL[1] = 1.2
        set_expression(ham, 'calm', frame=F(T(1)))
        view(1, -95, 6, 35, ('ham',), fill=0.72, band=(0.3, 0.58))
        CAPS[1] = [('15 centimeters', 'white')]
        LABELS[1] = [('bar', 'nose', 'tail', '15 cm')]
        # K03 "pouches that reach all the way back to her shoulders": x-ray, the stuffed pouches glow inside the glass body
        jump_to(ham, (-0.7, -0.6, 0.0), -0.35, F(T(2))); act(ham, 'idle_breathe', 2, 0, 2.0); STILL[2] = 1.2
        cast.set_pouch(ham, 0.0, frame=F(T(2)) - 1); cast.set_pouch(ham, 1.0, frame=F(T(2)))
        set_expression(ham, 'happy', frame=F(T(2)))
        po = pouch_organs(ham); hide_except(po, [(T(2), T(3))], F); glass(ham, [(F(T(2)), F(T(3)) - 1)])
        view(2, -25, 10, 45, ('ham',), fill=0.92)
        CAPS[2] = [('shoulders', 'white')]; LABELS[2] = [('word', 'pouch', None, 'CHEEK POUCH')]
        # K04 "a whip snake slides out of the grass, straight toward her": she's heading home, cheeks full; it comes out behind her
        jump_to(ham, (2.08, 2.86, 0.0), -1.75, F(T(3))); act(ham, 'walk', 3, 0, 2.0, path=[(2.05, 2.7, 0.0)]); STILL[3] = 1.6
        cast.set_pouch(ham, 1.0, frame=F(T(3))); set_expression(ham, 'scared', frame=F(T(3)))
        bone_pitch(ham, F(T(3) + STILL[3]), {'head': -10})
        sb = snake_still('snakeK4', 3, [(1.92, 2.9, 0.07), (1.91, 2.99, 0.07), (1.9, 3.12, 0.035), (1.92, 3.3, 0.0), (2.05, 3.5, 0.0), (1.9, 3.7, 0.0), (2.1, 3.95, 0.0), (1.95, 4.3, 0.0), (2.1, 4.7, 0.0), (2.0, 5.3, 0.0)])
        bpy.data.objects['snakeK4_tongue'].hide_render = False
        view(3, -112, 9, 35, ('ham', 'snakehead'), fill=0.95)
        CAPS[3] = [('whip snake', 'red')]
        # K05 "almost two meters long, thirteen times longer than her": the snake stretched out across the stubble, her at its head
        jump_to(ham, (-1.3, 0.05, 0.0), math.pi / 2, F(T(4))); act(ham, 'idle_breathe', 4, 0, 2.0); STILL[4] = 1.0
        cast.set_pouch(ham, 1.0, frame=F(T(4))); set_expression(ham, 'scared', frame=F(T(4)))
        snake_still('snakeK5', 4, [(-1.3, 0.28, 0.0)] + [(-1.3 + 0.035 * math.sin(k * 1.4), 0.28 + 0.25 * k, 0.0) for k in range(1, 10)])
        view(4, -112, 20, 30, ('ham', 'snake'), fill=0.9, band=(0.06, 0.62))
        CAPS[4] = [('13 times', 'white')]; LABELS[4] = [('bar', 'snout', 'stail', '2 m'), ('bar', 'nose', 'tail', '15 cm')]
        # K06 "she darts between rocks and under fallen branches... the snake has to go the long way around"
        jump_to(ham, (0.98, 0.4, 0.0), HD_HOME, F(T(5))); act(ham, 'gallop', 5, 0, 2.0, path=[(0.62, 0.21, 0.0), (0.3, 0.06, 0.0)], flow=True); STILL[5] = 1.45
        cast.set_pouch(ham, 1.0, frame=F(T(5))); set_expression(ham, 'determined', frame=F(T(5)))
        snake_still('snakeK6', 5, [(1.05, 1.0, 0.03), (1.25, 1.02, 0.02), (1.45, 0.92, 0.0), (1.7, 1.05, 0.0), (1.9, 1.3, 0.0), (2.0, 1.55, 0.0), (2.25, 1.75, 0.0), (2.4, 2.0, 0.0), (2.6, 2.3, 0.0)])
        view(5, -125, 10, 30, ('ham', 'branch'), fill=0.95)
        CAPS[5] = [('too small', 'white')]; LABELS[5] = [('word', 'gap', None, 'ESCAPE ROUTE')]
    else:
        KEYS = {0: 'K11_early_shift'}
        # K11 "she goes out early, while it's still cold... it can barely move": coiled stiff snake by the door, frost, she slips past
        jump_to(ham, (0.38, -0.25, 0.0), math.radians(165), F(T(0))); act(ham, 'walk', 0, 0, 2.0, path=[(0.2, -0.2, 0.0)]); STILL[0] = 1.5
        cast.set_pouch(ham, 1.0, frame=F(T(0))); set_expression(ham, 'determined', frame=F(T(0)))
        snake_still('snakeK11', 0, coil_path(0.2, 0.25, head_dir=-1.9))
        view(0, -70, 14, 32, ('ham', 'snakehead', 'coil'), fill=0.85)
        CAPS[0] = [('cold', 'white')]; LABELS[0] = [('word', 'ham', None, 'EARLY SHIFT'), ('thermo', 'snakehead', None, 'cold')]
else:   # cutaway
    C = field.build_cutaway(); FY = C['face_y']; YT = FY + 0.1                 # tunnel mid-depth behind the cut face
    KEYS = {0: 'K07_drop_shaft', 1: 'K08_plug', 2: 'K09_pantry', 3: 'K10_snake_waits', 4: 'K12_wall_of_dirt'}
    plug = [o for o in bpy.data.objects if o.get('kind') == 'plug']; hide_except(plug, [(T(1), T(9))], F)
    # K07 "so she dives into her hole, which goes straight down": nose-down in the shaft, squeezed, the snake arriving at the door
    STILL[0] = 1.0; hold(ham, 0, pose_rigid, (-0.03, YT, -0.15), head=0.0, pitch=math.radians(88), squash=0.82, feet_off={'HL': (0.03, 0, 0.02), 'HR': (0.03, 0, 0.02), 'FL': (0.06, 0, 0.0), 'FR': (0.06, 0, 0.0)}); cast.set_pouch(ham, 1.0, frame=F(T(0))); set_expression(ham, 'determined', frame=F(T(0)))
    snake_still('snakeK7', 0, [(0.2, YT + 0.02, 0.025), (0.32, YT + 0.05, 0.02), (0.5, YT + 0.0, 0.0), (0.7, YT + 0.08, 0.0), (0.9, YT + 0.02, 0.0), (1.1, YT + 0.1, 0.0), (1.3, YT + 0.05, 0.0), (1.6, YT + 0.12, 0.0), (2.0, YT + 0.1, 0.0), (2.4, YT + 0.1, 0.0)])
    view(0, -90, 4, 32, ('ham', 'snakehead', 'door'), fill=0.9)
    CAPS[0] = [('straight down', 'white')]; LABELS[0] = [('arrowdown', 'shaft', None, 'DROP SHAFT')]
    # K08 "she pushes dirt into the hole above her and shuts the door": standing up in the shaft, paws pressing the earth plug
    STILL[1] = 1.0; hold(ham, 1, pose_rigid, (0.037, YT, -0.29), head=0.0, pitch=math.radians(-80), feet_off={'FL': (0.03, 0, 0.11), 'FR': (0.03, 0, 0.11)})
    for fr in (F(T(1)), F(T(1) + STILL[1]), F(T(1) + SEG) - 1): bone_pitch(ham, fr, {'head': -25})
    cast.set_pouch(ham, 1.0, frame=F(T(1))); set_expression(ham, 'determined', frame=F(T(1)))
    snake_still('snakeK8', 1, [(0.07, YT, 0.03), (0.16, YT + 0.02, 0.03), (0.3, YT + 0.0, 0.0), (0.5, YT + 0.08, 0.0), (0.7, YT + 0.0, 0.0), (0.9, YT + 0.1, 0.0), (1.2, YT + 0.05, 0.0), (1.5, YT + 0.12, 0.0), (1.9, YT + 0.1, 0.0), (2.4, YT + 0.1, 0.0)])
    bpy.data.objects['snakeK8_tongue'].hide_render = False
    view(1, -90, 3, 32, ('ham', 'snakehead', 'door'), fill=0.9)
    CAPS[1] = [('shuts', 'white')]; LABELS[1] = [('word', 'plug', None, 'PLUG')]
    # K09 "she presses her cheeks with her paws, and the seeds pour out": sitting up at the pantry, a stream of seeds onto the pile
    jump_to(ham, (-0.4, YT, -0.418), math.pi, F(T(2))); act(ham, 'stand_sentinel', 2, 0, 2.0, ground=lambda x, y: -0.418, pitch_add={'head': 14})
    STILL[2] = 1.4; cast.set_pouch(ham, 0.55, frame=F(T(2))); set_expression(ham, 'happy', frame=F(T(2)))
    view(2, -90, 4, 40, ('ham', 'pile'), fill=0.95)
    sm = [common.toon('seedfall' + c, c) for c in ('#e7c27a', '#d8a85a', '#efd9a0')]; fall = []
    f9 = F(T(2) + STILL[2]); sc.frame_set(f9); cheek = stage.bone_world(ham, 'head', f9, 'head').lerp(stage.bone_world(ham, 'head', f9, 'tail'), 0.55)
    for i in range(26):
        u = i / 25; p = cheek.lerp(Vector((-0.55, YT - 0.03, -0.39)), u); p.z += 0.03 * math.sin(math.pi * u) - 0.0; p.y += 0.012 * math.sin(i * 2.3)
        o = common.prim('uv_sphere', 'seedfall', tuple(p), (0.0045, 0.0028, 0.0028), sm[i % 3], rot=(i, i * 0.7, i * 1.3), segments=8, ring_count=5); common.outline(o, 0.0006); fall.append(o)
    hide_except(fall, [(T(2), T(3))], F)
    CAPS[2] = [('pour out', 'white')]; LABELS[2] = [('word', 'pile', None, 'PANTRY')]
    # K10 "the snake is coiled right beside her door, waiting... she stays below, eating from her pantry"
    jump_to(ham, (-0.43, YT, -0.418), math.pi, F(T(3))); act(ham, 'bite_grass', 3, 0, 2.0, ground=lambda x, y: -0.418); STILL[3] = 1.3
    cast.set_pouch(ham, 0.0, frame=F(T(3))); set_expression(ham, 'happy', frame=F(T(3)))
    snake_still('snakeK10', 3, coil_path(0.3, YT + 0.12, head_dir=math.pi))
    view(3, -90, 17, 30, ('ham', 'coil'), fill=0.84)
    CAPS[3] = [('waiting', 'red')]; LABELS[3] = [('tag', None, None, 'next day')]
    # K12 "the snake shoves its head in, but all it hits is a wall of dirt": head down the shaft, snout on the plug; she is safe below
    jump_to(ham, (-0.14, YT, -0.384), 0.0, F(T(4))); act(ham, 'idle_breathe', 4, 0, 2.0, ground=lambda x, y: -0.384, pitch_add={'head': -22})
    STILL[4] = 1.3; cast.set_pouch(ham, 0.0, frame=F(T(4))); set_expression(ham, 'happy', frame=F(T(4)))
    snake_still('snakeK12', 4, [(0.0, YT, -0.097), (0.0, YT, -0.055), (0.0, YT, -0.01), (0.02, YT, 0.025), (0.1, YT + 0.02, 0.03), (0.25, YT + 0.05, 0.0), (0.45, YT + 0.0, 0.0), (0.7, YT + 0.08, 0.0), (1.0, YT + 0.0, 0.0), (1.3, YT + 0.1, 0.0), (1.7, YT + 0.05, 0.0), (2.2, YT + 0.1, 0.0)])
    view(4, -90, 3, 32, ('ham', 'snakehead', 'door'), fill=0.85)
    CAPS[4] = [('wall of dirt', 'white')]; LABELS[4] = [('cross', 'snout', None, '')]

# visibility: each snake only in its own beat
for k, objs in SNAKES.items(): hide_except(objs, [(T(k), T(k) + SEG)], F)
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.004; cd.clip_end = 300; camo = bpy.data.objects.new('cam', cd); sc.collection.objects.link(camo); sc.camera = camo
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9
hbody = bpy.data.objects['hamster_body']
def subject_points(k, name, f):
    if name == 'ham': return stage.eval_bbox(hbody, f)[0]
    if name in ('snakehead', 'snake', 'coil') and k in SNAKES:
        b = SNAKES[k][0]; _, V = stage.eval_bbox(b, f); ref = b.data.vertices
        if name == 'snakehead': idx = [i for i in range(len(ref)) if ref[i].co.x < 0.09]
        elif name == 'coil': idx = [i for i in range(len(ref)) if ref[i].co.x < 1.6]
        else: idx = range(len(ref))
        Q = [V[i] for i in idx]; lo = Vector([min(v[i] for v in Q) for i in range(3)]); hi = Vector([max(v[i] for v in Q) for i in range(3)])
        return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    if MODE == 'cutaway':
        P = dict(door=[Vector((-0.04, FY, 0.0)), Vector((0.04, FY, -0.05))], pile=[Vector((-0.66, FY, -0.42)), Vector((-0.46, FY, -0.34))])
        return P.get(name, [])
    P = dict(branch=[Vector((0.6, 0.2, 0.11)), Vector((0.73, 0.0, 0.09))])
    return P.get(name, [])
blockers = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('stubble', 'drygrass', 'savgrass', 'grass', 'wheat'))]
smalls = [o for o in bpy.data.objects if o.name.startswith(('thistle', 'tuft', 'drygrass')) and o.dimensions.x < 0.4]
blockers = [o for o in blockers if o not in smalls]
CAMS = {}
for k, (az, el, lens, subj, fill, band) in VIEWS.items():
    f = F(T(k) + STILL[k]); pts = sum([subject_points(k, n, f) for n in subj], [])
    loc, rot, shy = stage.fit_camera(pts, az, el, lens, fill=fill, band=band)
    if MODE != 'cutaway': loc.z = max(loc.z, G(loc.x, loc.y) + 0.035)
    CAMS[k] = (loc, rot, lens, shy, pts)
    sc.frame_set(f); print('DBG', k, 'rig', tuple(round(v, 3) for v in ham.location), tuple(round(math.degrees(v)) for v in ham.rotation_euler), 'pts', [tuple(round(v, 3) for v in p) for p in pts[:1] + pts[-1:]], 'cam', tuple(round(v, 3) for v in loc), flush=True)
    if MODE != 'cutaway': stage.corridor_clear(loc, pts, blockers, smalls, cam_rot=rot, lens=lens, behind=(KEYS.get(k, '').startswith('K03')))
for k, (loc, rot, lens, shy, pts) in CAMS.items():
    for fr in (F(T(k)), F(T(k) + STILL[k])):
        camo.location = loc; camo.rotation_euler = rot; cd.lens = lens; cd.shift_y = shy
        camo.keyframe_insert('location', frame=fr); camo.keyframe_insert('rotation_euler', frame=fr); cd.keyframe_insert('lens', frame=fr); cd.keyframe_insert('shift_y', frame=fr)
for fc in list(camo.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
frames = [F(T(k) + STILL[k]) for k in KEYS]
key_outlines(frames, px=2.6)
for k, key in KEYS.items():
    if ONLY and not any(key.startswith(o) for o in ONLY): continue
    f = F(T(k) + STILL[k]); sc.frame_set(f)
    # anchor points for post labels
    hb = lambda b, e='head': stage.bone_world(ham, b, f, e)
    pts = dict(nose=hb('head', 'tail'), tail=hb('tail2', 'tail'), ham=hb('chest'), pouch=hb('chest', 'tail') + Vector((0, 0, 0.02)))
    if MODE in ('surface', 'dawn'):
        pts['gap'] = Vector((0.9, 0.35, 0.09)); pts['snakehead'] = Vector((0.2, 0.2, 0.06))
    else:
        pts['shaft'] = Vector((0.0, FY, -0.2)); pts['plug'] = Vector((0.0, FY, -0.135)); pts['pile'] = Vector((-0.57, FY, -0.38)); pts['snout'] = Vector((0.0, FY + 0.1, -0.09))
    if k in SNAKES:
        b = SNAKES[k][0]; dg = bpy.context.evaluated_depsgraph_get(); me = b.evaluated_get(dg).to_mesh()
        vs = [b.matrix_world @ v.co for v in me.vertices]; b.evaluated_get(dg).to_mesh_clear()
        ref = [v for v in b.data.vertices]
        i0 = min(range(len(ref)), key=lambda i: ref[i].co.x); i1 = max(range(len(ref)), key=lambda i: ref[i].co.x)
        pts['snout'] = pts.get('snout') if MODE == 'cutaway' and k == 4 else vs[i0]; pts['stail'] = vs[i1]; pts['snakehead'] = vs[i0]
    P = project(pts, f); sc.frame_set(f)
    json.dump(dict(key=key, pts=P, caps=CAPS.get(k, []), labels=LABELS.get(k, [])), open(os.path.join(OUT, key + '.json'), 'w'), indent=1)
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True); print('KEY', key, flush=True)
print('KEYS DONE', flush=True)
