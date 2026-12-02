# Mountain goats v2 film (76.8 s, VO take 2): 35 shots locked to words.json (REWORK.md), beaver camera, reworked look.
#   blender -b --factory-startup --python build_film_v2.py -- OUT_DIR    -> OUT_DIR/film.blend + film_meta.json
# 60 fps timeline (motion clock); the 30 fps film is every other frame (f30 = (f60 + 1) / 2).
# Camera (studied from beaver-v3 film_anim.py): each shot is a held pose that drifts cam -> cam2 (smoothstep), then a fast
# eased glide (<= 0.42 s, small upward arc) into the next shot. Fixed 30 mm lens.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC); sys.path.insert(0, HERE)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); PI = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion, graphics as GX
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector, Matrix
import set as S
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world')
W = S.build(); G = W['ground']; face = W['face']; R = W['route']; wy = W['walk_y']; MZ = W['meadow_z']; NUR = [i for i, sg in enumerate(R) if sg.get('nursery')][0]; KL = len(R) - 1
print('SET %.1f s' % (time.time() - T0), flush=True)
mum = chars.ibex('mum'); kid = chars.ibex('kid', kid=True); cat = chars.snow_leopard('leopard'); wolf = chars.wolf('wolf'); goat2 = chars.ibex2('goat2')
VO_END = 76.8; NF = round(VO_END * 60) + 1
def F(t): return int(round(t * 60)) + 1
def P(i, x, dy=0.0): sg = R[i]; return (x, wy(sg, x) + dy, S._interp(sg['path'], x))
def M(x, y): return (x, y, MZ(x, y))
ST = dict(stance=(0.0, 0.05), lower=0.035)
_CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def GR(x, y):            # the real rock surface (ray down onto the set meshes), for the braking slab: hooves ON the rock, never hovering
    g = G(x, y); o = Vector((x, y, g + 0.6)); dg = bpy.context.evaluated_depsgraph_get()
    for _ in range(12):
        h = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=1.5)
        if not h[0]: return g
        n = h[4].name.lower()
        if n.startswith(_CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'scrape', 'mist', 'cloud')): o = h[1] - Vector((0, 0, 1e-4)); continue
        return h[1].z
    return g
APP_Y = min(face(x_, 0.3) for x_ in (-1.2, -0.8, -0.4, 0.0, 0.4)) - 0.3
EV = []
V3 = Vector

def hide(rig, t0, t1=None):
    for o in [rig] + list(rig.children_recursive):
        common.vis(o, F(t0), False)
        if t1 is not None: common.vis(o, F(t1), True)
# r5: small rock holds up the wall between the meadow foot and the two-finger lip (she bounds up and along them)
FACE_HOLDS = [(-0.65, 1.55), (0.3, 1.65), (0.85, 1.85), (1.4, 2.05), (1.95, 2.05)]
def _wall_y(x, z):     # the real rock wall (ray toward the cliff), same probe as add_face_holds.py
    dg_ = bpy.context.evaluated_depsgraph_get()
    for dz in (-0.02, 0.08, -0.12, 0.18):
        for y0 in (-3.0, -2.0, -1.0):
            o = Vector((x, y0, z + dz)); h = sc.ray_cast(dg_, o, Vector((0, 1, 0)), distance=8.0)
            for _ in range(12):
                if not h[0]: break
                n = h[4].name.lower()
                if not n.startswith('mountainside'):
                    o = h[1] + Vector((0, 1e-3, 0)); h = sc.ray_cast(dg_, o, Vector((0, 1, 0)), distance=8.0); continue
                return h[1].y
    return face(x, z)
bpy.context.view_layer.update(); HOLD_Y = [_wall_y(x, z) for x, z in FACE_HOLDS]
# r5b: her body stays >= 0.45 m off the real wall all along each bound (the wall bulges between holds): the body line of
# each hold = the nearest wall point over the bound (and her height) minus 0.45; the holds jut out to carry her there
_prev = (-0.55, 0.0)
BODY_Y = []
for x, z in FACE_HOLDS:
    ws = [_wall_y(_prev[0] + (x - _prev[0]) * u, _prev[1] + (z - _prev[1]) * u + 1.0 * 0.28 * u * (1 - u) + dz) for u in (0.25, 0.5, 0.75, 1.0) for dz in (0.15, 0.45)]
    BODY_Y.append(min(ws) - 0.45); _prev = (x, z)
def HP(i, off=None): x, z = FACE_HOLDS[i]; return (x, BODY_Y[i] - (0.0 if off is None else off), z)
def GH(x, y):          # the meadow/ledge ground, or the top of a face hold right under (x, y)
    g = G(x, y)
    for (hx, hz), hy, by in zip(FACE_HOLDS, HOLD_Y, BODY_Y):
        if abs(x - hx) < 0.20 and by - 0.24 < y < hy + 0.10: g = max(g, hz)
    return g
exec(open(os.path.join(HERE, 'add_face_holds.py')).read().replace("SAVE = 'save' in sys.argv", "SAVE = False"))   # the hold rocks themselves
def run(rig, plan, name):
    for t0, t1, act, kw, ex in plan:
        kw = dict(kw); gr = kw.pop('ground', G)
        apply(rig, act, (F(t0), F(t1) - 1 if t1 < VO_END else NF), ground=gr, **kw)
        if ex: set_expression(rig, ex, frame=F(t0))
        if act == 'hop': EV.extend([(t0 + 0.27 * (t1 - t0), 'jump', name), (t0 + 0.73 * (t1 - t0), 'hoof_land', name)])
        if act == 'gallop': EV.append((t0, 'gallop', name))
        if act == 'trot' and t1 - t0 > 0.4: EV.append((t0, 'run', name))
        if act == 'stalk': EV.append((t0 + 0.3, 'growl', name))
        if act == 'crouch_lash': EV.append((t0 + 0.2, 'snarl', name)); EV.extend((t0 + 0.6 + k * 0.71, 'lash', name) for k in range(int((t1 - t0 - 0.6) / 0.71)))
        if act == 'slide': EV.append((t0, 'pebble', 'grit spray'))
    print('  %s done %.1f s' % (name, time.time() - T0), flush=True)

