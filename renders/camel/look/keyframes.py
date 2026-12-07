# Camel, gate 5: key-frame stills on the approved look, one per story beat of the locked script (VO times in NOTES.md).
#   blender -b --factory-startup --python keyframes.py -- OUT mode=day|sunset|storm|drought|acacia|vein|water [samples=16] [only=K01,K03] [res=720]
# Writes OUT/<key>.png + OUT/<key>.json (2D anchor points, caption, labels for post_keys.py).
import bpy, sys, os, math, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); MODE = OPT.get('mode', 'day')
SAMPLES = int(OPT.get('samples', 16)); ONLY = OPT['only'].split(',') if 'only' in OPT else None; RES = int(OPT.get('res', 720))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, hero, desert, look, sky, motion, fx
from common import toon, outline, prim
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
so = desert.setup_scene(SAMPLES, res=(RES, RES * 16 // 9))
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 900; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
KEYS = []          # (key, loc, tgt, lens, caption, labels, anchors-fn)
BODIES = []; OWN = {}      # key -> objects visible only in that key
def shot(key, loc, tgt, lens, cap, labels=(), anchors=None, own=()):
    KEYS.append(dict(key=key, loc=Vector(loc), tgt=Vector(tgt), lens=lens, cap=cap, labels=list(labels), anchors=anchors or (lambda: {}), own=list(own)))
def furred(nm, camel=False):
    m = bpy.data.materials['zone_%s_body' % nm]
    if camel: look.fur(m, along=26, across=80, dark=(0.82, 0.8, 0.84), light=(1.1, 1.08, 1.04))
    else: look.fur(m, along=30, across=90, dark=(0.8, 0.78, 0.82), light=(1.1, 1.08, 1.04))
    BODIES.append(nm + '_body')
def mk_hero(nm, st, pos, head=0.0, mood='calm', scale=None, couch=False):
    r = hero.hero(nm, st, scale=scale, couch=couch); set_rest(r, pos, head); furred(nm); cast.set_mood(r, mood); return r
def mk_camel(nm, pos, head=0.0, mood='calm'):
    r = cast.camel(nm); set_rest(r, pos, head); furred(nm, True); cast.set_mood(r, mood); return r
def objs_of(r): return [r] + [o for o in r.children_recursive] + [motion.info(r)['ikobj'][k] for k in motion.info(r)['ikobj']]
def pose(r, bone, down=0.0):
    sg = motion.info(r)['pitch'][bone]; pb = r.pose.bones[bone]; pb.rotation_euler = (sg * math.radians(down), 0, 0)
def bw(r, bone, end='tail'):
    bpy.context.view_layer.update(); pb = r.pose.bones[bone]; return r.matrix_world @ (pb.tail if end == 'tail' else pb.head)
def feet(r):
    M = motion.info(r); return {k: o.location.copy() for k, o in M['ikobj'].items()}
def body_top(r):
    b = bpy.data.objects[r.name[:-4] + '_body']; bpy.context.view_layer.update()
    return max((b.matrix_world @ Vector(c)).z for c in b.bound_box)

if MODE in ('day', 'sunset', 'storm', 'drought', 'acacia', 'water', 'night'):
    G = desert.build_dunes(plain=MODE in ('drought',))
    desert.rock_outcrop((-38, 70, 0), 6.0)

def kneel(r):
    """camel couched on its pads: body lowered onto the chest pad, front legs folded under at the knee, hind legs tucked"""
    M = motion.info(r); s_ = M['s']; drop = (0.4 - 0.035) * 0.85 * s_ + 0.06 * s_
    r.location.z -= drop; bpy.context.view_layer.update(); R_ = r.matrix_world
    for ln, rest in M['legs'].items():
        x, y, z = rest
        q = Vector((x - (0.17 if ln[0] == 'F' else -0.2), y * 1.25, 0.0)) if ln[0] == 'F' else Vector((x + 0.2, y * 1.5, 0.0))
        w = R_ @ q; w.z = 0.02 * s_; M['ikobj'][ln].location = w
    for bn, bv in M['ikbend'].items():          # start the IK from a strong bend the natural way, so the legs fold (not poke into the sand)
        r.pose.bones[bn].rotation_euler = (math.copysign(1.2, bv), 0, 0)
    r['_state'] = '{}'
def V(tgt, heading, rel, el, dist, lens):
    """camera at `dist` from tgt, rel degrees round from the animal's facing (-90 = its right side), el degrees up"""
    az = heading + math.radians(rel); e = math.radians(el); t = Vector(tgt)
    return t + Vector((math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e))) * dist, t, lens
def shotv(key, v, cap, **kw): shot(key, v[0], v[1], v[2], cap, **kw)
SUN_DAY = Vector((60, 260, 120))
if MODE == 'day':
    desert.sun_disc(SUN_DAY, 4.0)
    # K01 hook "...it wouldn't last a single day": the small ancestor alone in the huge Sahara, scared, looking round
    h = math.radians(25); a0 = mk_hero('a0', 0, (0.0, 0.0, 0.0), h, 'scared'); pose(a0, 'neck', -15)
    shotv('K01_hook', V(bw(a0, 'chest', 'head') + Vector((0, 0, 0.05)), h, -70, 10, 2.5, 30), ('single day', 'red'), own=objs_of(a0), anchors=lambda: dict(hero=bw(a0, 'chest')))
    # K02 "it sinks to its ankles, and its soft feet start to burn": feet sunk in the sand, glowing hot, heat rising
    h = math.radians(-10); a1 = mk_hero('a1', 0, (6.0, 0.0, -0.03), h, 'scared'); pose(a1, 'neck', 5)
    fp = list(feet(a1).values()); hot = fx.heat_patches(a1, scale=0.62) + fx.heat_wisps(fp, 0.12, seed=2) + fx.sand_mounds(fp, 0.045)
    shotv('K02_feet_burn', V(bw(a1, 'chest', 'head') + Vector((0.05, 0, -0.08)), h, -65, 6, 1.45, 32), ('burn', 'red'), own=objs_of(a1) + hot,
          labels=[('thermo', 'foot', None, '70°C')], anchors=lambda: dict(foot=bw(a1, 'flR', 'tail'), hero=bw(a1, 'chest')))
    # K03 "That's the sand shoe": the same small body now standing ON the sand on wide two-toed pads
    h = math.radians(-25); a2 = mk_hero('a2', 1, (12.0, 0.0, 0.0), h, 'happy')
    shotv('K03_sand_shoe', V(bw(a2, 'chest', 'head') + Vector((0.05, 0, -0.12)), h, -55, 7, 1.35, 32), ('sand shoe', 'white'), own=objs_of(a2),
          labels=[('word', 'pad', None, 'SAND SHOE')],
          anchors=lambda: dict(pad=bw(a2, 'fpR', 'head') + Vector((0.0, 0, -0.01)), padL=bw(a2, 'fpR', 'head') + Vector((-0.035, -0.04, 0.0)), padR=bw(a2, 'fpR', 'head') + Vector((0.085, -0.04, 0.0)), hero=bw(a2, 'chest')))
    # K04 "That's the stilts": long legs lift the belly out of the hot air layer hugging the sand
    h = math.radians(-8); a3 = mk_hero('a3', 2, (18.0, 0.0, 0.0), h, 'happy'); hl = fx.hot_layer((18.0, 0.0), 2.4, 0.22)
    shotv('K04_stilts', V(bw(a3, 'chest', 'head') + Vector((0.05, 0, -0.15)), h, -85, 5, 2.3, 30), ('cooler air', 'white'), own=objs_of(a3) + hl,
          labels=[('word', 'leg', None, 'STILTS'), ('vbar', 'belly', 'ground', '')],
          anchors=lambda: dict(leg=bw(a3, 'flR', 'head'), belly=bw(a3, 'chest', 'head') + Vector((0, -0.06, -0.1)), ground=Vector((18.0, -0.06, 0.0)), hero=bw(a3, 'chest')))
    # K07 "its breath fogs up, and the water drips back in": head close, fog puff at the nose, drops running back in
    h = math.radians(-20); a5 = mk_hero('a5', 5, (30.0, 0.0, 0.0), h, 'calm')
    nose = bw(a5, 'head', 'tail'); fog = fx.breath_fog(nose, h) + fx.nose_xray(a5)
    shotv('K07_water_recycling', V(nose + Vector((-0.1, 0, -0.05)), h, -80, 4, 0.75, 36), ('drips back in', 'white'), own=objs_of(a5) + fog,
          labels=[('word', 'nose', None, 'WATER RECYCLING')], anchors=lambda: dict(nose=bw(a5, 'head', 'tail'), hero=bw(a5, 'head')))
elif MODE == 'sunset':
    sky.set_state('desert_sunset'); so.rotation_euler = (math.radians(80), 0, math.radians(170)); so.data.color = (1.0, 0.72, 0.5); so.data.energy = 3.2
    desert.grade_set((1.0, 0.8, 0.72)); desert.sun_disc((-40, 300, 22), 5.0)
    desert.acacia((-7.0, 9.0, G(-7.0, 9.0)), h=4.2, R_=3.2, seed=4)
    # K06 "from 34 degrees at dawn to 41 by sunset": the woolly long-legged body warm at sunset, thermometer at 41
    h = math.radians(-12); a6 = mk_hero('a6', 4, (0.0, 1.5, 0.0), h, 'calm')
    shotv('K06_heat_storage', V(bw(a6, 'chest', 'head') + Vector((0, 0, 0.05)), h, -70, 9, 1.75, 28), ('thick wool', 'white'), own=objs_of(a6),
          labels=[('rays', 'sun', 'wool', ''), ('word', 'wool', None, 'HEAT STORAGE'), ('thermo_at', 'tm', None, '41°C')], anchors=lambda: dict(hero=bw(a6, 'chest'), tm=bw(a6, 'head', 'tail') + Vector((0, 0, 0.42)), wool=bw(a6, 'hips', 'tail') + Vector((0, 0, 0.1)), sun=bw(a6, 'hips', 'tail') + Vector((-3.0, 2.0, 4.0))))
elif MODE == 'storm':
    sky.set_state('sandstorm'); so.data.energy = 3.0; so.data.color = (1.0, 0.82, 0.62)
    desert.grade_set((0.97, 0.86, 0.74)); desert.sandstorm(y=30.0)
    # K08 "blasts sand up its nose and into its eyes... it can't see": sand streaming into the open nose, eyes squeezed
    h = math.radians(-60); a7 = mk_hero('a7', 5, (0.0, 0.0, 0.0), h, 'scared'); pose(a7, 'neck', 8)
    nz = bw(a7, 'head', 'tail'); st = fx.sand_stream(nz, (0.0, 1.0, 0.15), seed=1, n=420); set_expression(a7, 'sleepy')
    shotv('K08_sandstorm', V(nz + Vector((-0.05, 0.05, -0.03)), h, -45, 6, 0.8, 36), ("can't see", 'red'), own=objs_of(a7) + st,
          anchors=lambda: dict(nose=bw(a7, 'head', 'tail'), hero=bw(a7, 'head')))
    # K09 "That's the sand guard": nostrils shut to thin slits, two rows of lashes, the sand bouncing off
    h = math.radians(-60); a8 = mk_hero('a8', 6, (8.0, 0.0, 0.0), h, 'determined')
    nz2 = bw(a8, 'head', 'tail'); st2 = fx.sand_stream(nz2, (0.0, 1.0, 0.15), seed=2, bounce=True, n=420)
    shotv('K09_sand_guard', V(nz2 + Vector((-0.05, 0.05, -0.03)), h, -45, 6, 0.8, 36), ('thin slits', 'white'), own=objs_of(a8) + st2,
          labels=[('word', 'eye', None, 'SAND GUARD')], anchors=lambda: dict(eye=bw(a8, 'head', 'head') + Vector((0.06, -0.04, 0.06)), hero=bw(a8, 'head')))
elif MODE == 'night':
    sky.set_state('desert_night'); so.data.color = (0.6, 0.7, 1.0); so.data.energy = 1.6; so.rotation_euler = (math.radians(55), 0, math.radians(30))
    desert.grade_set((0.55, 0.62, 0.9), mixcol=('#2b4a8c', 0.62)); sky.build('stars', loc=(0, 280, 70), size=6.0, n=120); sky.build('moon', loc=(-60, 270, 95), size=4.0)
    # K05 "you grow thick leather pads on its chest and knees that keep its belly off the ground": lying down on the pads at night
    h = math.radians(-15); k5 = mk_hero('k5', 3, (0.0, 1.0, 0.0), h, 'calm', couch=True)
    desert.grade_set((0.8, 0.85, 1.0), only=('zone_k5', 'k5', 'lid', 'brow'))
    glow = fx.heat_patches_at([bw(k5, 'chest', 'head') + Vector((0.05, 0, 0)), bw(k5, 'hips', 'head')], 0.35)
    shotv('K05_kneepads', V(bw(k5, 'chest', 'head') + Vector((-0.05, 0, 0.05)), h, -82, 8, 1.9, 30), ('off the ground', 'white'), own=objs_of(k5) + glow,
          labels=[('word', 'pad', None, 'KNEEPADS'), ('vbar', 'belly', 'ground', '')],
          anchors=lambda: dict(pad=k5.matrix_world @ Vector((0.33, -0.065, 0.04)), belly=k5.matrix_world @ Vector((0.0, -0.11, 0.33 - 0.22)), ground=k5.matrix_world @ Vector((0.0, -0.11, 0.0)), hero=bw(k5, 'chest')))
elif MODE == 'drought':
    so.data.energy = 4.2; desert.grade_set((1.03, 0.97, 0.9)); desert.dry_shrubs(n=40, dead=True, ring=(2.5, 24.0), seed=3)
    # K10 "everyone thinks is full of water, but it's up to 80 pounds of fat": glass hump showing packed fat
    h = math.radians(8); a9 = mk_hero('a9', 7, (0.0, 0.0, 0.0), h, 'happy')
    fat = fx.hump_xray(a9)
    shotv('K10_hump', V(bw(a9, 'chest', 'head') + Vector((0, 0, 0.0)), h, -82, 8, 2.2, 30), ('36 kilos', 'white'), own=objs_of(a9) + fat,
          labels=[('strike', 'hump', None, 'WATER'), ('word', 'hump', None, 'FAT')], anchors=lambda: dict(hump=fx.HUMP['top'], hero=bw(a9, 'chest')))
elif MODE == 'acacia':
    desert.acacia((1.5, 1.2, 0.0), h=2.5, R_=2.0, seed=2)
    # K11 "That's the thorn-proof mouth": neck stretched up toward the crown, thick lips closing on a thorny twig
    h = math.radians(20); b = mk_hero('b9', 9, (0.0, 0.0, 0.0), h, 'happy'); hero.stretch_neck(b, 0.3); pose(b, 'neck', -22); pose(b, 'head', 18)
    m = bw(b, 'jaw', 'tail'); desert.thorn_branch(m + Vector((-0.3, 0.04, 0.02)), length=0.75, seed=8)
    shotv('K11_thorn_mouth', V(m + Vector((-0.18, 0, -0.12)), h, -62, 4, 1.4, 32), ('thick and tough', 'white'),
          labels=[('word', 'mouth', None, 'THORN-PROOF MOUTH')], anchors=lambda: dict(mouth=bw(b, 'jaw', 'tail'), hero=bw(b, 'head')))
elif MODE == 'vein':
    sky.set_state('desert'); fx.vein((0.0, 0.0, 60.0)); fx.mouth_cones((200.0, 0.0, 60.0))
    # K12 "line its mouth with tough cones that push the thorns straight down": inside the mouth, cones lean back, the twig goes down
    shot('K12_mouth_cones', (200.0, -5.2, 60.0), (200.0, 0.0, 60.0), 35, ('straight down', 'white'), labels=[('word', 'cone', None, 'TOUGH CONES'), ('arrowdown', 'twig', None, '')],
         anchors=lambda: dict(cone=Vector((199.05, -0.1, 60.5)), twig=Vector((199.6, -0.3, 60.1))))
    shot('K13_blood', (0.0, -4.2, 60.0), (0.0, 0.0, 60.0), 35, ('flat ovals', 'white'), labels=[('word', 'oval', None, 'DESERT-PROOF BLOOD'), ('cross', 'jam', None, '')],
         anchors=lambda: dict(oval=Vector((1.6, -0.05, 60.1)), jam=Vector((-0.75, -0.1, 60.0))))
elif MODE == 'water':
    desert.waterhole((2.6, 0.6, 0.0)); desert.dry_shrubs(n=10, ring=(5, 14), seed=21)
    # K13 "gulps down 100 litres in ten minutes": the full camel drinking at the waterhole, litre counter
    c = mk_camel('camel', (-0.6, 0.15, 0.0), math.radians(5), 'happy')   # front feet stay on the sand, only the lips reach the water
    # dromedary drinking: legs straight under it, the long neck curves down so the lips reach the water
    c.location.z -= 0.2
    best = None
    for n1 in range(90, 116, 2):
        pose(c, 'neck', n1); pose(c, 'neck2', 0); pose(c, 'head', -30); z = bw(c, 'jaw', 'tail').z
        if best is None or abs(z - 0.03) < best[0]: best = (abs(z - 0.03), n1)
    pose(c, 'neck', best[1]); pose(c, 'neck2', 0); pose(c, 'head', -30)
    lips = bw(c, 'jaw', 'tail'); rp = fx.ripples(lips)
    for o in [o for o in bpy.data.objects if o.name.startswith('reed') and o.location.y > lips.y - 0.6 and abs(o.location.x - lips.x) < 2.2]:
        bpy.data.objects.remove(o, do_unlink=True)        # nothing between the camera and the gulp
    print('LIPS', tuple(round(v, 2) for v in lips), best, flush=True)
    shot('K14_drink', lips + Vector((1.3, 2.6, 0.9)), lips + Vector((-0.45, -0.15, 0.42)), 30, ('100 litres', 'white'), own=rp, labels=[('counter', 'hero', None, '100 L')], anchors=lambda: dict(hero=bw(c, 'chest')))

if BODIES: look.pass2(bodies=tuple(BODIES))
desert.black_ink()
# each key's own objects render only on its frame
allown = set(o.name for k in KEYS for o in k['own'])
for i, k in enumerate(KEYS):
    f = 10 + i
    for nm in allown:
        o = bpy.data.objects[nm]; mine = nm in set(x.name for x in k['own'])
        if o.type not in ('MESH', 'CURVE'): continue
        o.hide_render = not mine; o.keyframe_insert('hide_render', frame=f)
    cd.lens = k['lens']; cd.shift_y = -0.12; cam.location = k['loc']; cam.rotation_euler = (k['tgt'] - k['loc']).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for o in [cam, cd] + [bpy.data.objects[n] for n in allown]:
    ad = getattr(o, 'animation_data', None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(KEYS)), px=3.0)
for i, k in enumerate(KEYS):
    if ONLY and not any(k['key'].startswith(o) for o in ONLY): continue
    f = 10 + i; sc.frame_set(f)
    P = {}
    for nm, p in k['anchors']().items():
        c = world_to_camera_view(sc, cam, Vector(p)); P[nm] = (c.x, 1.0 - c.y, c.z)
    json.dump(dict(key=k['key'], pts=P, caps=[list(k['cap'])], labels=k['labels']), open(os.path.join(OUT, k['key'] + '.json'), 'w'), indent=1)
    sc.render.filepath = os.path.join(OUT, k['key'] + '.png'); bpy.ops.render.render(write_still=True); print('KEY', k['key'], flush=True)
print('KEYS DONE', flush=True)
