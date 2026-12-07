# Camel, gate 5: ~15 s motion test of the hardest moves, on the approved look (low quality).
#   blender -b --factory-startup --python motiontest.py -- OUT clip=A|B [samples=2] [res=432] [frames=a-b]
#   A (7 s): the short-legged body (sand shoes) plods over the hot sand, belly in the shimmering hot layer; POP: its legs
#            grow into stilts (sand puff, squash-and-stretch), and it paces on (real camel pace: both legs on one side together),
#            the camera rising with it into the cooler air.
#   B (8 s): under the acacia the neck stretches up to the thorny twigs, the first bite stabs (flinch, scared), POP: thick
#            lips, then it bites through the thorns and chews, happy.
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); CLIP = OPT.get('clip', 'A')
SAMPLES = int(OPT.get('samples', 2)); RES = int(OPT.get('res', 432))
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, hero, desert, look, motion, fx
from common import toon, outline, prim
from lib3 import key_outlines
from motion import set_rest, apply
from mathutils import Vector
FPS = 30
def F(t): return int(round(t * FPS)) + 1
motion.FPS = FPS
motion.PHASES['walk'] = {'HL': 0.0, 'FL': 0.06, 'HR': 0.5, 'FR': 0.56}      # camels PACE: both legs on one side move together
sc = bpy.context.scene; sc.render.fps = FPS
so = desert.setup_scene(SAMPLES, res=(RES, RES * 16 // 9))
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.01; cd.clip_end = 900; cd.shift_y = -0.1
camo = bpy.data.objects.new('cam', cd); sc.collection.objects.link(camo); sc.camera = camo
BODIES = []
def mk(nm, st, pos, head, mood='calm'):
    r = hero.hero(nm, st); set_rest(r, pos, head); look.fur(bpy.data.materials['zone_%s_body' % nm], along=30, across=90, dark=(0.8, 0.78, 0.82), light=(1.1, 1.08, 1.04))
    BODIES.append(nm + '_body'); cast.set_mood(r, mood); return r
def kids(r): return [r] + list(r.children_recursive)
def show(objs, f_on=None, f_off=None):
    for o in objs:
        if o.type != 'MESH': continue
        o.hide_render = f_on is not None and f_on > 1; o.keyframe_insert('hide_render', frame=1)
        if f_on is not None and f_on > 1: o.hide_render = False; o.keyframe_insert('hide_render', frame=f_on)
        if f_off is not None: o.hide_render = True; o.keyframe_insert('hide_render', frame=f_off)
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == 'hide_render':
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def key_cam(f, loc, tgt, lens):
    camo.location = loc; camo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    camo.keyframe_insert('location', frame=f); camo.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
def puff(c, f, size=0.35, n=10, seed=1):
    """upgrade pop: a ring of soft sand puffs bursting out and shrinking away over 12 frames"""
    import random
    rnd = random.Random(seed); M = desert._soft('puff', '#f3d6a6', 0.75); out = []
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.2, 0.2); d = Vector((math.cos(a), math.sin(a) * 0.6, rnd.uniform(0.1, 0.6)))
        o = prim('uv_sphere', 'puff', Vector(c), (1, 1, 1), M, segments=12, ring_count=8)
        for fr, dist, s in ((f - 1, 0.0, 0.001), (f, 0.2, 0.5), (f + 5, 0.75, 1.0), (f + 12, 1.0, 0.001)):
            o.location = Vector(c) + d * size * dist; o.scale = (size * 0.35 * s,) * 3
            o.keyframe_insert('location', frame=fr); o.keyframe_insert('scale', frame=fr)
        out.append(o)
    return out
def pop_scale(r, f, base):
    for fr, k in ((f, 0.85), (f + 3, 1.12), (f + 6, 0.96), (f + 9, 1.0)):
        r.scale = (base * (2 - k) ** 0.5, base * (2 - k) ** 0.5, base * k); r.keyframe_insert('scale', frame=fr)
    r.scale = (base,) * 3; r.keyframe_insert('scale', frame=f - 1)

G = desert.build_dunes(plain=(CLIP == 'B'))
if CLIP == 'A':
    N = F(7.0); sc.frame_start, sc.frame_end = 1, N; desert.sun_disc((60, 260, 120), 4.0)
    h = 0.0; T_POP = 2.8; path = [(-1.6, 0.0, 0.0), (0.0, 0.0, 0.0), (1.8, 0.05, 0.0), (3.2, 0.1, 0.0)]
    hl = fx.hot_layer((0.6, 0.0), 4.0, 0.22)
    a = mk('s1', 1, path[0], h, 'scared'); b = mk('s2', 2, path[0], h, 'happy')
    # both rigs walk the same path, same distance at every frame (the swap at the pop keeps the body where it was)
    apply(a, 'walk', (1, N), path=path[1:], ground=G, speed=0.45)
    apply(b, 'walk', (1, N), path=path[1:], ground=G, speed=0.45)
    show(kids(a), None, F(T_POP)); show(kids(b), F(T_POP), None)
    sc.frame_set(F(T_POP)); pp = b.matrix_world.translation.copy()
    pop_scale(b, F(T_POP), b.scale[0]); pf = puff(pp + Vector((0, 0, 0.1)), F(T_POP), 0.45)
    cast.set_mood(a, 'scared', frame=1); cast.set_mood(b, 'happy', frame=F(T_POP))
    def at(t, r): sc.frame_set(F(t)); return r.matrix_world.translation.copy()
    # one continuous camera: low and close on the hot belly, then rising with the body as the legs grow
    for t, r, off, z, lens in ((0.0, a, (0.45, -1.35), 0.22, 30), (T_POP - 0.3, a, (0.55, -1.3), 0.22, 30), (T_POP + 0.7, b, (0.8, -2.0), 0.5, 28),
                               (5.0, b, (0.9, -2.1), 0.62, 28), (7.0, b, (0.85, -2.1), 0.66, 28)):
        p = at(t, r); key_cam(F(t), p + Vector((off[0], off[1], z)), p + Vector((0.15, 0, 0.2 if r is a else 0.48)), lens)
else:
    N = F(8.0); sc.frame_start, sc.frame_end = 1, N
    desert.acacia((1.5, 1.2, 0.0), h=2.5, R_=2.0, seed=2)
    h = math.radians(20); T_POP = 4.6
    a = mk('s7', 7, (0.0, 0.0, 0.0), h, 'determined'); b = mk('s9', 9, (0.0, 0.0, 0.0), h, 'happy')
    M7 = motion.info(a); M9 = motion.info(b)
    def bk(r, f, bone, down=None, scale=None):
        pb = r.pose.bones[bone]; M = motion.info(r)
        if down is not None: pb.rotation_euler = (M['pitch'][bone] * math.radians(down) + M['ikbend'].get(bone, 0.0), 0, 0); pb.keyframe_insert('rotation_euler', frame=f)
        if scale is not None: pb.scale = (1, scale, 1); pb.keyframe_insert('scale', frame=f)
    # the short neck stretches up into the crown, the head reaches the twig, first bite, a thorn stabs: flinch
    for t, nd, hd, sc_ in ((0.0, 0, 0, 1.0), (0.6, -8, 5, 1.0), (1.8, -22, 18, 1.9), (2.6, -24, 12, 1.95), (3.1, -24, 22, 1.95), (3.25, -14, 30, 1.85), (3.9, -18, 26, 1.9), (T_POP - 0.05, -22, 18, 1.9)):
        bk(a, F(t), 'neck', nd, sc_); bk(a, F(t), 'head', hd)
    for t, jd in ((2.6, 0), (2.8, 14), (3.0, 0)): bk(a, F(t), 'jaw', jd)
    cast.set_mood(a, 'determined', frame=1); cast.set_mood(a, 'scared', frame=F(3.15))
    # POP: thick lips (the long neck is now built in, so this rig keeps neck scale 1), then it bites through and chews, happy
    for t, nd, hd in ((T_POP, -22, 18), (5.2, -24, 12), (8.0, -24, 12)): bk(b, F(t), 'neck', nd, 1.0); bk(b, F(t), 'head', hd)
    for k in range(9):
        t = 5.3 + 0.3 * k; bk(b, F(t), 'jaw', 12 if k % 2 == 0 else 0)
    cast.set_mood(b, 'happy', frame=F(T_POP))
    show(kids(a), None, F(T_POP)); show(kids(b), F(T_POP), None)
    sc.frame_set(F(T_POP)); bpy.context.view_layer.update()
    m = b.matrix_world @ b.pose.bones['jaw'].tail
    desert.thorn_branch(m + Vector((-0.3, 0.04, 0.02)), length=0.75, seed=8)
    pop_scale(b, F(T_POP), b.scale[0]); puff(m, F(T_POP), 0.25, n=8)
    p0 = Vector((0, 0, 0)); rt = Vector((math.cos(h - math.radians(60)), math.sin(h - math.radians(60)), 0))
    key_cam(1, p0 + rt * 2.2 + Vector((0, 0, 0.9)), p0 + Vector((0.3, 0.1, 0.85)), 30)
    key_cam(F(2.0), m + rt * 1.4 + Vector((0, 0, -0.05)), m + Vector((-0.15, 0, -0.12)), 32)
    key_cam(F(5.0), m + rt * 1.0 + Vector((0, 0, -0.02)), m + Vector((-0.1, 0, -0.08)), 34)
    key_cam(N, m + rt * 0.95 + Vector((0.05, 0, 0.0)), m + Vector((-0.1, 0, -0.08)), 34)
look.pass2(bodies=tuple(BODIES)); desert.black_ink()
key_outlines(range(1, N + 1, 6), px=2.4)
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(OUT, CLIP + '_')
fr = OPT.get('frames');
if fr: sc.frame_start, sc.frame_end = map(int, fr.split('-'))
bpy.ops.render.render(animation=True); print('MOTION DONE', CLIP, flush=True)