# ================================================================= MUM
set_rest(mum, M(-2.4, -0.5), 2.7)
_st = json.loads(mum['_state']); _st['stance_cur'] = list(ST['stance']); mum['_state'] = json.dumps(_st)
MUM = [(0.00, 0.60, 'idle_breathe', dict(stance=ST['stance']), 'happy'),                           # drops into the meadow
       (0.60, 1.15, 'bite_grass', dict(stance=ST['stance']), 'calm'),                                    # grazing
       (1.15, 1.45, 'gallop', dict(flow=True, path=[(-0.65, BODY_Y[0] - 0.42, MZ(-0.65, BODY_Y[0] - 0.42))], **ST), 'scared'),   # to just in front of the first shelf                         # bolts the instant it moves
       (1.45, 2.07, 'hop', dict(path=[(-0.65, BODY_Y[0] - 0.75, 1.55 + 0.45), HP(0)], height=0.05, ground=GH, feet_add={'FL': (-0.13, 0.0, 0.0), 'FR': (-0.13, 0.0, 0.0), 'HL': (0.13, 0.0, 0.0), 'HR': (0.13, 0.0, 0.0)}, **ST), 'determined'),               # crouch, push, arc, land: hold to hold
       (2.07, 2.69, 'hop', dict(path=[HP(1)], height=0.28, ground=GH, feet_add={'FL': (-0.13, 0.0, 0.0), 'FR': (-0.13, 0.0, 0.0), 'HL': (0.13, 0.0, 0.0), 'HR': (0.13, 0.0, 0.0)}, **ST), 'determined'),
       (2.69, 3.31, 'hop', dict(path=[HP(2)], height=0.26, ground=GH, feet_add={'FL': (-0.13, 0.0, 0.0), 'FR': (-0.13, 0.0, 0.0), 'HL': (0.13, 0.0, 0.0), 'HR': (0.13, 0.0, 0.0)}, **ST), 'determined'),
       (3.31, 3.93, 'hop', dict(path=[HP(3)], height=0.24, ground=GH, feet_add={'FL': (-0.13, 0.0, 0.0), 'FR': (-0.13, 0.0, 0.0), 'HL': (0.13, 0.0, 0.0), 'HR': (0.13, 0.0, 0.0)}, **ST), 'determined'),
       (3.93, 4.55, 'hop', dict(path=[HP(4)], height=0.22, ground=GH, feet_add={'FL': (-0.13, 0.0, 0.0), 'FR': (-0.13, 0.0, 0.0), 'HL': (0.13, 0.0, 0.0), 'HR': (0.13, 0.0, 0.0)}, **ST), 'determined'),
       (4.55, 5.30, 'hop', dict(path=[(2.45, BODY_Y[4], 2.05 + 0.22), P(1, 2.6)], height=0.05, head=0.0, **ST), 'determined'),   # forward past the shelf, then down                       # drops onto the two-finger lip
       (5.30, 5.80, 'walk', dict(path=[P(1, 2.72)], head=0.0, follow_slope=True, **ST), 'determined'),               # brakes and balances
       (5.80, 7.24, 'idle_breathe', dict(head=0.0, **ST), 'determined'),                                             # STOPPED through "just two fingers wide"
       (7.24, 7.75, 'walk', dict(path=[P(1, 3.0)], head=0.0, follow_slope=True, **ST), 'determined'),               # only then moves on
       (7.75, 8.40, 'hop', dict(path=[P(2, 4.1)], height=0.42, head=0.0, **ST), 'determined'),
       (8.40, 9.70, 'idle_breathe', dict(head=0.0, **ST), 'determined'),
       (9.70, 11.55, 'idle_breathe', dict(head=0.0, target=M(-0.3, 0.7), **ST), 'calm'),
       (11.55, 11.95, 'trot', dict(path=[P(2, 4.35)], head=0.0, **ST), 'determined'),
       (11.95, 12.75, 'hop', dict(path=[P(3, 5.45)], height=0.5, head=0.0, **ST), 'determined'),
       (12.75, 16.36, 'idle_breathe', dict(head=0.0, **ST), 'happy'),
       (16.36, 17.10, 'idle_breathe', dict(head=0.0, feet_add={'FR': (0.04, 0.0, 0.07)}, **ST), 'calm'),
       (17.10, 17.78, 'idle_breathe', dict(head=0.0, **ST), 'calm'),
       (17.78, 18.50, 'idle_breathe', dict(head=0.0, feet_add={'FR': (0.03, 0.0, 0.06)}, **ST), 'calm'),
       (18.50, 20.30, 'idle_breathe', dict(head=0.0, **ST), 'calm'),
       (20.30, 22.80, 'idle_breathe', dict(head=0.0, feet_add={'FR': (-0.07, 0.0, 0.15)}, **ST), 'calm'),
       (22.80, 25.40, 'idle_breathe', dict(head=0.0, **ST), 'calm'),
       (25.40, 28.16, 'walk', dict(path=[P(3, 5.75)], head=0.0, follow_slope=True, **ST), 'scared'),
       (28.16, 30.32, 'idle_breathe', dict(head=0.0, ground=GR, **ST), 'determined'),
       (30.32, 32.70, 'slide', dict(path=[P(3, 6.2)], head=0.0, ground=GR, **ST), 'scared'),
       (32.70, 35.22, 'idle_breathe', dict(head=0.0, ground=GR, **ST), 'determined'),
       (35.22, 35.85, 'hop', dict(path=[P(4, 7.45)], height=0.45, head=0.0, **ST), 'determined'),
       (35.85, 36.30, 'trot', dict(path=[P(4, 7.65)], head=0.0, follow_slope=True, **ST), 'scared'),
       (36.30, 42.48, 'idle_breathe', dict(head=0.0, **ST), 'calm'),
       (42.48, 44.88, 'bite_grass', dict(head=0.0, **ST), 'calm'),
       (44.88, 49.00, 'idle_breathe', dict(head=0.0, target=P(NUR, 10.5), **ST), 'calm'),
       (49.00, 49.60, 'trot', dict(path=[P(4, 8.1)], head=0.0, follow_slope=True, **ST), 'determined'),
       (49.60, 50.50, 'hop', dict(path=[P(NUR, 9.75)], height=0.5, head=0.0, **ST), 'determined'),
       (50.50, 51.30, 'walk', dict(path=[P(NUR, 10.35)], **ST), 'happy'),
       (51.30, 53.60, 'lick', dict(**ST), 'happy'),                                                     # licks the kid's forehead
       (53.60, 76.80, 'idle_breathe', dict(**ST), 'happy')]
run(mum, MUM, 'mum')
# ================================================================= KID
set_rest(kid, P(NUR, 12.25, 0.05), PI)
KID = [(0.00, 50.30, 'idle_breathe', {}, 'calm'),
       (50.30, 51.20, 'trot', dict(path=[P(NUR, 11.5, 0.05)]), 'happy'),                                  # trots to mum
       (51.20, 53.60, 'lean_in', {}, 'sleepy'),                                                            # leans in, eyes closing
       (53.60, 65.40, 'idle_breathe', dict(target=P(NUR, 10.3)), 'happy'),
       (65.40, 66.30, 'turn_in_place', dict(angle=-PI), 'calm'),
       (66.30, 67.10, 'trot', dict(path=[P(NUR, 12.25, 0.05)], head=0.0), 'determined'),
       (67.10, 68.20, 'shiver', {}, 'scared'),
       (68.20, 74.72, 'idle_breathe', dict(head=0.0), 'calm'),
       (74.72, 75.70, 'walk', dict(path=[P(NUR, 12.85, 0.05)], head=0.0), 'determined'),
       (75.70, 76.80, 'idle_breathe', dict(head=0.0, feet_add={'FL': (0.2, 0.0, 0.0), 'FR': (0.2, 0.0, 0.0)}), 'determined')]      # front hooves out onto the thin lip
run(kid, KID, 'kid')
# ================================================================= LEOPARD
set_rest(cat, M(-5.6, -1.6), 0.4)
LEO = [(0.00, 1.15, 'crouch_lash', dict(target=M(-2.4, -0.5)), 'determined'),                            # drops in (open meadow), crouches
       (1.15, 1.87, 'gallop', dict(flow=True, path=[M(-3.3, -0.6), M(-0.95, 0.1)]), 'determined'),                 # explodes after her
       (1.87, 3.02, 'crouch_lash', dict(target=HP(1)), 'determined'),                                               # coils at the foot of the wall
       (3.02, 3.47, 'hop', dict(path=[(-0.65, BODY_Y[0] - 0.55, 1.55 + 0.4), HP(0, 0.1)], height=0.05, ground=GH), 'determined'),   # crouch, leap up over the lip                       # leaps up once she is well above
       (3.47, 3.70, 'crouch_lash', dict(target=HP(2), feet_add={'FL': (0.22, 0.0, 0.22)}, ground=GH), 'determined'),  # claws up at her
       (3.70, 4.10, 'hop', dict(path=[(-0.6, BODY_Y[0] - 0.6, 1.55 + 0.15), M(-0.5, 0.4)], height=0.05), 'determined'),   # pushes off and drops down                                   # drops back
       (4.10, 4.50, 'walk', dict(path=[M(-0.25, 0.75)]), 'determined'),                                   # skids to the edge
       (4.50, 10.30, 'crouch_lash', dict(target=P(1, 2.5)), 'determined'),
       (10.30, 11.00, 'crouch_lash', dict(target=P(2, 4.1), feet_add={'FL': (0.22, 0.0, 0.1)}), 'determined'),
       (11.00, 30.00, 'crouch_lash', dict(target=P(2, 4.1)), 'determined'),
       (30.00, 40.00, 'walk', dict(path=[M(-2.0, 0.2), M(-6.0, 0.2)]), 'calm'),
       (40.00, 55.84, 'idle_breathe', dict(target=M(-3.0, -1.1)), 'determined'),
       (55.84, 56.50, 'stalk', dict(path=[M(-4.9, -0.85)]), 'determined'),
       (56.50, 57.90, 'gallop', dict(path=[M(-4.2, -0.8)]), 'determined'),                               # sprints at the goat (she's gone first)
       (57.90, 58.60, 'trot', dict(path=[M(-3.55, -0.75)]), 'determined'),                                # lands where she was: empty
       (58.60, 59.20, 'idle_breathe', dict(target=M(-3.2, -3.5)), 'determined'),                           # looks round (3/4 to camera)
       (59.20, 60.40, 'gallop', dict(path=[M(-1.8, 0.2), M(-0.35, 0.7)]), 'determined'),
       (60.40, 71.30, 'crouch_lash', dict(target=P(4, 7.6)), 'determined'),
       (71.30, 72.30, 'hop', dict(path=[M(-0.25, 0.72)], height=0.55), 'determined'),
       (72.30, 76.80, 'crouch_lash', dict(target=P(NUR, 11.6)), 'determined')]
run(cat, LEO, 'leopard')
# ================================================================= WOLF (meadow only)
set_rest(wolf, M(-0.4, -2.7), 2.6)
WOL = [(0.00, 55.84, 'idle_breathe', {}, 'calm'),
       (55.84, 56.50, 'stalk', dict(path=[M(-0.6, -1.9)]), 'determined'),
       (56.50, 57.90, 'gallop', dict(path=[M(-1.4, -1.75)]), 'determined'),                                # sprints in from the right, south of her line (never within 1 m of her)                                # sprints in from the right                              # sprints at the goat (she's gone first)
       (57.90, 58.60, 'trot', dict(path=[M(-1.9, -2.05)]), 'determined'),                                # stops where she was headed off, 3/4 to camera                                  # stops at her spot, right of the leopard, facing the camera (3/4)
       (58.60, 60.40, 'idle_breathe', dict(target=M(-3.0, -4.0)), 'determined'),
       (60.40, 66.00, 'walk', dict(path=[M(-2.5, -2.4), M(-5.0, -4.0)]), 'calm'),
       (66.00, 70.00, 'idle_breathe', {}, 'calm'),
       (70.00, 76.80, 'idle_breathe', {}, 'calm')]
run(wolf, WOL, 'wolf'); hide(wolf, 0.0, 54.6)
# ================================================================= GOAT2 (meadow grazer that escapes up the cliff)
set_rest(goat2, M(-3.0, -1.1), 0.6)
G2 = [(0.00, 57.05, 'bite_grass', {}, 'calm'),
      (57.05, 57.65, 'hop', dict(path=[M(-1.9, 0.3)], height=0.42), 'scared'),                          # bolts before they reach her
      (57.65, 58.25, 'hop', dict(path=[(-0.8, APP_Y, MZ(-0.8, APP_Y))], height=0.4), 'scared'),
      (58.25, 58.85, 'hop', dict(path=[P(0, 0.45)], height=0.35, **ST), 'determined'),
      (58.85, 59.25, 'trot', dict(path=[P(0, 1.05)], head=0.0, follow_slope=True, **ST), 'determined'),
      (59.25, 59.85, 'hop', dict(path=[P(1, 2.45)], height=0.4, head=0.0, **ST), 'determined'),
      (59.85, 60.30, 'slide', dict(path=[P(1, 2.62)], head=0.0, **ST), 'scared'),                         # on the thin lip a hoof skids: she slips...
      (60.30, 60.65, 'trot', dict(path=[P(1, 2.95)], head=0.0, follow_slope=True, **ST), 'determined'),   # ...recovers and runs on
      (60.65, 61.25, 'hop', dict(path=[P(2, 4.1)], height=0.42, head=0.0, **ST), 'determined'),
      (61.25, 61.50, 'trot', dict(path=[P(2, 4.35)], head=0.0, **ST), 'determined'),
      (61.50, 62.20, 'hop', dict(path=[P(3, 5.45)], height=0.5, head=0.0, **ST), 'determined'),
      (62.20, 63.10, 'trot', dict(path=[P(3, 6.2)], head=0.0, follow_slope=True, **ST), 'determined'),
      (63.10, 63.75, 'hop', dict(path=[P(4, 7.45)], height=0.45, head=0.0, **ST), 'determined'),
      (63.75, 76.80, 'idle_breathe', dict(head=0.0, **ST), 'calm')]
run(goat2, G2, 'goat2'); hide(goat2, 0.0, 54.6); hide(goat2, 66.2)

# ================================================================= drop-in intro: each animal falls into place, squash + stretch + dust
DUST = []
def dust_puff(loc, t0, n=6, r=0.22, life=0.55, name='dust'):
    import random as _r
    rr = _r.Random(int(t0 * 100))
    for k in range(n):
        a_ = 2 * PI * k / n + rr.uniform(-0.3, 0.3); c0 = V3(loc) + V3((math.cos(a_) * r * 0.3, math.sin(a_) * r * 0.3, 0.03))
        d = common.prim('ico_sphere', name, c0, (0.001, 0.001, 0.001), common.toon('dust', '#ead9b8'), subdivisions=1); common.outline(d, 0.004); d['kind'] = 'fx'; d.visible_shadow = False
        common.vis(d, 1, False); common.vis(d, F(t0), True); common.vis(d, F(t0 + life), False)
        for f in range(F(t0), F(t0 + life) + 1, 2):
            u = (f - F(t0)) / (life * 60.0); sz = r * 0.45 * math.sin(PI * min(1.0, u * 1.2)) + 0.001
            d.location = c0 + V3((math.cos(a_) * r * 1.4 * u, math.sin(a_) * r * 1.4 * u, 0.05 * u)); d.scale = (sz, sz, sz * 0.6)
            d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f)
        DUST.append(d)
def drop_in(rig, t0, t1, h=2.6):
    base = rig.name.replace('_rig', ''); objs = [rig] + [o for o in bpy.data.objects if o.name.startswith(base + '_ik_')]
    for o in objs:
        fc = [c for c in o.animation_data.action.fcurves if c.data_path == 'location' and c.array_index == 2][0]
        for kp in fc.keyframe_points:
            fr_ = kp.co[0]
            if fr_ < F(t1):
                u = max(0.0, (fr_ - F(t0)) / (F(t1) - F(t0))); kp.co[1] += h * (1 - u * u); kp.handle_left[1] = kp.handle_right[1] = kp.co[1]
    s0 = rig.scale.copy()
    for f, k in ((1, (0.92, 0.92, 1.12)), (F(t1) - 2, (0.9, 0.9, 1.18)), (F(t1) + 2, (1.18, 1.18, 0.7)), (F(t1) + 9, (0.95, 0.95, 1.08)), (F(t1) + 15, (1, 1, 1))):
        rig.scale = V3([s0[i] * k[i] for i in range(3)]); rig.keyframe_insert('scale', frame=f)
    rig.scale = s0
    for o in [rig] + list(rig.children_recursive): common.vis(o, 1, False); common.vis(o, F(t0), True)
    sc.frame_set(F(t1) + 1); dust_puff(pos(rig), t1, n=10, r=0.5)
    EV.append((t1, 'hoof_land' if rig is mum else 'leopard_burst', 'drop-in ' + base))
def pos(r): return r.matrix_world.translation.copy()
drop_in(mum, 0.05, 0.45, h=1.3); drop_in(cat, 0.05, 0.45, h=1.3)        # both fall together        # short drops: the whole fall stays in frame
# dust kicked up by the chase: puffs behind the leopard and the goat every 0.16 s, and where she leaps onto the lip
for rig, a_, b_ in ((cat, 1.15, 1.8), (mum, 1.15, 1.45)):
    t_ = a_
    while t_ < b_:
        sc.frame_set(F(t_)); dust_puff(pos(rig) - (rig.matrix_world.to_3x3() @ V3((0.35, 0, 0))), t_, n=4, r=0.22, life=0.5); t_ += 0.06    # sprint: dust kicked up every stride
sc.frame_set(F(1.45)); dust_puff(pos(mum), 1.45, n=5, r=0.2)
# ================================================================= props + graphics
def bw(r, b, at='head'): return r.matrix_world @ getattr(r.pose.bones[b], at)
def show(objs, t0, t1):
    for o in objs: common.vis(o, 1, False); common.vis(o, F(t0), True); common.vis(o, F(t1), False)
def grow(objs, t0, axis='xyz'):
    for o in objs:
        s0 = o.scale.copy()
        for f, k in ((F(t0), 0.001), (F(t0) + 8, 1.15), (F(t0) + 14, 1.0)):
            o.scale = V3([s0[i] * (k if 'xyz'[i] in axis else 1.0) for i in range(3)]); o.keyframe_insert('scale', frame=f)
        o.scale = s0
# shot 5: measure + two fingers across the lip at her front hoof
sc.frame_set(F(6.35)); h5 = bw(mum, 'fpR'); hx = h5.x + 0.02; zt = S._interp(R[1]['path'], hx); yw = face(hx, zt) + 0.06; ye = yw - R[1]['w']   # she runs the narrow lip 1 here
# (owner: no fingers; the width measure is drawn in post on the anchors lip_front / lip_back)
TONGUE = common.prim('uv_sphere', 'mum_tongue', (0, 0, 0), (0.028, 0.011, 0.006), common.toon('tongue', '#e5838f'), segments=12, ring_count=8)
common.outline(TONGUE, 0.0015); TONGUE['kind'] = 'char'
jb = mum.pose.bones['jaw']; TONGUE.parent = mum; TONGUE.parent_type = 'BONE'; TONGUE.parent_bone = 'jaw'
TONGUE.location = (0, jb.length * 0.15, 0.0); TONGUE.rotation_euler = (0, 0, PI / 2)
for f in range(1, F(54.0), 2):
    t_ = (f - 1) / 60.0; k = max(0.0, math.sin(2 * PI * 1.7 * t_)) if 51.45 < t_ < 53.5 else 0.0
    TONGUE.scale = (0.028 * (0.05 + k), 0.011 * (0.05 + k), 0.006 * (0.05 + k)); TONGUE.keyframe_insert('scale', frame=f)
EV.extend([(51.5, 'bleat', 'kid nuzzles'), (52.1, 'lick', ''), (52.7, 'lick', '')])
# shot 6: the 50-storey tower rises from the gorge floor beside the face
TOW = GX.tower(16.0, -24.0, S.FLOOR, 150.0)
show(TOW, 7.24, 10.14)
for o in TOW:
    o.location = (0, 0, -150.0); o.keyframe_insert('location', frame=F(7.6)); o.location = (0, 0, 0.0); o.keyframe_insert('location', frame=F(8.9))
MIST = [o for o in bpy.data.objects if o.name.startswith('gorge_mist')]
for o in MIST: common.vis(o, F(7.24), False); common.vis(o, F(10.14), True)
EV.append((7.6, 'glide', 'tower rises'))
# shot 7: pebbles fall from the lip under the leopard's paw
for k in range(4):
    pb = common.prim('ico_sphere', 'pebble', (0, -40, -300), (0.03, 0.026, 0.024), common.toon('pebble', '#a58c78'), subdivisions=1)
    common.outline(pb, 0.003); pb['kind'] = 'fx'; show([pb], 10.85, 13.0)
    sc.frame_set(F(10.85)); p0 = bw(cat, 'fpL') + V3((0.05 + 0.03 * k, -0.05 * k, -0.02))
    for f in range(F(10.85), F(13.0) + 1, 2):
        tt = (f - F(10.85)) / 60.0; pb.location = p0 + V3((0.05 * tt, -0.25 * tt, -4.9 * tt * tt)); pb.rotation_euler = (tt * 8, tt * 5 + k, 0)
        pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_euler', frame=f)
EV.append((10.9, 'pebble', 'leopard paw slips'))
# shots 14/16: grit skitters down the slab; scrape lines behind the dewclaws
for k in range(8):
    c = common.prim('ico_sphere', 'grit', (0, -40, -300), (0.014, 0.012, 0.01), common.toon('pebble', '#a58c78'), subdivisions=1); common.outline(c, 0.002); c['kind'] = 'fx'
    t0 = 26.8 if k < 3 else 30.5 + 0.25 * (k - 3); show([c], t0, t0 + 2.8)
    for f in range(F(t0), F(t0 + 2.8) + 1, 2):
        sc.frame_set(f); hh = bw(mum, 'hpR' if k % 2 else 'hpL', 'tail'); tt = (f - F(t0)) / 60.0
        x = hh.x + 0.05 + 0.5 * tt + 0.02 * k; zz = S._interp(R[3]['path'], min(x, 6.4)) + 0.012 - (0.0 if x < 6.4 else 24.0 * (x - 6.4) ** 2)
        c.location = (x, hh.y - 0.04 * (k % 3), zz); c.keyframe_insert('location', frame=f)
sc.frame_set(F(30.32))
for k, b_ in enumerate(('hpR', 'hpL')):
    a = bw(mum, b_, 'tail'); z0_ = S._interp(R[3]['path'], a.x) + 0.004
    V = [(0, -0.008, 0), (0, 0.008, 0), (0.45, 0.008, S._interp(R[3]['path'], a.x + 0.45) - z0_ + 0.004 - 0.004), (0.45, -0.008, S._interp(R[3]['path'], a.x + 0.45) - z0_)]
    me = bpy.data.meshes.new('scrape'); me.from_pydata(V, [], [(0, 1, 2, 3)]); me.update(); me.materials.append(common.toon('scrape', '#5e4434'))
    o = bpy.data.objects.new('scrape', me); sc.collection.objects.link(o); o['kind'] = 'fx'; o.visible_shadow = False; o.location = (a.x - 0.01, a.y, z0_)
    show([o], 30.4, 36.0); o.scale = (0.001, 1, 1); o.keyframe_insert('scale', frame=F(30.4)); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=F(32.7))
for k in range(3):
    pb = common.prim('ico_sphere', 'pebble', (0, -40, -300), (0.025, 0.022, 0.02), common.toon('pebble', '#a58c78'), subdivisions=1)
    common.outline(pb, 0.003); pb['kind'] = 'fx'; show([pb], 59.95, 62.0)
    sc.frame_set(F(59.95)); p0 = bw(goat2, 'fpR') + V3((0.03 * k, -0.08, -0.02))
    for f in range(F(59.95), F(62.0) + 1, 2):
        tt = (f - F(59.95)) / 60.0; pb.location = p0 + V3((0.04 * tt, -0.3 * tt, -4.9 * tt * tt)); pb.rotation_euler = (tt * 8, tt * 4 + k, 0)
        pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_euler', frame=f)
EV.append((59.95, 'pebble', 'goat slips on the lip'))
# shot 18: a rock chunk breaks under a hoof and falls away into the gorge
chunk = common.prim('ico_sphere', 'chunk', (0, -40, -300), (0.06, 0.05, 0.04), common.toon('chunk', '#b5866b'), subdivisions=1); common.outline(chunk, 0.004); chunk['kind'] = 'fx'
show([chunk], 36.4, 40.0); sc.frame_set(F(36.4)); c0 = bw(mum, 'fpR') + V3((0.04, -0.12, -0.04))
for f in range(F(36.4), F(40.0) + 1, 2):
    tt = (f - F(36.4)) / 60.0; chunk.location = c0 + V3((0.08 * tt, -0.5 * tt, -4.9 * tt * tt)); chunk.rotation_euler = (tt * 9, tt * 4, 0)
    chunk.keyframe_insert('location', frame=f); chunk.keyframe_insert('rotation_euler', frame=f)
EV.append((36.45, 'pebble', 'rock chunk breaks off'))
# shots 20/23: the view circle, level around her head (parented to her body, not her head)
CIRC = GX.view_circle(0.95)
for o in CIRC:
    common.vis(o, 1, False); common.vis(o, F(40.3), True); common.vis(o, F(42.48), False); common.vis(o, F(47.92), True); common.vis(o, F(49.7), False)
    sc.frame_set(F(40.4)); hp = mum.matrix_world.inverted() @ bw(mum, 'head')
    o.parent = mum; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (hp.x + 0.05, hp.y, hp.z + 0.03)
    for f, k in ((F(40.3), 0.001), (F(41.1), 1.0), (F(47.92), 0.001), (F(48.6), 1.0)):
        o.scale = (k, k, 1); o.keyframe_insert('scale', frame=f)
EV.append((40.3, 'glide', 'view circle sweeps open'))
# shot 21: pupils stay level while her head is down; a level line through them
PUPILS = [o for o in mum.children_recursive if o.name.startswith('mum_pupil')]
BASIS = {o.name: o.matrix_basis.copy() for o in PUPILS}
for o in PUPILS: o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_euler', frame=1)
for f in range(F(42.3), F(45.2) + 1):
    sc.frame_set(f); hb = mum.pose.bones['head']; bone = mum.data.bones['head']; Mw = mum.matrix_world.to_3x3()
    v = (mum.matrix_world @ hb.tail) - (mum.matrix_world @ hb.head); v0 = Mw @ (bone.tail_local - bone.head_local)
    L = (Mw @ V3((0, 1, 0))).normalized(); pv = (v - L * v.dot(L)).normalized(); q0 = (v0 - L * v0.dot(L)).normalized()
    ang = math.atan2(q0.cross(pv).dot(L), q0.dot(pv))
    for o in PUPILS:
        o.matrix_basis = BASIS[o.name]; bpy.context.view_layer.update(); c = o.matrix_world.translation.copy()
        o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(-ang, 4, L) @ Matrix.Translation(-c) @ o.matrix_world
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
for o in PUPILS: o.matrix_basis = BASIS[o.name]; o.keyframe_insert('location', frame=F(45.2) + 1); o.keyframe_insert('rotation_euler', frame=F(45.2) + 1)
LEVEL = GX.measure((0, -0.25, 0), (0, 0.25, 0), w=0.006, head=0.0001, name='levelline', color='#ffffff')
show([LEVEL], 43.10, 44.88)
for f in range(F(43.1), F(44.88) + 1, 2):
    sc.frame_set(f); ps = [o.matrix_world.translation for o in PUPILS]; c = (ps[0] + ps[1]) / 2
    LEVEL.location = (c.x, c.y, c.z); LEVEL.keyframe_insert('location', frame=f)
# shot 22: footholds light up one by one
for k, (i, x) in enumerate(((4, 7.95), (4, 8.15), (NUR, 9.75), (NUR, 10.2))):
    r_ = GX.ring((x, wy(R[i], x) + 0.03, S._interp(R[i]['path'], x) + 0.02)); show([r_], 45.5 + 0.45 * k, 47.92); grow([r_], 45.5 + 0.45 * k)
print('PROPS %.1f s' % (time.time() - T0), flush=True)

# ================================================================= camera: 35 shots, held pose + slow push, fast eased glides
TS = [0.00, 0.86, 1.70, 4.66, 5.88, 7.24, 10.14, 12.18, 14.86, 16.36, 17.78, 20.16, 23.72, 25.40, 28.16, 30.32, 33.78, 35.22, 37.98, 40.20,
      42.48, 44.88, 47.92, 49.76, 52.02, 54.72, 55.84, 58.86, 61.00, 64.26, 66.10, 68.20, 71.14, 72.96, 74.72, VO_END]
def at(t): sc.frame_set(F(t))
def pos(r): return r.matrix_world.translation.copy()
def hoof(): return bw(mum, 'fpR') + V3((0.02, 0.0, -0.03))
def dew():
    d = [o for o in mum.children_recursive if o.name.startswith('mum_dewclaw')]
    d = min(d, key=lambda o: (o.matrix_world.translation - (pos(mum) + V3((0, -2, 0)))).length); return d.matrix_world @ V3(d.data.vertices[0].co)
def eye(): return min((o.matrix_world.translation for o in mum.children_recursive if o.name.startswith('mum_eye')), key=lambda v: v.y)
def headc(r=mum): return (bw(r, 'head') + bw(r, 'head', 'tail')) / 2
def push(c, t, k=0.12, side=0.0):
    c, t = V3(c), V3(t); d = t - c; s_ = V3((d.y, -d.x, 0)).normalized() * d.length * side; return (c + d * k + s_, t + s_ * 0.5)
CAMS = []
def S1(): c, t = V3((-4.7, -9.2, 2.0)), V3((-4.7, 0.0, 0.6)); return (c, t) + push(c, t, 0.08, 0.02)
def S2(): c, t = CAMS[0][2], CAMS[0][3]; return (c, t) + push(c, t, 0.22)
def S3():
    at(1.8); m0 = pos(mum); at(4.5); m1 = pos(mum)
    return (m0 + V3((0.6, -3.8, 1.5)), m0 + V3((0.6, 0.6, 0.35)), m1 + V3((-0.4, -3.4, 1.4)), m1 + V3((0.0, 0.6, 0.3)))
def S4():
    at(4.8); m0 = pos(mum); at(5.8); m1 = pos(mum)
    return (m0 + V3((0.1, -3.3, 0.65)), m0 + V3((0.1, 0.3, 0.15)), m1 + V3((0.1, -3.2, 0.6)), m1 + V3((0.0, 0.3, 0.12)))
def S5():                    # tracks her hooves along the narrow lip as she runs it
    at(5.95); a0 = bw(mum, 'fpR'); at(6.75); a1 = bw(mum, 'fpR')
    o = V3((0.44, -0.27, 0.09)); g = V3((0.0, 0.11, -0.03))
    return (a0 + o, a0 + g, a1 + o, a1 + g)
def S6(): return (V3((3.5, -10.5, 2.2)), V3((3.5, 3.0, 0.3)), V3((8.0, -205.0, -70.0)), V3((8.0, 0.0, -80.0)))
def S7(): c, t = V3((-1.25, -0.85, 0.32)), V3((2.6, 2.7, 1.6)); return (c, t) + push(c, t, 0.08, 0.02)
def S8(): at(13.0); m = pos(mum); c, t = m + V3((0.35, -2.4, 0.45)), m + V3((0.1, 0.2, 0.4)); return (c, t) + push(c, t, 0.12)
def S9(): at(15.0); h = hoof(); m = pos(mum); return (m + V3((0.4, -2.2, 0.55)), m + V3((0.15, 0.2, 0.3)), h + V3((0.35, -0.5, 0.12)), h)
def S10(): at(16.8); h = hoof(); c, t = h + V3((0.14, -0.11, 0.035)), h; return (c, t) + push(c, t, 0.12)
def S11(): at(18.2); h = hoof(); c, t = h + V3((0.01, -0.17, 0.02)), h; return (c, t) + push(c, t, 0.1, 0.02)
def S12(): at(21.5); h = hoof(); c, t = h + V3((0.06, -0.2, 0.0)), h + V3((0, 0, 0.02)); return (c, t) + push(c, t, 0.1)
def S13(): at(24.0); h = hoof(); c, t = h + V3((0.13, -0.12, 0.04)), h; return (c, t) + push(c, t, 0.15)
def S14():
    at(25.5); m0 = pos(mum); at(28.0); m1 = pos(mum)
    return (m0 + V3((0.2, -3.2, 0.45)), m0 + V3((0.1, 0.2, 0.2)), m1 + V3((0.2, -3.1, 0.45)), m1 + V3((0.1, 0.2, 0.2)))
def S15(): at(29.0); d = dew(); c, t = d + V3((-0.2, -0.16, 0.05)), d; return (c, t) + push(c, t, 0.1)
def S16(): at(30.5); d0 = dew(); at(32.6); d1 = dew(); return (d0 + V3((-0.06, -0.4, 0.09)), d0, d1 + V3((-0.06, -0.4, 0.09)), d1)      # on the dewclaws as they dig in
def S17(): at(34.0); d = dew(); c, t = d + V3((-0.08, -0.22, 0.04)), d; return (c, t) + push(c, t, 0.1)
def S18(): at(36.5); m = pos(mum); c, t = m + V3((0.6, -1.75, 1.35)), m + V3((0.0, 0.0, -0.35)); return (c, t) + push(c, t, 0.06)      # her on the lip, the drop below
def S19(): at(39.0); e = eye(); c, t = e + V3((0.07, -0.24, 0.02)), e; return (c, t) + push(c, t, 0.1)
def S20(): at(41.0); h = bw(mum, 'head'); c, t = h + V3((-0.5, -0.9, 3.4)), h + V3((0.1, 0, 0)); return (c, t) + push(c, t, -0.08)
def S21(): at(43.5); h = headc(); c, t = h + V3((0.1, -0.95, 0.12)), h; return (c, t) + push(c, t, 0.1)
def S22(): at(46.0); m = pos(mum); c, t = m + V3((-1.35, -1.0, 0.8)), m + V3((1.4, 0.25, 0.45)); return (c, t) + push(c, t, 0.06)      # over her shoulder, footholds ahead
def S23(): at(48.5); h = headc(); c, t = h + V3((0.3, -1.9, 1.9)), h; return (c, t) + push(c, t, 0.06)
def S24(): c, t = V3((8.6, -6.2, 3.2)), V3((8.9, 2.5, 3.1)); return (c, t) + push(c, t, 0.08, 0.02)
def S25(): at(52.3); m = pos(mum); k_ = pos(kid); c_ = (m + k_) / 2; c, t = c_ + V3((0.1, -1.7, 0.45)), c_ + V3((0.0, 0.2, 0.45)); return (c, t) + push(c, t, 0.1)
def S26(): c, t = V3((-2.95, -3.25, 0.6)), V3((-3.0, -1.0, 0.33)); return (c, t) + push(c, t, 0.06)      # close: the grazing goat ~1/3 of the frame
def S27(): c, t = V3((-3.0, -3.9, 0.75)), V3((-3.0, -1.0, 0.33)); return (c, t) + push(c, t, -0.06)     # predators sprint in from both sides
def S28():
    at(59.0); g0 = pos(goat2); at(60.9); g1 = pos(goat2)       # kept back: the drop shows below her as she slips and runs on
    return (g0 + V3((0.9, -3.4, 0.9)), g0 + V3((0.3, 0.3, 0.2)), g1 + V3((0.6, -3.6, 1.0)), g1 + V3((0.2, 0.3, 0.2)))
def S29():
    at(61.2); g0 = pos(goat2); at(64.0); g1 = pos(goat2)       # tracks her along the lips, ~1/5 of the frame
    return (g0 + V3((0.5, -3.6, 0.9)), g0 + V3((0.3, 0.3, 0.3)), g1 + V3((0.4, -3.6, 0.9)), g1 + V3((0.2, 0.3, 0.3)))
def S30(): c, t = V3((-1.9, -1.4, 0.45)), V3((4.4, 2.4, 1.45)); return (c, t) + push(c, t, 0.06, 0.01)     # escape terrain: over the stuck leopard up the lips to her
def S31(): at(66.7); k_ = pos(kid); c, t = k_ + V3((0.05, -1.65, 0.32)), k_ + V3((0.05, 0.2, 0.32)); return (c, t) + push(c, t, 0.08)      # side-on, kid eye level
def S32(): at(70.0); k_ = pos(kid); return (k_ + V3((-0.4, -2.2, -2.0)), k_ + V3((0.0, 0.3, -0.6)), k_ + V3((-0.3, -1.6, 0.35)), k_ + V3((0.0, 0.3, 0.25)))
def S33(): c, t = V3((-1.35, -0.75, 0.42)), V3((1.4, 1.9, 1.35)); return (c, t) + push(c, t, 0.05)        # leopard big in the foreground, the cliff above
def S34(): c, t = CAMS[32][2], CAMS[32][3]; return (c, t, c + V3((-0.1, -0.15, 0.1)), t + V3((0.5, 0.2, 0.35)))      # same view, easing up toward the nursery
def S35(): at(76.0); k_ = pos(kid); c, t = k_ + V3((0.75, -1.5, 0.35)), k_ + V3((0.2, 0.2, 0.0)); return (c, t) + push(c, t, 0.08)
FN = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29,
      S30, S31, S32, S33, S34, S35]
for fn in FN: CAMS.append(tuple(V3(v) for v in fn()))
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cpose(i, t):
    c, tg, c2, t2 = CAMS[i]; k = sm((t - TS[i]) / (TS[i + 1] - TS[i])); return c.lerp(c2, k), tg.lerp(t2, k)
GL = [min(0.42, 0.35 * (TS[i + 1] - TS[i]), 0.35 * (TS[i + 2] - TS[i + 1])) for i in range(len(CAMS) - 1)]
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.clip_end = 3000; cam.data.lens = 30; sc.camera = cam
tgt = bpy.data.objects.new('cam_target', None); sc.collection.objects.link(tgt)
tt_ = cam.constraints.new('TRACK_TO'); tt_.target = tgt; tt_.track_axis = 'TRACK_NEGATIVE_Z'; tt_.up_axis = 'UP_Y'
si = 0
for f in range(1, NF + 1):
    t = (f - 1) / 60.0
    while si + 1 < len(CAMS) and t >= TS[si + 1]: si += 1
    c, tg = cpose(si, t)
    if si + 1 < len(CAMS) and t > TS[si + 1] - GL[si]:
        b = TS[si + 1]; g = GL[si]; w = sm((t - (b - g)) / (2 * g)); c2, t2 = cpose(si + 1, b + 0.001); dist = (c2 - c).length
        c = c.lerp(c2, w) + V3((0, 0, 1)) * 0.06 * min(dist, 20) * math.sin(PI * w); tg = tg.lerp(t2, w)
    if si > 0 and t < TS[si] + GL[si - 1]:
        b = TS[si]; g = GL[si - 1]; w = sm((t - (b - g)) / (2 * g)); c0, t0 = cpose(si - 1, b - 0.001); dist = (c - c0).length
        c = c0.lerp(c, w) + V3((0, 0, 1)) * 0.06 * min(dist, 20) * math.sin(PI * w); tg = t0.lerp(tg, w)
    cam.location = c; tgt.location = tg; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
# chase camera (shots 1-3): start wide, move behind the leopard (over its shoulder), swing in front of both
def fwd_of(r, f):
    sc.frame_set(max(1, f - 6)); a_ = pos(r); sc.frame_set(min(NF, f + 6)); b_ = pos(r); d_ = (b_ - a_); d_.z = 0
    return d_.normalized() if d_.length > 1e-3 else (r.matrix_world.to_3x3() @ V3((1, 0, 0)))
sm_c = None; sm_t = None
CH_END = F(4.66) + 25
for f in range(1, CH_END + 1):
    t = (f - 1) / 60.0
    cw = cam.animation_data.action.fcurves; base_c = V3([fc.evaluate(f) for fc in cw if fc.data_path == 'location'][:3])
    base_t = V3([fc.evaluate(f) for fc in tgt.animation_data.action.fcurves if fc.data_path == 'location'][:3])
    sc.frame_set(f); L_ = pos(cat); G_ = pos(mum); mid = (L_ + G_) / 2 + V3((0, 0, 0.35))
    fl = fwd_of(cat, f); sc.frame_set(f); sl = V3((-fl.y, fl.x, 0))
    behind = (L_ - fl * 1.9 + V3((0, 0, 0.85)) - sl * 0.45, G_ + V3((0, 0, 0.35)))
    fg = fwd_of(mum, f); sc.frame_set(f); sg = V3((-fg.y, fg.x, 0))
    front = (V3((0.35, -1.25, 1.05)), mid)                                     # at the lip, looking back: both run at camera
    goatcam = (V3((-2.3, -3.4, 0.45)), V3((-2.4, -0.5, 0.6)))             # wider + lower, open meadow: the whole drop in frame
    leocam = (V3((-5.45, -4.5, 0.45)), V3((-5.6, -1.6, 0.6)))
    widecam = (V3((-4.0, -7.0, 1.0)), V3((-4.0, -1.0, 0.35)))            # both: she grazes, it crouches... and attacks
    if t < 0.43: c, tg_ = goatcam
    elif t < 0.55: w = sm((t - 0.43) / 0.12); c, tg_ = goatcam[0].lerp(leocam[0], w), goatcam[1].lerp(leocam[1], w)
    elif t < 0.95: c, tg_ = leocam
    elif t < 1.1: w = sm((t - 0.95) / 0.15); c, tg_ = leocam[0].lerp(widecam[0], w), leocam[1].lerp(widecam[1], w)
    elif t < 1.35: c, tg_ = widecam
    elif t < 1.65: w = sm((t - 1.35) / 0.3); c, tg_ = widecam[0].lerp(behind[0], w), widecam[1].lerp(behind[1], w)
    elif t < 2.8: c, tg_ = behind
    elif t < 3.4: w = sm((t - 2.8) / 0.6); c, tg_ = behind[0].lerp(front[0], w), behind[1].lerp(front[1], w)
    elif t < 4.66: c, tg_ = front
    else: w = sm((f - F(4.66)) / 25.0); c, tg_ = front[0].lerp(base_c, w), front[1].lerp(base_t, w)
    a_ = 1.0 if t < 1.35 else 0.25                                          # no lag on the quick drop-in cuts
    sm_c = c if sm_c is None else sm_c.lerp(c, a_); sm_t = tg_ if sm_t is None else sm_t.lerp(tg_, a_)
    cam.location = sm_c; tgt.location = sm_t; cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f)
EV.extend([(1.2, 'glide', 'behind the leopard'), (2.8, 'glide', 'swing in front of the chase')])
for i in range(len(CAMS) - 1):
    if (CAMS[i + 1][0] - CAMS[i][2]).length > 2.0: EV.append((TS[i + 1] - GL[i], 'glide', 'to shot %d' % (i + 2)))
EV.extend([(53.3, 'bleat', 'kid reunion'), (66.3, 'bleat', 'kid close'), (0.9, 'leopard_burst', '')])
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.frame_start, sc.frame_end = 1, NF; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 12
key_outlines(range(1, NF + 1, 4), px=3.6)
key_outlines(range(1, NF + 1, 4), px=4.4, only=set(o for r in (mum, kid, cat, wolf, goat2) for o in r.children_recursive))     # crisper character outlines
print('CAMERA %.1f s' % (time.time() - T0), flush=True)
# ================================================================= beats for check_all (subject per shot, in the film camera)
SUBJ = {1: ['mum_rig', 'leopard_rig'], 3: ['mum_rig'], 4: ['mum_rig'], 7: ['leopard_rig'], 8: ['mum_rig'], 14: ['mum_rig'], 18: ['mum_rig'],
        22: ['mum_rig'], 24: ['mum_rig'], 25: ['mum_rig', 'kid_rig'], 26: ['goat2_rig'], 27: ['goat2_rig', 'leopard_rig', 'wolf_rig'], 29: ['goat2_rig'],
        28: ['goat2_rig'], 29: ['leopard_rig'], 31: ['kid_rig'], 32: ['kid_rig'], 33: ['leopard_rig'], 34: ['kid_rig'], 35: ['kid_rig']}
CH = []
for i in range(len(TS) - 1):
    t, e = TS[i], TS[i + 1]
    for a in SUBJ.get(i + 1, []): CH.append(dict(actor=a, action='shot%d' % (i + 1), f0=F(t + 0.3 * (e - t)), f1=F(t + 0.75 * (e - t)), subject=True, camera='cam'))
for rig, plan in ((mum, MUM), (kid, KID), (cat, LEO), (wolf, WOL), (goat2, G2)):
    for t0, t1, act, kw, ex in plan:
        CH.append(dict(actor=rig.name, action=act, f0=F(t0), f1=F(t1), subject=False, camera=None, target=list(kw['target']) if (act == 'crouch_lash' and 'target' in kw) else None))
sc['beats'] = json.dumps(CH)
ms = bpy.data.objects['mountainside']; ztop = max((ms.matrix_world @ v.co).z for v in ms.data.vertices if abs((ms.matrix_world @ v.co).x - 3.5) < 1.0)
AW = dict(lip_front=(hx, ye, zt + 0.005), lip_back=(hx, yw - 0.06, zt + 0.005), lip_edge=(hx, ye, zt), two_fingers=(hx + 0.24, (yw + ye) / 2, zt + 0.02), cliff_top=(3.5, face(3.5, ztop), ztop), cliff_bottom=(3.5, face(3.5, S.FLOOR), S.FLOOR),
          tower_top=(16.0, -24.0, S.FLOOR + 150.0), foothold_1=P(4, 7.95), foothold_2=P(4, 8.15), foothold_3=P(NUR, 9.75), foothold_4=P(NUR, 10.2),
          meadow_n=M(-3.0, 1.6), meadow_s=M(-3.0, -3.8), meadow_w=M(-6.0, -1.1), meadow_e=M(0.0, -1.1), cliff_face=(5.2, face(5.2, 1.2), 1.2), nursery=P(NUR, 11.0))
EV.sort()
json.dump(dict(anchor_world={k: list(v) for k, v in AW.items()}, shot_t=TS, vo_end=VO_END, glide=GL,
               events=[dict(t=round(t, 3), f30=int(round(t * 30)) + 1, type=k, detail=d) for t, k, d in EV]), open(os.path.join(OUT, 'film_meta.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend'))
print('FILM BUILD DONE %d frames %.1f s' % (NF, time.time() - T0))
