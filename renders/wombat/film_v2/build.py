# Wombat vs dingo v3 animatic build: the whole film (script v4 locked, VO take 2, 152 s) on the locked look (bru3D style).
# aadi's 26 director notes on animatic v1 (2026-12-04 8:32 PM IST) are built in here, one block per line of the script.
# Main changes from v2: a visual for every line, faster camera (framing changes every 1-2 s), the mound from aadi's photo
# (arch hole, no ring), the hook = her face in that hole, real digging (the tunnel is solid soil until she digs it, roots snap,
# dirt flies back), pouch / gut / water x-rays, swirly eyes, dingo in a bush, cartoon sprints with a sprinter run-past, several
# burrows, bite + skid side view, head bonks, daze stars, hungry dingo, teeth / claws -> butt ending, body-overlap check on
# every 2nd frame of the whole film.
#   blender -b --factory-startup --python build.py -- OUT_DIR [check]
# Writes OUT_DIR/film.blend (30 fps, 1080x1920) and OUT_DIR/shots.json (labels/signs for post_film.py).
import bpy, bmesh, sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); LOOK = os.path.normpath(os.path.join(HERE, '..', 'look_v2')); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (HERE, LOOK, SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))): sys.path.insert(0, p)
import chars
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'work'); os.makedirs(OUT, exist_ok=True)
T0 = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, look, rigbase, motion, trees
import set as S, world
from lib3 import key_outlines
from motion import apply
from rigbase import set_expression
FPS = 30; DUR = 152.4
def F(t): return int(round(t * FPS)) + 1
NF = F(DUR)
V = Vector; H = math.pi / 2
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 12; sc.frame_start, sc.frame_end = 1, NF
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)

# cutaway window (digging): the front ground sinks at IN0 and is back at IN1 (IN1 is inside the sky tilt, so nobody sees it return)
IN0, IN1 = 15.4, 44.0
Wd = world.build(F=F, outside=[(0.0, IN0), (IN1, DUR + 1)], sink_at=IN0, bx=-23.0); W = Wd['W']; G = W['ground']; YC, FY = Wd['YC'], Wd['FY']
BX, BY, HZ, HR, MOUTH = Wd['BX'], Wd['BY'], Wd['HZ'], Wd['HR'], Wd['MOUTH']; HERO = Wd['HERO']
TUN = S.TUNNEL; R = S.R; ROOMX = 3.2
def pathz(x): return S._path_z(x)
_GM = bpy.data.materials['wood_floor']                             # the ground's own material: one colour everywhere (aadi v4 note 8)
for _o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'far_floor']: _o.data.materials[0] = _GM
FRONT_FAR = common.box('front_far', -200, 200, -260, -15.8, -0.4, -0.012, [_GM]); FRONT_FAR['kind'] = 'set'
for _i, (_x0, _x1, _y0, _y1) in enumerate(((-200, -29.9, -15.8, 260), (59.9, 200, -15.8, 260), (-29.9, 59.9, 29.9, 260))):   # past the ground slab: same red dirt
    _b = common.box('side_far%d' % _i, _x0, _x1, _y0, _y1, -0.4, -0.006, [_GM]); _b['kind'] = 'set'
_b = common.box('gap_floor', -30.0, -17.9, -16.0, 5.0, -0.3, -0.003, [_GM]); _b['kind'] = 'set'    # (v5a) the moved door sat over a hole in the set
_rf = random.Random(31)
for i_ in range(80):                                              # aadi v4 note 2: open woodland in front too (it looked like a barren void)
    x_, y_ = _rf.uniform(-50, 30), _rf.uniform(-70, -9.5)
    S.gum((x_, y_, -0.012), h=_rf.uniform(3.2, 5.2), seed=300 + i_, leaf=_rf.choice(['#a3b393', '#9cad8a', '#aab99b']), bark='#ece6da')
for i_ in range(26):
    x_, y_ = _rf.uniform(-26, 10), _rf.uniform(-15, -7.5)
    trees.build('bush', loc=(x_, y_, 0.0), radius=_rf.uniform(0.3, 0.5), leaf=_rf.choice(['#8a9a6a', '#7d8f62', '#98a676']), seed=400 + i_)
import prairie
prairie.GRASS_COLS[:] = ['#a3a868', '#b2b276', '#959b5c']
prairie.build('tallgrass', x0=-40, x1=25, y0=-45, y1=-15.9, z=-0.012, height=0.32, density=0.5, seed=77)
for o in bpy.data.objects:
    if o.name.startswith('turf_lid'): common.vis(o, 1, False); common.vis(o, F(IN0), True); common.vis(o, F(IN1), False)

# time of day: midday -> (sky tilt at 42.9-43.75) night -> waiting days time-lapse -> day for the ending (= the hook: seamless loop)
TODK = [('day', 0.0), ('day', 42.95), ('dusk', 43.55), ('night', 44.15), ('night', 125.3), ('dawn', 126.2), ('day', 127.4), ('dusk', 128.6), ('night', 129.8),
        ('dawn', 131.0), ('day', 132.4)]
for st, t in TODK:
    S.set_time(st, frame=F(t), W=W)
    if st == 'day': sky.set_state('outback', frame=F(t))
TOD_SMOOTH = (F(42.9), F(43.6))                  # keys in here blend LINEAR (aadi v4 note 7: smooth sunset like the beaver film)
def vis_override(objs, a, b, keys):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path.startswith('hide'):
                    for kp in reversed([kp for kp in fc.keyframe_points if F(a) <= kp.co[0] <= F(b)]): fc.keyframe_points.remove(kp)
        for t, v in keys: common.vis(o, F(t), v)
SUNG, MOONG = W['sun'], W['moon']
vis_override([SUNG] + list(SUNG.children), 42.4, 44.6, [(42.4, True), (44.05, False)])
vis_override([MOONG] + list(MOONG.children), 42.4, 44.6, [(42.4, False), (43.25, True)])
SUN0 = SUNG.location.copy(); MOON0 = MOONG.location.copy()
for t, p in ((42.45, (-12.0, 80.0, SUN0.z)), (42.95, (-12.0, 80.0, SUN0.z)), (43.95, (-12.0, 80.0, -6.0)), (125.0, (-12.0, 80.0, SUN0.z))):
    SUNG.location = p; SUNG.keyframe_insert('location', frame=F(t))
for t, p in ((42.45, (MOON0.x, MOON0.y, -12.0)), (43.3, (MOON0.x, MOON0.y, -12.0)), (44.3, tuple(MOON0))):
    MOONG.location = p; MOONG.keyframe_insert('location', frame=F(t))
for o_ in (SUNG, MOONG):
    for fc in o_.animation_data.action.fcurves:
        if fc.data_path == 'location':
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if kp.co[0] < F(125.0) - 1 else 'CONSTANT'

# ---------------------------------------------------------------------------------------------------------------- cast
wom = chars.wombat('wombat', palette=world.WP); din = chars.dingo('dingo')
look.pass2(bodies=('wombat_body', 'dingo_body'))
import mouth
DMOUTH = mouth.rebuild(din, bpy.data.objects['dingo_body'])            # a real opening mouth (aadi v2 note 19): lips split, hinged jaw, teeth
WS = wom.scale[0]; DS = din.scale[0]
def kids(r): return [r] + list(r.children_recursive)
def show(rig, wins):
    """rig (and every child) visible only inside the windows [(t0, t1)]"""
    for o in kids(rig):
        common.vis(o, 1, False)
        for a, b in wins: common.vis(o, max(1, F(a)), True); common.vis(o, F(b), False)
def bone_attach(o, rig, bone, arm_loc):
    """parent o to a bone; arm_loc is in the rig's armature (rest) space"""
    b = rig.data.bones[bone]; sc_ = o.scale.copy(); rot = o.rotation_euler.copy()
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
    o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    o.location = arm_loc; o.scale = sc_; o.rotation_euler = rot
def vis_wins(objs, wins, pre=0.0, post=0.0):
    for o in objs:
        common.vis(o, 1, False)
        for a, b in wins: common.vis(o, max(1, F(a - pre)), True); common.vis(o, F(b + post), False)

def jump(rig, pos, head, t):
    f = F(t); M = motion.info(rig)
    for k in [k for k in motion._IKPREV if k[0] == rig.name]: motion._IKPREV.pop(k)
    rig['_state'] = json.dumps(dict(pos=list(pos), head=head, dist=0.0, pitch={}, feet={}, bp=0.0, poff=[0, 0, 0]))
    R_ = Euler((0, 0, head)).to_matrix()
    for ln, rest in M['legs'].items():
        w = Vector(pos) + R_ @ (Vector(rest) * M['s']); w.z = G(w.x, w.y) + rest[2] * M['s'] + 0.004 + M.get('clear', 0.0)
        M['ikobj'][ln].location = w; M['ikobj'][ln].keyframe_insert('location', frame=f)
    rig.location = pos; rig.rotation_euler = (0, 0, head); rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
def run(rig, seq):
    for a, t0, t1, kw in seq:
        if a == 'JUMP': jump(rig, kw['pos'], kw['head'], t0); continue
        apply(rig, a, (F(t0), F(t1) - 1), ground=G, **kw)

# ---- key places
PLUG = (BX, BY, 0.0)                         # her origin when plugged: rump flush with the mouth (y = BY - MOUTH), head inside
INFACE = (BX, BY - MOUTH + 0.12, 0.0)        # the hook: facing out, her face in the hole (aadi's photo)
OUTP = (BX, BY - MOUTH - 1.25, 0.0)          # stepped out onto the apron (far enough out for a rear view of the joey)
DEEP = (BX, BY + 0.9, 0.0)                   # ran in head first, deep in the tunnel
RUMP = (BX, BY - MOUTH + 0.02, 0.22)         # bite target: the rump plate
BITE = (BX, BY - 1.28, 0.0); SNIFF = (BX, BY - 1.42, 0.0); OVER = (BX, BY - 0.7, 0.0); WAIT = (BX + 0.15, BY - 1.85, 0.0)
MID = (-3.3, YC - 0.1, 0.0)                  # midday, out in the open near her digging spot
DOORX = -0.45
GRAZE = (-2.4, YC + 0.5, 0.0)
WANDER = [(-3.7, YC + 0.55, 0.0), (-5.7, YC + 0.85, 0.0), (-7.8, YC + 0.95, 0.0)]
BUSH = (-4.75, YC + 2.55); DHIDE = (-4.49, YC + 2.79, 0.0)          # crouched BEHIND the bush (not in it); its head pokes out past the left edge
bush_objs = []

# ---------------------------------------------------------------------------------------------------------------- her moves
WOM = [('JUMP', 0.0, 0, dict(pos=INFACE, head=-H)),                                                   # hook: her face in the hole
       ('idle_breathe', 0.0, 0.3, {}),
       ('walk', 0.3, 1.35, dict(path=[OUTP])),                                                          # steps out onto the apron
       ('idle_breathe', 1.35, 4.7, {}),
       ('twerk', 4.7, 5.7, dict(hz=3.0)),                                                              # "a really good butt": jiggle
       ('idle_breathe', 5.7, 6.6, {}),
       ('JUMP', 6.6, 0, dict(pos=MID, head=0.0)),                                                      # (sky tilt) midday in the open
       ('idle_breathe', 6.6, 10.4, {}),
       ('idle_breathe', 10.4, 12.0, dict(pitch_add=dict(jaw=16, head=-6))),                             # panting: can't sweat it out
       ('walk', 12.0, 13.2, dict(path=[(MID[0] + 0.25, MID[1] + 0.1, 0.0), (MID[0] + 0.5, MID[1] - 0.08, 0.0), (MID[0] + 0.72, MID[1] + 0.04, 0.0)])),   # wanders, dazed
       ('idle_breathe', 13.2, 14.35, dict(pitch_add=dict(jaw=10))),                                     # faints and flops down (waves below), gets up
       ('trot', 14.35, 15.4, dict(path=[(DOORX - 0.55, YC, 0.0), (DOORX, YC, 0.0)])),                  # to her digging spot
       ('dig_forward', 15.4, 19.5, dict(path=[(0.3, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.5, rake=True, footcap=0.07)),                 # down through the turf: claws first
       ('dig_forward', 19.5, 24.0, dict(path=[(1.1, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.25, rake=True, footcap=0.07)),
       ('dig_forward', 24.0, 38.9, dict(path=[(ROOMX - 0.15, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.03, rake=True, footcap=0.07)),       # to the chamber
       ('idle_breathe', 38.9, 42.9, dict(pitch_add=dict(head=10, neck=6))),                             # starving: head hangs
       ('turn_in_place', 42.9, 43.6, dict(angle=math.pi)),                                              # (sky tilt) turns in the chamber
       ('JUMP', 44.2, 0, dict(pos=(0.25, YC, 0.0), head=math.pi)),                                     # night: on the ramp, climbing out
       ('walk', 44.25, 46.3, dict(path=[(DOORX - 0.2, YC, 0.0), (-1.3, YC + 0.55, 0.0), GRAZE], follow_slope=True)),            # leaves the burrow she just dug
       ('bite_grass', 46.3, 46.925, {}),
       ('bite_grass', 46.925, 48.925, dict(hz=9.0)),                                                    # 8 hours a night: fast-forward
       ('bite_grass', 48.925, 52.7, {}),                                                                # down to the roots
       ('trot', 52.7, 53.6, dict(path=[WANDER[0]])), ('bite_grass', 53.6, 54.3, {}),                   # eats her way farther from home
       ('trot', 54.3, 55.2, dict(path=[WANDER[1]])), ('bite_grass', 55.2, 55.8, {}),
       ('trot', 55.8, 56.7, dict(path=[WANDER[2]])), ('bite_grass', 56.7, 60.6, {}),
       # aadi v4 notes 13/16: ONE continuous chase, no jumps: she bolts west (40 km/h, the sprinter passes her), then loops back to her door
       ('gallop', 60.65, 72.0, dict(path=[(-9.2, YC + 0.6, 0.0), (-12.0, YC - 0.4, 0.0), (-15.5, YC - 0.9, 0.0), (-19.0, YC - 0.6, 0.0), (-21.6, YC + 0.1, 0.0), (BX, BY - 1.7, 0.0)], flow=True)),
       ('trot', 72.0, 73.4, dict(path=[(BX, BY - 0.9, 0.0), DEEP])),                                    # head first into the mossy hole
       ('idle_breathe', 73.4, 80.2, {}),                                                                # "you'd think she's safe"
       ('turn_in_place', 80.2, 80.8, dict(angle=0.3)), ('turn_in_place', 80.8, 81.6, dict(angle=-0.6)),  # tries to turn: no room
       ('turn_in_place', 81.6, 82.3, dict(angle=0.3)),
       ('idle_breathe', 82.3, 86.0, {}),
       ('walk', 86.0, 87.6, dict(path=[PLUG], backward=True)),                                          # stops, backs up, plugs it with her butt
       ('brace', 87.6, 105.6, {}),
       ('walk', 105.6, 106.5, dict(path=[(BX, BY + 0.3, 0.0)])),                                       # aadi v3 note: she shuffles in, leaving a gap over her back
       ('brace', 106.5, 112.4, {}),
       ('twerk', 112.4, 114.1, dict(hz=1.6)),                                                           # gets her butt into position
       ('shove_up', 114.2, 114.6, dict(rise=0.09, snap=0.6, snap_al=0.6)), ('brace', 114.6, 114.85, {}),              # shove, shove, shove...
       ('shove_up', 114.85, 115.25, dict(rise=0.09, snap=0.6, snap_al=0.6)), ('brace', 115.25, 115.5, {}),
       ('shove_up', 115.5, 117.8, dict(rise=0.07, snap=0.6, snap_al=0.6)),                                         # ...and holds its head against the roof
       ('twerk', 117.8, 119.3, dict(hz=2.8)),                                                           # "that's the twerk": hits it again
       ('brace', 119.3, 121.4, {}),
       ('walk', 121.4, 122.3, dict(path=[PLUG], backward=True)),                                       # plugs the door again
       ('brace', 122.3, 150.5, {}),
       ('twerk', 150.5, 151.4, dict(hz=3.0)),                                                           # "it's a butt"
       ('brace', 151.4, DUR + 0.1, {})]
run(wom, WOM)
show(wom, [(0.0, DUR + 1)])

DSTART = (-3.9, YC + 3.9, 0.0)
DCHASE = [(-7.0, YC + 1.35, 0.0), (-8.3, YC + 0.85, 0.0), (-9.2, YC + 0.6, 0.0), (-12.0, YC - 0.4, 0.0), (-15.5, YC - 0.9, 0.0), (-19.0, YC - 0.6, 0.0),
          (-21.2, YC + 0.0, 0.0)]       # her own waypoints: it lags ~1.2 m at the start, ~1.8 m at the door (no overlaps, checked)
DIN = [('JUMP', 56.5, 0, dict(pos=DSTART, head=math.atan2(-1.6, -2.2))),                               # (cut) it sneaks in from the dark, out in the open
       ('stalk', 56.5, 58.9, dict(path=[(-5.0, YC + 3.0, 0.0), (-6.1, YC + 2.3, 0.0)])),                 # aadi v4 note 6: creeping, low, face visible
       ('crouch_lash', 58.9, 60.15, dict(crouch=0.1)),                                                  # "a dingo finds her": stares
       ('gallop', 60.2, 72.6, dict(path=DCHASE, flow=True)),   # aadi v5 note 3: 60 km/h ON her trail, right behind her (a real chase)
       ('trot', 72.6, 74.0, dict(path=[(BX + 0.05, BY - 1.55, 0.0)])),                                  # skids up to the door
       ('idle_breathe', 74.0, 77.5, {}),
       ('walk', 77.5, 78.3, dict(path=[(BX, BY - 1.05, 0.0)])),                                         # follows her through that door
       ('poke_head', 78.3, 82.6, dict(target=(BX, BY + 0.3, 0.3))),
       ('walk', 82.6, 84.0, dict(path=[(BX + 0.35, BY - 1.95, 0.0)], backward=True)),         # backs off: the door is clear for the plug
       ('JUMP', 84.0, 0, dict(pos=(BX + 0.35, BY - 1.95, 0.0), head=1.942)),                          # (off screen) feet reset: the bite/head-in poses don't depend on the chase
       ('idle_breathe', 84.0, 89.6, {}),
       ('walk', 89.6, 91.0, dict(path=[BITE])),
       ('idle_breathe', 91.0, 93.45, dict(target=RUMP, pitch_add={'jaw': 10, 'neck': 14})),               # eyes on the only thing it can reach
       ('chomp', 93.45, 94.6, dict(target=RUMP, hz=0.87, jaw=40, snap_al=0.6, reach=0.34, peak={'chest': 12, 'neck': 42, 'head': 12})),   # bites her butt: jaws shut ON it
       ('chomp', 94.65, 97.95, dict(target=RUMP, hz=0.62, jaw=36, skid=True, snap_al=0.6, reach=0.34, peak={'chest': 12, 'neck': 42, 'head': 12})),   # bites the plate (x-ray), teeth slide off
       ('chomp', 98.0, 101.3, dict(target=RUMP, hz=0.62, jaw=36, skid=True, snap_al=0.6, reach=0.34, peak={'chest': 12, 'neck': 42, 'head': 12})),    # side view: the teeth skid off
       ('chomp', 101.45, 103.3, dict(target=(BX, BY - MOUTH, 0.12), hz=0.62, jaw=34, skid=True, snap_al=0.6,
                                     peak={'chest': 14, 'neck': 44, 'head': 18})),                     # goes for the tail: nothing to grab
       ('idle_breathe', 103.3, 106.6, {}),
       ('walk', 106.6, 107.6, dict(path=[OVER])),
       ('poke_head', 107.6, 114.2, dict(target=(BX, BY + 0.55, 0.46), pitch_add=dict(neck=-25, head=-6))),   # head in over her back
       ('poke_head', 114.2, 119.4, dict(target=(BX, BY + 0.55, 0.46), pitch_add=dict(neck=-25, head=-6))),   # head stays INSIDE: bonked + squashed on the roof
       ('wrench', 119.4, 121.2, dict(target=RUMP, pitch_add=dict(neck=10))),
       ('walk', 121.2, 122.6, dict(path=[WAIT], backward=True)),
       ('lie_down', 122.6, 145.4, dict(target=(BX, BY - 0.5, 0.0))),                                   # waits for her to starve
       ('walk', 145.4, 147.3, dict(path=[(BX - 1.25, BY - 2.35, 0.0)], pitch_add=dict(head=14, neck=8))),   # hungry first: leaves, head down
       ('idle_breathe', 147.3, 150.3, dict(pitch_add={'jaw': 34, 'neck': -6})),                      # stops, snarls: sharp teeth, long claws
       ('walk', 150.3, DUR + 0.1, dict(path=[(BX - 3.6, BY - 3.0, 0.0)]))]
run(din, DIN)
show(din, [(56.64, 151.3)])
for rig, ms in ((wom, [('happy', 0), ('calm', 6.6), ('sleepy', 10.4), ('scared', 12.0), ('sleepy', 13.2), ('determined', 14.35), ('happy', 31.7), ('sleepy', 38.9),
                       ('calm', 44.2), ('happy', 46.3), ('calm', 52.7), ('happy', 56.7), ('scared', 60.6), ('happy', 73.5), ('scared', 77.6),
                       ('determined', 85.8), ('happy', 103.6), ('determined', 111.4), ('happy', 118.0), ('sleepy', 121.3), ('calm', 133.2),
                       ('happy', 143.7)]),
                (din, [('determined', 52.0), ('happy', 74.0), ('determined', 77.5), ('happy', 105.2), ('scared', 114.3), ('sleepy', 119.6),
                       ('determined', 147.3), ('sleepy', 150.4)])):
    for m, t in ms: set_expression(rig, m, frame=F(t))

def fc_of(obj, path, idx):
    ad = obj.animation_data
    return next((c for c in ad.action.fcurves if c.data_path == path and c.array_index == idx), None) if ad and ad.action else None
def add_wave(obj, path, idx, t0, t1, fn, step=1):
    """add fn(t) on top of an animated channel between t0 and t1 (keys every step frames)"""
    fc = fc_of(obj, path, idx)
    for fr in range(F(t0), F(t1) + 1, step):
        t = (fr - 1) / FPS; fc.keyframe_points.insert(fr, fc.evaluate(fr) + fn(t), options={'REPLACE', 'FAST'})
    fc.update()
def env(t, a, b, r=0.25): return max(0.0, min(1.0, (t - a) / r, (b - t) / r))
# "too long in this heat could kill her": she sways, losing her balance (body roll + a little side drift)
add_wave(wom, 'rotation_euler', 0, 12.0, 13.2, lambda t: math.radians(13) * env(t, 12.0, 13.2, 0.3) * math.sin(2 * math.pi * 1.4 * (t - 12.0)))
def faint(t):                                                       # aadi v4 note 3: the heat knocks her down: flop 13.25-13.42, lies, gets up 13.95-14.3
    if t < 13.25: return 0.0
    if t < 13.42: return sm1((t - 13.25) / 0.17)
    if t < 13.95: return 1.0
    return max(0.0, 1.0 - sm1((t - 13.95) / 0.35))
def sm1(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
add_wave(wom, 'location', 2, 13.2, 14.35, lambda t: -0.13 * faint(t))
add_wave(wom, 'rotation_euler', 0, 13.2, 14.35, lambda t: math.radians(32) * faint(t))
add_wave(wom, 'pose.bones["head"].rotation_euler', 0, 13.2, 14.35, lambda t: json.loads(wom['_pitch'])['head'] * math.radians(24) * faint(t))
# "she only needs one thing": she nods twice, firmly (head pitches down and back up)
SGH = json.loads(wom['_pitch'])['head']
add_wave(wom, 'pose.bones["head"].rotation_euler', 0, 2.85, 4.25, lambda t: SGH * math.radians(17) * math.sin(math.pi * min(1.0, ((t - 2.85) % 0.7) / 0.7)) ** 2)
# the head bonks: every shove slams the dingo's head up into the roof (pitch kick), then the twerk knocks it side to side
HITS = (114.3, 114.95, 115.6)                                     # aadi v3 note: her butt SLAMS fast into its head (+ a bonk SFX on each)
def _kick(t, a):
    u = t - a
    return min(1.0, u / 0.06) if u < 0.06 else math.exp(-(u - 0.06) / 0.14)
for t_ in HITS[:2]:
    add_wave(din, 'pose.bones["neck"].rotation_euler', 0, t_, t_ + 0.6, lambda t, a=t_: math.radians(10) * _kick(t, a), step=1)
    add_wave(din, 'pose.bones["head"].rotation_euler', 0, t_, t_ + 0.6, lambda t, a=t_: math.radians(6) * _kick(t, a), step=1)
def _hold(t, a=HITS[2], b=118.4):                                   # the last shove PINS its head against the roof until the twerk
    u = t - a
    return min(1.0, u / 0.06) if u < 0.06 else (1.0 if t < b else max(0.0, 1.0 - (t - b) / 0.35))
add_wave(din, 'pose.bones["neck"].rotation_euler', 0, HITS[2], 118.8, lambda t: math.radians(9) * _hold(t), step=1)
add_wave(din, 'pose.bones["head"].rotation_euler', 0, HITS[2], 118.8, lambda t: math.radians(5) * _hold(t), step=1)
# "pushes its head in over her back": it shoves forward again and again, squirming (body surges, head wiggles)
add_wave(din, 'location', 1, 108.4, 111.2, lambda t: 0.035 * math.sin(2 * math.pi * 2.2 * (t - 108.4)) * env(t, 108.4, 111.2, 0.3))
add_wave(din, 'pose.bones["head"].rotation_euler', 2, 108.4, 111.2, lambda t: math.radians(10) * math.sin(2 * math.pi * 3.1 * (t - 108.4)) * env(t, 108.4, 111.2, 0.3))
add_wave(din, 'pose.bones["head"].rotation_euler', 2, 117.8, 119.3, lambda t: math.radians(24) * env(t, 117.8, 119.3, 0.2) * math.sin(2 * math.pi * 2.8 * (t - 117.8)))
add_wave(din, 'pose.bones["neck"].rotation_euler', 2, 117.8, 119.3, lambda t: math.radians(9) * env(t, 117.8, 119.3, 0.2) * math.sin(2 * math.pi * 2.8 * (t - 117.8)))
DIK = motion.info(din)['ikobj']
for ln, ob_ in DIK.items():
    front = ln.startswith('F'); ph0 = {'FL': 0.0, 'FR': math.pi, 'HL': math.pi / 2, 'HR': 3 * math.pi / 2}.get(ln, 0.0)
    hzl = 4.2 if front else 3.4; ax = 0.07 if front else 0.05
    add_wave(ob_, 'location', 1, 114.3, 119.3, lambda t, p=ph0, h=hzl, a=ax: -a * env(t, 114.3, 119.3, 0.15) * math.sin(2 * math.pi * h * (t - 114.3) + p))   # paws dig backwards (pulling)
    add_wave(ob_, 'location', 2, 114.3, 119.3, lambda t, p=ph0, h=hzl: 0.045 * env(t, 114.3, 119.3, 0.15) * max(0.0, math.cos(2 * math.pi * h * (t - 114.3) + p)))
add_wave(din, 'location', 1, 114.4, 118.4, lambda t: -0.025 * env(t, 114.4, 118.4, 0.15) * (1 + math.sin(2 * math.pi * 3.0 * (t - 114.4))))   # body heaves back, head stays stuck
# cartoon squash: the pinned head flattens against the roof, then springs back as it wrenches free
pbh = din.pose.bones['head']
for t_, s_ in ((114.25, (1, 1, 1)), (114.45, (1.12, 1.0, 0.72)), (114.8, (1.04, 1, 0.92)), (115.1, (1.14, 1.0, 0.68)), (115.45, (1.05, 1, 0.9)),
               (115.75, (1.18, 1.0, 0.62)), (117.7, (1.18, 1.0, 0.62)), (119.5, (1.1, 1, 0.8)), (119.75, (0.92, 1, 1.12)), (120.0, (1, 1, 1))):
    pbh.scale = s_; pbh.keyframe_insert('scale', frame=F(t_))
# her belly growls (starving): a fast small swell of the chest
add_wave(wom, 'pose.bones["chest"].rotation_euler', 0, 40.0, 42.4, lambda t: math.radians(4) * math.sin(2 * math.pi * 7 * t) * env(t, 40.0, 42.4, 0.2))
# the hungry dingo's belly growls too
add_wave(din, 'pose.bones["chest"].rotation_euler', 0, 143.7, 145.3, lambda t: math.radians(5) * math.sin(2 * math.pi * 7 * t) * env(t, 143.7, 145.3, 0.2))
# the dingo's eyes (aadi v3 note 5): it blinks now and then, its eyes pop wide on every butt hit, squint on each bite
_dlids = [o for o in din.children_recursive if o.name.startswith('dingo_lid') and o.data.shape_keys]
_sleepy_on = [(119.6, 147.3), (150.4, DUR + 1)]
_blinks = [t_ for t_ in (57.4, 59.9, 62.6, 74.9, 76.6, 79.4, 84.3, 86.8, 89.1, 91.6, 96.0, 97.0, 103.9, 105.7, 107.1, 110.6, 147.9, 149.6)]
for o_ in _dlids:
    kb = o_.data.shape_keys.key_blocks.get('sleepy')
    if kb is None: continue
    for tb in _blinks:
        if any(a_ <= tb <= b_ for a_, b_ in _sleepy_on): continue
        for df, v in ((-2, 0.0), (1, 1.0), (2, 1.0), (5, 0.0)): kb.value = v; kb.keyframe_insert('value', frame=F(tb) + df)
_dballs = [o for o in din.children_recursive if o.name.startswith(('dingo_eye', 'dingo_pupil', 'dingo_hl'))]
for o_ in _dballs:
    s0 = o_.scale.copy(); o_.keyframe_insert('scale', frame=1)
    for t_ in HITS:
        for df, k in ((-1, 1.0), (2, 1.45), (9, 1.25), (16, 1.0)): o_.scale = s0 * k; o_.keyframe_insert('scale', frame=F(t_) + df)
    o_.scale = s0
print('ANIMATED %.0f s' % (time.time() - T0), flush=True)

for x0_, x1_ in ((-45.0, -1.0), (0.9, 9.0)):                    # outdoors: covers the cut block's top strip (not over her door)
    seam = common.box('seam_cover', x0_, x1_, FY - 0.03, FY + 0.7, -0.002, 0.003, [bpy.data.materials['wood_floor']])
    common.vis(seam, 1, True); common.vis(seam, F(IN0), False); common.vis(seam, F(IN1), True)
for o in [o for o in bpy.data.objects if 'rock' in o.name.lower() and o.type == 'MESH' and (o.matrix_world.translation.xy - V(W['ROCK'])).length < 0.9]:
    bpy.data.objects.remove(o)                                    # the flat rock by the door kept blocking the night shots
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o not in bush_objs and (
          (o.name.startswith(('bark', 'log')) and (sum((o.matrix_world @ V(k) for k in o.bound_box), V()) / 8).xy.__sub__(V((-5.9, 1.15))).length < 0.9) or
          (o.name.startswith('bush') and (o.matrix_world.translation.xy - V((-5.99, 2.16))).length < 0.4))]:
    bpy.data.objects.remove(o)                                    # a log and a shrub right in front of the bush shot
# ---------------------------------------------------------------------------------------------------------------- props + gags
ARM = lambda rig, v: rig.matrix_world.inverted() @ V(v)                   # world (rest pose at frame 1 placement) -> armature space
rest_w = wom.matrix_world.copy()
wb = bpy.data.objects['wombat_body']; db = bpy.data.objects['dingo_body']
BB = [V(c) for c in wb.bound_box]                                         # body bounds in its own space = armature space (parented, identity)
bx0, bx1 = min(v.x for v in BB), max(v.x for v in BB); by_ = (max(v.y for v in BB) - min(v.y for v in BB)) / 2
bz0, bz1 = min(v.z for v in BB), max(v.z for v in BB); LX = bx1 - bx0; HZB = (bz1 - bz0) / 2

def glass_mat(name, col=(0.32, 0.74, 1.0), rim=2.6, tint=(0.86, 0.95, 1.0)):
    gm = bpy.data.materials.new(name); gm.use_nodes = True; gm.surface_render_method = 'BLENDED'; gm.use_backface_culling = True
    N_ = gm.node_tree.nodes; L_ = gm.node_tree.links
    for x_ in list(N_): N_.remove(x_)
    out_ = N_.new('ShaderNodeOutputMaterial'); tr = N_.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.3
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = rim
    em = N_.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1)
    L_.new(lw.outputs['Facing'], pw.inputs[0]); L_.new(pw.outputs[0], mu.inputs[0]); L_.new(mu.outputs[0], em.inputs['Strength'])
    ad = N_.new('ShaderNodeAddShader'); L_.new(tr.outputs[0], ad.inputs[0]); L_.new(em.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], out_.inputs[0])
    return gm
def glass_copy(o, mat, name):
    g = o.copy(); g.data = o.data; g.animation_data_clear(); sc.collection.objects.link(g); g.name = name
    for m_ in [m_ for m_ in g.modifiers if m_.name == 'ink']: g.modifiers.remove(m_)
    for sl in g.material_slots: sl.link = 'OBJECT'; sl.material = mat
    return g
def swap(orig, glass, wins):
    """the glass copy shows in the windows, the original everywhere else"""
    for o in orig: common.vis(o, 1, True)
    common.vis(glass, 1, False)
    for a, b in wins:
        common.vis(glass, F(a), True); common.vis(glass, F(b), False)
        for o in orig: common.vis(o, F(a), False); common.vis(o, F(b), True)

def poly_curve(name, pts, r, mat):
    cv = bpy.data.curves.new(name, 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = r; cv.bevel_resolution = 3
    sp = cv.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, p_ in enumerate(pts): sp.points[k].co = (*p_, 1)
    o = bpy.data.objects.new(name, cv); sc.collection.objects.link(o); cv.materials.append(mat); return o
# ---- her body x-ray windows (Zack D): hook baby, pouch, cartilage plate, gut, water
XR_HOOK = []; XR_POUCH = [(31.55, 37.1)]; XR_PLATE = [(95.2, 101.5)]; XR_GUT = [(125.4, 133.2)]; XR_WATER = [(137.0, 143.3)]
XR = XR_HOOK + XR_POUCH + XR_PLATE + XR_GUT + XR_WATER
wglass = glass_copy(wb, glass_mat('xr_glass'), 'wombat_glass')
# hidden parts, bone-parented to her hips/chest (armature space from the body bounds)
PK = common.toon('newborn_skin', '#f2a1a0', emit=True)
bean = common.prim('uv_sphere', 'joey_bean', (0, 0, 0), (0.028 / WS, 0.016 / WS, 0.017 / WS), PK, segments=24, ring_count=12, rot=(0, math.radians(-15), 0))
bean_head = common.prim('uv_sphere', 'joey_bean_head', (0, 0, 0), (0.014 / WS, 0.013 / WS, 0.013 / WS), PK, segments=20, ring_count=10)
for o_ in (bean, bean_head): common.outline(o_, 0.0012)
PKX, PKZ = bx0 + 0.24 * LX, bz0 + HZB * 0.42                             # pouch: low at the rear, opening back (aadi's v2 ref)
bone_attach(bean, wom, 'hips', V((-0.19, 0, 0.13))); bone_attach(bean_head, wom, 'hips', V((-0.19 + 0.022 / WS, 0, 0.13 + 0.004 / WS)))
lipr = common.prim('torus', 'pouch_open', (0, 0, 0), (1, 1, 1), common.toon('pouch_rim', '#ff9a3c', emit=True), rot=(0, math.radians(90), 0),
                   major_radius=0.03 / WS, minor_radius=0.006 / WS, major_segments=24, minor_segments=8)
sac = common.prim('uv_sphere', 'pouch_sac', (0, 0, 0), (0.06 / WS, 0.045 / WS, 0.034 / WS), glass_mat('xr_sac', col=(1.0, 0.6, 0.25), rim=3.2, tint=(1, 0.93, 0.85)), segments=24, ring_count=12)
bone_attach(lipr, wom, 'hips', V((-0.255, 0, 0.112))); bone_attach(sac, wom, 'hips', V((-0.19, 0, 0.13)))
lipr.rotation_euler = (0, math.radians(70), 0)                            # the rim faces back and a little down
for t_, k_ in ((31.6, 0.35), (32.3, 0.35), (32.85, 1.35), (34.4, 1.35), (35.0, 1.0)):   # aadi v4 note 4: the pouch visibly OPENS on "opens backwards"
    lipr.scale = (k_, k_, k_); lipr.keyframe_insert('scale', frame=F(t_))
# the joey peeking out of the pouch (aadi's ref, circled): a small grey head poking out low at the back, in front of the hind leg
JG = common.toon('joey_fur', '#8a7d70'); JE = common.toon('joey_eye', '#1b1414', emit=True); JN = common.toon('joey_nose', '#3a2c2a', emit=True)
jroot = bpy.data.objects.new('joey_peek', None); sc.collection.objects.link(jroot); bone_attach(jroot, wom, 'hips', V((-0.285, 0, 0.105)))      # just under the rump curve, so it shows from behind
jroot.rotation_euler = (0, 0, math.pi)                                    # faces back, out of the backwards pouch
jparts = [common.prim('uv_sphere', 'joey_head', (0, 0, 0), (0.034 / WS, 0.03 / WS, 0.028 / WS), JG, segments=20, ring_count=10),
          common.prim('uv_sphere', 'joey_snout', (0.026 / WS, 0, -0.006 / WS), (0.018 / WS, 0.016 / WS, 0.014 / WS), JG, segments=16, ring_count=8),
          common.prim('uv_sphere', 'joey_nose', (0.042 / WS, 0, -0.004 / WS), (0.007 / WS, 0.009 / WS, 0.006 / WS), JN, segments=12, ring_count=6)]
for s_ in (-1, 1):
    jparts += [common.prim('uv_sphere', 'joey_eye', (0.02 / WS, s_ * 0.016 / WS, 0.008 / WS), (0.0055 / WS,) * 3, JE, segments=10, ring_count=6),
               common.prim('cone', 'joey_ear', (-0.006 / WS, s_ * 0.02 / WS, 0.026 / WS), (0.008 / WS, 0.006 / WS, 0.012 / WS), JG, rot=(s_ * 0.35, 0, 0), vertices=10)]
smile = poly_curve('joey_smile', [(0.034 / WS, s_ * 0.012 / WS, (-0.011 + 0.004 * abs(s_)) / WS) for s_ in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.0018 / WS, JE)
for k_, p_ in enumerate(smile.data.splines[0].points):           # a happy U under the snout
    u_ = -1 + 2 * k_ / 5; p_.co = (0.037 / WS, u_ * 0.012 / WS, (-0.019 + 0.008 * u_ * u_) / WS, 1)
jparts.append(smile)
jparts.append(common.prim('uv_sphere', 'joey_body', (-0.05 / WS, 0, -0.01 / WS), (0.055 / WS, 0.036 / WS, 0.034 / WS), JG, segments=20, ring_count=10))   # tucked in the pouch behind its head
for o_ in jparts: o_.parent = jroot; common.outline(o_, 0.0012) if o_.type == 'MESH' else None
for t_, k_ in ((1.0, 0.0), (1.25, 1.0), (2.6, 1.0), (2.8, 0.0), (26.5, 0.0), (26.8, 1.0), (31.2, 1.0), (31.5, 0.0),
               (34.9, 0.0), (35.15, 1.0), (37.0, 1.0), (37.25, 0.0)):   # pops out, ducks back in
    jroot.scale = (k_ + 1e-3,) * 3; jroot.keyframe_insert('scale', frame=F(t_))
vis_wins(jparts, [(1.0, 2.8), (26.5, 31.5), (34.9, 37.25)])
def jpt(t, dz=0.08):
    sc.frame_set(F(t)); p_ = jroot.matrix_world.translation; return (p_.x, p_.y, p_.z + dz)
vis_wins([bean, bean_head, sac, lipr], XR_HOOK + XR_POUCH, pre=0.05)
plate = common.prim('uv_sphere', 'xray_plate', (0, 0, 0), (0.05 * LX, by_ * 0.72, HZB * 0.62), common.toon('xr_plate', '#f08a3c', emit=True), segments=24, ring_count=12)
bone_attach(plate, wom, 'hips', V((bx0 + 0.1 * LX, 0, bz0 + HZB * 1.15))); vis_wins([plate], XR_PLATE, pre=0.05)
# the gut: mouth -> stomach -> a long coiled intestine -> out at the rump; a food crumb travels it for "two weeks"
GP = [(bx1 + 0.1 * LX, 0, bz0 + HZB * 1.0),   # starts OUTSIDE her mouth: the food goes in
       (bx1 + 0.03 * LX, 0, bz0 + HZB * 1.02), (bx1 - 0.02 * LX, 0, bz0 + HZB * 1.05), (bx1 - 0.2 * LX, 0, bz0 + HZB * 1.0), (bx0 + 0.66 * LX, 0, bz0 + HZB * 0.8)]
for k in range(56):
    u = k / 55; GP.append((bx0 + LX * (0.62 - 0.44 * u), by_ * 0.5 * math.sin(u * math.pi * 7), bz0 + HZB * (0.75 + 0.22 * math.cos(u * math.pi * 4))))
GP += [(bx0 + 0.1 * LX, 0, bz0 + HZB * 0.9), (bx0 + 0.01 * LX, 0, bz0 + HZB * 0.95)]
fpath = poly_curve('food_path', GP, 0.0, common.toon('xr_gut', '#58c94a', emit=True)); bone_attach(fpath, wom, 'hips', V((0, 0, 0))); fpath.hide_render = True
gut = poly_curve('xray_gut', GP[2:], HZB * 0.09, common.toon('xr_gut', '#58c94a', emit=True)); bone_attach(gut, wom, 'hips', V((0, 0, 0)))
stom = common.prim('uv_sphere', 'xray_stomach', (0, 0, 0), (0.12 * LX, by_ * 0.42, HZB * 0.36), common.toon('xr_stomach', '#7fd35a', emit=True), segments=24, ring_count=12)
bone_attach(stom, wom, 'hips', V((bx0 + 0.66 * LX, 0, bz0 + HZB * 0.82)))
crumb = common.prim('uv_sphere', 'food_crumb', (0, 0, 0), (0.026, 0.022, 0.022), common.toon('crumb', '#ffe14a', emit=True), segments=16, ring_count=8)
common.outline(crumb, 0.002)
fp = crumb.constraints.new('FOLLOW_PATH'); fp.target = fpath; fp.use_fixed_location = True
for t_, u_ in ((125.5, 0.0), (126.3, 0.05), (127.2, 0.16), (128.6, 0.32), (131.0, 1.0)):   # into the mouth, the stomach, then the long slow gut
    fp.offset_factor = u_; fp.keyframe_insert('offset_factor', frame=F(t_))
vis_wins([gut, stom, crumb], XR_GUT)
# water: grass in her stomach, blue drops spread out from it into her body, almost none wasted
grass_bits = []
for k in range(10):
    g_ = common.prim('cylinder', 'xr_grassbit', (0, 0, 0), (0.0055, 0.0055, 0.045), common.toon('xr_grass', '#3f9a2e', emit=True), rot=(0.4 * k, 1.1 * k, 0), vertices=6)
    common.outline(g_, 0.0015)
    bone_attach(g_, wom, 'hips', V((bx0 + LX * (0.6 + 0.012 * (k % 4)), by_ * 0.12 * math.sin(k * 2), bz0 + HZB * (0.8 + 0.05 * math.cos(k))))); grass_bits.append(g_)
drops = []
for k in range(10):
    d_ = common.prim('uv_sphere', 'xr_drop', (0, 0, 0), (0.014, 0.014, 0.019), common.toon('xr_drop', '#3fa8ff', emit=True), segments=12, ring_count=8)
    a_ = 2 * math.pi * k / 10; st_ = V((bx0 + 0.66 * LX, 0, bz0 + HZB * 0.82)); en_ = st_ + V((0.3 * LX * math.cos(a_), by_ * 0.6 * math.sin(a_), HZB * 0.4 * math.sin(a_ * 2)))
    bone_attach(d_, wom, 'hips', st_)
    for t_, p_ in ((138.6, st_), (139.0 + 0.1 * k, st_), (140.6 + 0.1 * k, en_)): d_.location = p_; d_.keyframe_insert('location', frame=F(t_))
    drops.append(d_)
SC_ = V((bx0 + 0.66 * LX, 0, bz0 + HZB * 0.82))
GIN = [V(p_) for p_ in GP[:5]]                                      # mouth -> stomach
def gin(u):
    L_ = [(b - a).length for a, b in zip(GIN[:-1], GIN[1:])]; d_ = u * sum(L_)
    for (a, b), l_ in zip(zip(GIN[:-1], GIN[1:]), L_):
        if d_ <= l_: return a.lerp(b, d_ / max(1e-6, l_))
        d_ -= l_
    return GIN[-1]
for k, g_ in enumerate(grass_bits):                                   # swallowed one by one, then churned round her stomach, shrinking as its water is pulled out
    a0_ = 2 * math.pi * k / len(grass_bits); t_in = 137.05 + 0.12 * k
    for fr in range(F(137.0), F(143.3) + 1, 2):
        t = (fr - 1) / FPS; a_ = a0_ + 1.6 * (t - 137.0); ring = SC_ + V((0.08 * LX * math.cos(a_), by_ * 0.22 * math.sin(a_), HZB * 0.18 * math.sin(a_ * 2)))
        u_ = (t - t_in) / 0.55
        g_.location = gin(max(0.0, u_)) if u_ < 1.0 else ring.lerp(SC_, 0.0)
        g_.rotation_euler = (a_, 0.6 * a_, k); kq = 1.0 - 0.55 * max(0.0, min(1.0, (t - 138.8) / 3.5)); g_.scale = (0.0055 * kq, 0.0055 * kq, 0.045 * kq)
        for p_ in ('location', 'rotation_euler', 'scale'): g_.keyframe_insert(p_, frame=fr)
for k, d_ in enumerate(drops):                                        # three waves of drops spread from the stomach into her whole body
    fc_ = [c for c in d_.animation_data.action.fcurves if c.data_path == 'location']
    for c in fc_: d_.animation_data.action.fcurves.remove(c)
    a_ = 2 * math.pi * k / len(drops)
    for w_ in range(3):
        t0_ = 138.7 + 1.35 * w_ + 0.06 * k
        en_ = SC_ + V(((0.25 + 0.12 * w_) * LX * math.cos(a_ + w_), by_ * 0.6 * math.sin(a_ + w_), HZB * 0.45 * math.sin(2 * a_ + w_)))
        for t_, p_ in ((t0_ - 0.02, SC_), (t0_, SC_), (t0_ + 1.1, en_)): d_.location = p_; d_.keyframe_insert('location', frame=F(t_))
vis_wins([stom], XR_WATER); vis_wins(drops, [(138.6, 143.3)])
for k, g_ in enumerate(grass_bits): vis_wins([g_], [(137.05 + 0.12 * k, XR_WATER[0][1])])
for t_, k_ in ((137.0, 1.0), (137.9, 1.0), (138.2, 1.22), (138.5, 1.0), (139.1, 1.18), (139.4, 1.0), (140.0, 1.15), (140.3, 1.0)):   # the stomach pulses as it squeezes
    stom.scale = V((0.12 * LX, by_ * 0.42, HZB * 0.36)) * k_; stom.keyframe_insert('scale', frame=F(t_))

# ---- the cheeky butt (aadi's comic ref, studied: two round cheeks read through ONE crease line, bold ink): a crease on her rump
cv = bpy.data.curves.new('butt_crease', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = 0.0055; cv.bevel_resolution = 2
spc = cv.splines.new('BEZIER'); spc.bezier_points.add(2)
for k, (px_, pz_) in enumerate(((0.014, 0.42), (0.0, 0.12), (0.03, -0.2))):
    bp_ = spc.bezier_points[k]; bp_.co = (bx0 + px_ * LX - 0.003, 0.0, bz0 + HZB * (1.0 + pz_)); bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
crease = bpy.data.objects.new('butt_crease', cv); sc.collection.objects.link(crease); cv.materials.append(common.toon('crease', '#2b2230', emit=True))
bone_attach(crease, wom, 'hips', V((0, 0, 0)))
swap([wb, crease], wglass, XR)                                             # the crease hides while her body is glass

# ---- swirly eyes (heat-struck): a white disc + black spiral over each eye, spinning
SPW = common.toon('swirl_white', '#ffffff', emit=True); SPK = common.toon('swirl_ink', '#1b1414', emit=True)
swirls = []
for e in [o for o in wom.children_recursive if o.name.startswith('wombat_eye')]:
    side = 1 if e.location.y > 0 else -1
    pts = [(2.2 * (k / 60) * math.cos(k / 60 * 6 * math.pi), side * 1.05, 2.2 * (k / 60) * math.sin(k / 60 * 6 * math.pi)) for k in range(61)]
    spi = poly_curve('swirl', pts, 0.2, SPK)                         # just the spiral, drawn on her face (no white disc)
    for o_ in (spi,):
        o_.parent = e; o_.matrix_parent_inverse = Matrix.Identity(4)
    for t_, a_ in ((12.0, 0.0), (14.4, side * 14.0)):
        spi.rotation_euler = (0, a_, 0); spi.keyframe_insert('rotation_euler', index=1, frame=F(t_))
    for fc in spi.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    swirls += [spi]
vis_wins(swirls, [(12.1, 14.3)])
for o_ in [o_ for o_ in wom.children_recursive if o_.name.startswith(('wombat_eye', 'wombat_hl', 'wombat_lid', 'wombat_pupil', 'wombat_brow'))]:
    common.vis(o_, F(12.1), False); common.vis(o_, F(14.3), True)       # her own eyes go: the swirls replace them

# ---- daze stars circling the dingo's head after it wrenches free
spin = bpy.data.objects.new('daze', None); sc.collection.objects.link(spin)
cl_ = spin.constraints.new('COPY_LOCATION'); cl_.target = din; cl_.subtarget = 'head'; cl_.use_offset = True; spin.location = (0, 0, 0.21)
def star_mesh(name, r1=0.05, r0=0.021, th=0.012):
    bm_ = bmesh.new(); top = []; bot = []
    for k in range(10):
        a_ = math.pi / 2 + k * math.pi / 5; r_ = r1 if k % 2 == 0 else r0
        top.append(bm_.verts.new((r_ * math.cos(a_), 0, r_ * math.sin(a_))))
    for k in range(10): bot.append(bm_.verts.new(top[k].co + V((0, th, 0))))
    bm_.faces.new(top); bm_.faces.new(list(reversed(bot)))
    for k in range(10): bm_.faces.new((top[k], top[(k + 1) % 10], bot[(k + 1) % 10], bot[k]))
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free(); return me_
SM = common.toon('daze_star', '#ffd23c', emit=True); stars_ = []
for k in range(5):
    me_ = star_mesh('daze_star'); me_.materials.append(SM); st = bpy.data.objects.new('daze_star', me_); sc.collection.objects.link(st)
    common.outline(st, 0.003); st.parent = spin; a_ = k * 2 * math.pi / 5; st.location = (0.16 * math.cos(a_), 0.16 * math.sin(a_), 0.025 * (k % 2))
    st.rotation_euler = (0, 0, a_ + H); stars_.append(st)
for t_, ang in ((119.6, 0.0), (123.2, 4.0 * 2 * math.pi)):
    spin.rotation_euler = (0, 0, ang); spin.keyframe_insert('rotation_euler', index=2, frame=F(t_))
for fc in spin.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
vis_wins([spin] + stars_, [(119.7, 123.2)])

# ---- dingo teeth (for the bite, the skid and the ending) and front claws
CLW = common.toon('claw', '#2a2220')
fangs = [o_ for o_ in DMOUTH['teeth']]
for o_ in [o_ for o_ in fangs if o_.scale.z > 0.012]:              # ending snarl: the canines grow a little so they read on a phone
    s0_ = o_.scale.copy()
    for t_, k_ in ((147.2, 1.0), (147.4, 1.5), (150.4, 1.5), (150.6, 1.0)): o_.scale = s0_ * k_; o_.keyframe_insert('scale', frame=F(t_))
claws = []
for sd in ('L', 'R'):
    b_ = din.data.bones['fp' + sd]; tip = b_.tail_local
    for k in (-1, 0, 1):
        c_ = common.prim('cone', 'dclaw', (0, 0, 0), (0.007, 0.007, 0.026), CLW, rot=(0, math.radians(115), 0), vertices=8)
        bone_attach(c_, din, 'fp' + sd, V((tip.x + 0.006, tip.y + k * 0.012, tip.z - 0.004))); common.outline(c_, 0.001); claws.append(c_)
vis_wins(claws, [(52.0, 151.3)])
for o_ in claws:                                                  # ending: long claws that read on a phone
    s0_ = o_.scale.copy()
    for t_, k_ in ((147.2, 1.0), (147.35, 1.8), (150.4, 1.8), (150.5, 1.0)): o_.scale = s0_ * k_; o_.keyframe_insert('scale', frame=F(t_))

# ---- the midday sun (huge, rays turning) and the baking ground (cracks spreading around her)
SUNC = V((MID[0] + 2.0, YC + 22.0, 15.0))
sunb = common.prim('uv_sphere', 'big_sun', SUNC, (2.6, 2.6, 2.6), common.toon('big_sun', '#ffd84a', emit=True), segments=96, ring_count=48)
for p_ in sunb.data.polygons: p_.use_smooth = True
common.outline(sunb, 0.08); rays = bpy.data.objects.new('sun_rays', None); sc.collection.objects.link(rays); rays.location = SUNC
# (v6) the sun is re-placed far away in the SOUTH sky by the camera section (_place_sun): the sky move tilts up to it, so it must
# look the same from her door and from the midday spot (no parallax when the camera changes place under it)
ray_objs = []
for k in range(12):
    a_ = 2 * math.pi * k / 12
    r_ = common.prim('cone', 'sun_ray', (6.4 * math.cos(a_), 6.4 * math.sin(a_), 0), (0.85, 0.85, 1.7), common.toon('sun_ray', '#ffb432', emit=True),
                     rot=(0, H, a_), vertices=3)
    r_.parent = rays; common.outline(r_, 0.06); ray_objs.append(r_)
rays.keyframe_insert('rotation_euler', frame=F(6.6)); rays.rotation_euler.rotate_axis('Z', 0.9); rays.keyframe_insert('rotation_euler', frame=F(10.0))
vis_wins([sunb] + ray_objs, [(5.5, 12.0)])
CRK = common.toon('crack', '#4a2416', emit=True); cracks = []
rnd = random.Random(5)
for k in range(9):
    a_ = 2 * math.pi * k / 9 + rnd.uniform(-0.3, 0.3); p_ = V((MID[0] + 0.35 * math.cos(a_), MID[1] + 0.35 * math.sin(a_), 0)); pts = []
    for j in range(7):
        pts.append((p_.x, p_.y, G(p_.x, p_.y) + 0.006)); a_ += rnd.uniform(-0.7, 0.7); p_ = p_ + V((math.cos(a_), math.sin(a_), 0)) * rnd.uniform(0.18, 0.3)
    c_ = poly_curve('crack', pts, 0.011, CRK); c_.data.bevel_factor_end = 0.0; c_.data.keyframe_insert('bevel_factor_end', frame=F(8.5 + 0.05 * k))
    c_.data.bevel_factor_end = 1.0; c_.data.keyframe_insert('bevel_factor_end', frame=F(9.7 + 0.05 * k)); cracks.append(c_)
vis_wins(cracks, [(8.4, 15.3)])

# ---- the tunnel is solid soil until she digs it: slices of the cut-face soil fill the tunnel ahead of her, each vanishes as her
#      claws reach it; roots cross the tunnel and snap; clods fly back between her legs; a spoil heap grows at the door
SOILM = bpy.data.materials.get('soilbands_0.00') or common.toon('fill', '#b0583a')
fill = []
x_ = DOORX + 0.02
while x_ < ROOMX + 0.7:
    cz = pathz(x_) if x_ < 2.7 else S.ROOM[0][1]
    rz = R if x_ < 2.7 else S.ROOM[1][2] + 0.04
    ry = R if x_ < 2.7 else S.ROOM[1][1]
    top = min(cz + rz, -0.004)
    b_ = common.box('fill', x_, x_ + 0.085, FY + 0.003, YC + ry + 0.02, cz - rz - 0.02, top, [SOILM]); b_['x'] = x_; fill.append(b_)
    x_ += 0.08
ROOTM = common.toon('root', '#6b3a22')
roots = []
for rx_ in (0.12, 0.7, 1.45):
    cz = pathz(rx_); pts = [(rx_ - 0.1, FY + 0.01, cz + 0.12), (rx_, YC, cz + 0.02), (rx_ + 0.06, YC + R + 0.1, cz - 0.1)]
    ro = poly_curve('root', pts, 0.016, ROOTM); ro['x'] = rx_; common.outline(ro, 0.002) if ro.type == 'MESH' else None; roots.append(ro)
# when does her nose reach x? (head bone tip, sampled)
def nose_x(f):
    sc.frame_set(f); pb = wom.pose.bones['head']; return (wom.matrix_world @ pb.tail).x
NOSE = [(f, nose_x(f)) for f in range(F(15.4), F(38.9), 3)]
def reach(x):
    for f, nx in NOSE:
        if nx >= x - 0.02: return f
    return F(38.9)
for o_ in fill + roots:
    f_ = reach(o_['x']); common.vis(o_, 1, True); common.vis(o_, f_, False)
CHUNK = common.toon('clay_chunk', '#b0583a'); rch = random.Random(13); chunks = []
def burst(c, f0, n, mat, size=(0.018, 0.034), up=(0.5, 1.0)):
    for j in range(n):
        o_ = common.prim('ico_sphere', 'chunk', tuple(c), (rch.uniform(*size),) * 3, mat, subdivisions=1); common.outline(o_, 0.002); chunks.append(o_)
        v_ = V((-rch.uniform(0.5, 1.1), -rch.uniform(0.05, 0.45), rch.uniform(*up)))
        for df in range(0, 17, 2):
            tt = df / FPS; o_.location = c + v_ * tt + V((0, 0, -4.9 * tt * tt)); o_.rotation_euler = (tt * 9 + j, tt * 7, j)
            o_.keyframe_insert('location', frame=f0 + df); o_.keyframe_insert('rotation_euler', frame=f0 + df)
        common.vis(o_, 1, False); common.vis(o_, f0, True); common.vis(o_, f0 + 17, False)
for k, o_ in enumerate(fill):
    if k % 2: continue
    cz = pathz(o_['x']) if o_['x'] < 2.7 else S.ROOM[0][1]
    burst(V((o_['x'] + 0.04, YC - 0.05, cz)), reach(o_['x']), 4, CHUNK)
for ro in roots:
    f_ = reach(ro['x']); P_ = [V(p_.co[:3]) for p_ in ro.data.splines[0].points]; mid_ = (P_[0] + P_[1]) / 2 * 0.0 + P_[1]
    for a_, sgn in ((P_[0], 1), (P_[2], -1)):                       # each half hinges at its outer end and whips away from the break
        h_ = poly_curve('root_half', [(0, 0, 0), tuple(mid_ - a_)], 0.016, ROOTM); h_.location = a_
        for df, ang in ((0, 0.0), (3, 0.95), (6, 0.75), (10, 0.85), (20, 0.8)):
            h_.rotation_euler = (sgn * ang, -0.35 * ang, 0.4 * sgn * ang); h_.keyframe_insert('rotation_euler', frame=f_ + df)
        common.vis(h_, 1, False); common.vis(h_, f_, True); common.vis(h_, f_ + 24, False)
    burst(mid_, f_, 6, ROOTM, size=(0.008, 0.016), up=(0.8, 1.4))
spoil = common.prim('uv_sphere', 'spoil_heap', (DOORX - 0.55, YC + 0.05, -0.02), (0.36, 0.3, 0.14), bpy.data.materials.get('spoil') or common.toon('spoil2', '#d3865a'), segments=32, ring_count=12)
common.disp(spoil, 0.02, 0.1); common.outline(spoil, 0.003)
for t_, s_ in ((15.4, 0.15), (24.0, 0.7), (38.9, 1.0)):
    spoil.scale = (0.36 * s_, 0.3 * s_, 0.14 * s_); spoil.keyframe_insert('scale', frame=F(t_))
common.vis(spoil, 1, False); common.vis(spoil, F(15.4), True)
# clods: big, many, flung back between her hind legs in arcs (aadi: "debris is not shown thrown")
CLOD = common.toon('clod', '#b8673f'); clods = []
for i in range(28):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.01 + 0.004 * (i % 3),) * 3, CLOD, subdivisions=1); common.outline(c_, 0.003); clods.append(c_)
locf = [fc_of(wom, 'location', k) for k in range(3)]; rotf = fc_of(wom, 'rotation_euler', 2); BW = by_ * WS
for f in range(F(15.5), F(38.9)):
    t = (f - 1) / FPS; P = V([c.evaluate(f) for c in locf]); hd = rotf.evaluate(f); Rm = Euler((0, 0, hd)).to_matrix()
    for i, c_ in enumerate(clods):
        ph = (t * 2.9 + i / len(clods)) % 1.0                        # dig ref (aadi's video): dirt flies low, back and out to the side past
        side = -(BW + 0.035 + 0.16 * ph) * (0.8 + 0.2 * math.sin(i * 1.7))   # the shoulder, always OUTSIDE her body (camera side), lands in ~0.3 s
        loc = P + Rm @ V((0.32 - 0.95 * ph, side * min(1.0, ph / 0.18 + 0.35), 0.04 + 0.2 * math.sin(math.pi * ph) - 0.04 * ph))
        c_.location = loc; c_.rotation_euler = (t * 7 + i, t * 5, i)
        c_.keyframe_insert('location', frame=f); c_.keyframe_insert('rotation_euler', frame=f)
vis_wins(clods, [(15.5, 38.9)])
# a jelly bean pops up next to the x-ray baby ("the size of a jelly bean")
jbean = common.prim('uv_sphere', 'jellybean', (0, 0, 0), (0.026, 0.015, 0.015), common.toon('jellybean', '#ff4f7b', emit=True), segments=24, ring_count=12, rot=(0, 0, 0.4))
common.outline(jbean, 0.002); jbean.constraints.new('COPY_LOCATION').target = wom
jbean.constraints[0].use_offset = False
jb_off = bpy.data.objects.new('jb_off', None); sc.collection.objects.link(jb_off)
jbean.constraints.remove(jbean.constraints[0]); jbean.parent = jroot; jbean.location = (0.012 / WS, 0.07 / WS, 0.004 / WS)   # right beside the peeking joey: same size
for t_, s_ in ((27.3, 0.0), (27.55, 2.4), (27.7, 2.0)):
    jbean.scale = V((0.03, 0.018, 0.018)) * s_ / 3.6 / WS; jbean.keyframe_insert('scale', frame=F(t_))
vis_wins([jbean], [(27.3, 29.6)])

# ---- grass she actually eats: tufts that shrink to the roots while she nibbles (night grazing + the wander)
TG = common.toon('tuft', '#8fcf4a'); TGd = common.toon('tuft_d', '#6fae3a')
def tuft(x, y, t0, t1, hide=None):
    objs = []
    for j in range(11):
        a_ = j * 2.4; o_ = common.prim('cone', 'tuft', (x + 0.045 * math.cos(a_), y + 0.045 * math.sin(a_), 0.0), (0.018, 0.018, 0.16 + 0.04 * (j % 3)),
                                       TG if j % 2 else TGd, rot=(0.3 * math.cos(a_ * 1.3), 0.3 * math.sin(a_ * 1.3), 0), vertices=5)
        o_.scale.z = 0.16 + 0.04 * (j % 3)
        if t0 is not None: o_.keyframe_insert('scale', index=2, frame=F(t0)); o_.scale.z = 0.012; o_.keyframe_insert('scale', index=2, frame=F(t1))
        objs.append(o_)
    if hide: vis_wins(objs, [hide])
    return objs
def mouth_at(rig, t):
    sc.frame_set(F(t)); pb = rig.pose.bones['jaw']; return rig.matrix_world @ pb.tail
m_ = mouth_at(wom, 47.0); tufts = tuft(m_.x, m_.y, 47.0, 51.0, (43.4, 52.9))
for (wx, wy, _z), (a, b) in zip(WANDER, ((53.6, 54.3), (55.2, 55.8), (56.7, 59.6))):
    m_ = mouth_at(wom, a + 0.2); tufts += tuft(m_.x, m_.y, a, b, (43.4, b + 0.3))
# grass PATCHES (aadi v2 note 8): a clump around every spot she eats, and more patches along the way she wanders
rg_ = random.Random(11)
def patch(x, y, n=9, r=0.2, t_eat=None, keep=(43.4, 60.5)):
    out = []
    for j in range(n):
        a_ = rg_.uniform(0, 2 * math.pi); d_ = r * math.sqrt(rg_.uniform(0.15, 1.0))
        px, py = x + d_ * math.cos(a_), y + d_ * math.sin(a_)
        if t_eat and d_ < r * 0.5: out += tuft(px, py, t_eat[0], t_eat[1], keep)
        else: out += tuft(px, py, None, None, keep)[:7]
    return out
m_ = mouth_at(wom, 47.0); tufts += patch(m_.x + 0.05, m_.y, 10, 0.26, (47.5, 51.0))
for (wx, wy, _z), (a, b) in zip(WANDER, ((53.6, 54.3), (55.2, 55.8), (56.7, 59.6))):
    m_ = mouth_at(wom, a + 0.2); tufts += patch(m_.x + 0.04, m_.y, 8, 0.22, (a + 0.1, b))
for px, py in ((-1.4, YC + 0.9), (-1.9, YC + 0.2), (-3.0, YC + 1.0), (-4.6, YC + 0.25), (-5.0, YC + 1.2), (-6.6, YC + 0.4), (-7.0, YC + 1.5), (-8.6, YC + 0.6),
               (-1.0, YC + 1.4), (-2.0, YC + 1.25), (-2.9, YC + 0.0), (-3.4, YC + 1.6), (-4.0, YC + 0.9), (-5.6, YC + 0.0), (-6.2, YC + 1.1),
               (-7.3, YC + 0.1), (-8.2, YC + 1.6), (-3.0, YC + 2.0), (-1.6, YC + 2.0), (-6.8, YC + 2.2)):
    tufts += patch(px, py, 8, 0.22)
for o_ in tufts: o_.location.z = G(o_.location.x, o_.location.y) + 0.02
jb_ = wom.data.bones['jaw']; JT = jb_.tail_local; stalks = []
for k in range(3):                                                # grass stalks sticking out of her mouth, pulled in as she chews
    o_ = common.prim('cone', 'stalk', (0, 0, 0), (0.006 / WS, 0.006 / WS, 0.05 / WS), TG if k % 2 else TGd, rot=(0.25 * (k - 1), math.radians(100 + 12 * k), 0), vertices=5)
    bone_attach(o_, wom, 'jaw', V((JT.x + 0.01 / WS, JT.y + (k - 1) * 0.012 / WS, JT.z - 0.004 / WS))); common.outline(o_, 0.0012); stalks.append(o_)
    s0_ = o_.scale.copy()
    for fr in range(F(46.3), F(59.9), 3):
        t = (fr - 1) / FPS; o_.scale = s0_ * (0.35 + 0.65 * ((t * 1.6 + k / 3) % 1.0)); o_.keyframe_insert('scale', frame=fr)
vis_wins(stalks, [(46.5, 52.7), (53.7, 54.3), (55.3, 55.8), (56.8, 60.6)])

# a dotted trail from her burrow to her ("farther she wanders from her burrow"): dots pop in behind her
DOT = common.toon('trail', '#fff2c8', emit=True); dots = []
pts_ = [V((DOORX - 0.4, YC, 0)), V(GRAZE)] + [V(w) for w in WANDER]
L_tot = sum((b - a).length for a, b in zip(pts_[:-1], pts_[1:])); n_ = int(L_tot / 0.22)
def along(u):
    d_ = u * L_tot
    for a, b in zip(pts_[:-1], pts_[1:]):
        if d_ <= (b - a).length: return a.lerp(b, d_ / max(1e-6, (b - a).length))
        d_ -= (b - a).length
    return pts_[-1]
for k in range(n_):
    p_ = along(k / n_); d_ = common.prim('cylinder', 'trail_dot', (p_.x, p_.y, G(p_.x, p_.y) + 0.004), (0.035, 0.035, 0.004), DOT, vertices=12); dots.append(d_)
    t_on = 52.75 + 3.6 * k / n_; common.vis(d_, 1, False); common.vis(d_, F(t_on), True); common.vis(d_, F(58.0), False)

# ---- the sprinter (aadi's refs: tall, long legs, yellow vest with green stripes, green shorts, gold spikes; knees high, arms
#      pumping at 90 deg). A cartoon runner built from simple parts, procedural run cycle; he passes her on "Usain Bolt".
SKIN = common.toon('runner_skin', '#5b3a28'); YEL = common.toon('vest', '#f4d23a'); GRN = common.toon('shorts', '#1f9a4a'); GOLD = common.toon('spikes', '#d9b45a')
WHITE = common.toon('bib', '#ffffff'); INKM = common.toon('runner_ink', '#1b1414', emit=True)
def part(kind, name, loc, scale, mat, parent, rot=(0, 0, 0), **kw):
    o = common.prim(kind, name, loc, scale, mat, rot=rot, **kw); o.parent = parent; common.outline(o, 0.006); return o
def joint(name, loc, parent):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.location = loc; return e
runner = bpy.data.objects.new('runner', None); sc.collection.objects.link(runner)
pelvis = joint('r_pelvis', (0, 0, 1.0), runner)
torso = joint('r_torso', (0, 0, 0.0), pelvis)
part('uv_sphere', 'r_chest', (0, 0, 0.33), (0.13, 0.19, 0.3), YEL, torso, segments=24, ring_count=12)
for k in range(3): part('cube', 'r_stripe', (0.112 - 0.004 * k, -0.05 + 0.05 * k, 0.3), (0.012, 0.008, 0.22), GRN, torso)
part('cube', 'r_bib', (0.128, 0, 0.3), (0.006, 0.09, 0.06), WHITE, torso)
part('uv_sphere', 'r_hips', (0, 0, 0.02), (0.13, 0.17, 0.12), GRN, torso, segments=20, ring_count=10)
neck = joint('r_neck', (0.0, 0, 0.62), torso)
part('cylinder', 'r_neckc', (0, 0, 0.04), (0.05, 0.05, 0.06), SKIN, neck)
part('uv_sphere', 'r_head', (0.02, 0, 0.16), (0.1, 0.09, 0.12), SKIN, neck, segments=24, ring_count=12)
for sd in (-1, 1):
    part('uv_sphere', 'r_ear', (0.0, sd * 0.088, 0.16), (0.02, 0.012, 0.03), SKIN, neck, segments=10, ring_count=6)
    part('uv_sphere', 'r_eye', (0.105, sd * 0.035, 0.18), (0.012, 0.016, 0.016), WHITE, neck, segments=10, ring_count=6)
    part('uv_sphere', 'r_pupil', (0.115, sd * 0.035, 0.18), (0.006, 0.008, 0.008), INKM, neck, segments=8, ring_count=6)
part('cube', 'r_mouth', (0.112, 0, 0.11), (0.004, 0.025, 0.004), INKM, neck)
LIMB = {}
for sd, s in (('L', 1), ('R', -1)):
    hip = joint('r_hip' + sd, (0, s * 0.09, 0.0), pelvis)
    part('cylinder', 'r_thigh', (0, 0, -0.22), (0.07, 0.07, 0.22), SKIN, hip, vertices=16)
    part('cylinder', 'r_short', (0, 0, -0.07), (0.085, 0.085, 0.08), GRN, hip, vertices=16)
    knee = joint('r_knee' + sd, (0, 0, -0.46), hip)
    part('cylinder', 'r_shin', (0, 0, -0.23), (0.055, 0.055, 0.23), SKIN, knee, vertices=16)
    ank = joint('r_ankle' + sd, (0, 0, -0.48), knee)
    part('cube', 'r_shoe', (0.06, 0, -0.03), (0.11, 0.045, 0.035), GOLD, ank)
    sh = joint('r_shoulder' + sd, (0, s * 0.2, 0.55), torso)
    part('cylinder', 'r_uarm', (0, 0, -0.15), (0.045, 0.045, 0.15), SKIN, sh, vertices=14)
    el = joint('r_elbow' + sd, (0, 0, -0.3), sh)
    part('cylinder', 'r_farm', (0, 0, -0.13), (0.04, 0.04, 0.13), SKIN, el, vertices=14)
    part('uv_sphere', 'r_hand', (0, 0, -0.29), (0.045, 0.035, 0.05), SKIN, el, segments=12, ring_count=8)
    LIMB[sd] = (hip, knee, ank, sh, el)
RUN0, RUN1 = 63.5, 66.0; RX0, RX1 = -9.5, -20.5; RY = YC + 0.75      # comes from behind both of them and passes her (behind them from the camera)
for f in range(F(RUN0) - 2, F(RUN1) + 2):
    t = (f - 1) / FPS; u = (t - RUN0) / (RUN1 - RUN0); x = RX0 + (RX1 - RX0) * u; ph = 2 * math.pi * 2.6 * t
    runner.location = (x, RY, G(x, RY) + 0.04 * abs(math.sin(ph))); runner.rotation_euler = (0, 0, math.pi); runner.keyframe_insert('location', frame=f); runner.keyframe_insert('rotation_euler', frame=f)
    torso.rotation_euler = (0, math.radians(12), 0); torso.keyframe_insert('rotation_euler', frame=f)
    for sd, s in (('L', 0.0), ('R', math.pi)):
        hip, knee, ank, sh, el = LIMB[sd]; p_ = ph + s; sw = math.sin(p_)
        hip.rotation_euler = (0, -math.radians(10 + 50 * sw), 0)                  # knees high in front, long push behind
        knee.rotation_euler = (0, math.radians(15 + 85 * max(0.0, math.cos(p_ - 0.6))), 0)
        ank.rotation_euler = (0, -math.radians(15 * sw), 0)
        sh.rotation_euler = (0, math.radians(55 * sw), 0); el.rotation_euler = (0, -math.radians(95), 0)
        for o_ in (hip, knee, ank, sh, el): o_.keyframe_insert('rotation_euler', frame=f)
runner_parts = [runner] + list(runner.children_recursive)
vis_wins(runner_parts, [(RUN0 - 0.05, RUN1 + 0.05)])

# ---- dust puffs kicked up behind the sprinting animals (cartoon speed)
PUFF = common.toon('puff', '#e8c6a0'); puffs = []
def puff_trail(src_fn, t0, t1, every=0.08, size=0.09, life=0.45):
    t = t0; k = 0
    while t < t1:
        p_ = src_fn(t); o_ = common.prim('ico_sphere', 'puff', (p_.x, p_.y, G(p_.x, p_.y) + 0.04), (0.001,) * 3, PUFF, subdivisions=2); common.outline(o_, 0.003)
        for tt, s_, dz in ((t, 0.001, 0.0), (t + life * 0.3, size, 0.04), (t + life, 0.001, 0.09)):
            o_.scale = (s_,) * 3; o_.location.z = G(p_.x, p_.y) + 0.04 + dz; o_.keyframe_insert('scale', frame=F(tt)); o_.keyframe_insert('location', index=2, frame=F(tt))
        common.vis(o_, 1, False); common.vis(o_, F(t), True); common.vis(o_, F(t + life) + 1, False); puffs.append(o_); t += every; k += 1
def rig_pos(rig, back=0.3):
    lf = [fc_of(rig, 'location', k) for k in range(3)]; rf = fc_of(rig, 'rotation_euler', 2)
    def fn(t):
        f = F(t); hd = rf.evaluate(f); return V([c.evaluate(f) for c in lf]) - V((math.cos(hd), math.sin(hd), 0)) * back
    return fn
puff_trail(rig_pos(din, 0.4), 60.3, 72.5); puff_trail(rig_pos(wom, 0.3), 60.75, 71.9, size=0.07)
puff_trail(lambda t: V((RX0 + (RX1 - RX0) * (t - RUN0) / (RUN1 - RUN0) + 0.2, RY, 0)), RUN0 + 0.1, RUN1 - 0.1, every=0.07, size=0.12)
# cartoon stretch while sprinting (squash-stretch along the run)
for rig, wins in ((din, [(60.2, 67.6), (67.65, 72.6)]), (wom, [(60.65, 67.6), (67.65, 72.0)])):
    s0 = rig.scale[0]
    for a, b in wins:
        for t_, k in ((a - 0.05, 1.0), (a + 0.15, 1.13), (b - 0.15, 1.13), (b + 0.05, 1.0)):
            rig.scale = (s0 * k, s0, s0 / k ** 0.5); rig.keyframe_insert('scale', frame=F(t_))
# 3D speed lines (aadi v4 note 13: this is 3D, not 2D): white streaks trail BEHIND each runner, opposite its run direction
STRK = common.toon('streak', '#ffffff', emit=True)
def streaks(rig, t0, t1, n=7, back=0.35, hz_=(0.06, 0.42), side=0.22):
    lf = [fc_of(rig, 'location', k) for k in range(3)]; rf = fc_of(rig, 'rotation_euler', 2); rr = random.Random(len(rig.name) * 7)
    objs = []; lay = [(rr.uniform(-side, side), rr.uniform(*hz_), rr.uniform(0.18, 0.34)) for _ in range(n)]
    for i in range(n):
        o_ = common.prim('cylinder', 'streak', (0, 0, -5), (0.007, 0.007, 0.15), STRK, vertices=6); common.outline(o_, 0.0015); objs.append(o_)
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; hd = rf.evaluate(f); Pp = V([c.evaluate(f) for c in lf]); fw = V((math.cos(hd), math.sin(hd), 0)); sd = V((-math.sin(hd), math.cos(hd), 0))
        e_ = fw.to_track_quat('Z', 'Y').to_euler()
        for i, o_ in enumerate(objs):
            ph = (t * 2.6 + i / n) % 1.0; so_, zo_, L_ = lay[i]
            o_.location = Pp - fw * (back + 0.75 * ph + L_) + sd * so_ + V((0, 0, zo_)); o_.rotation_euler = e_
            o_.scale = (0.007, 0.007, L_ * (1.0 - 0.6 * ph) / 2)
            for p_ in ('location', 'rotation_euler', 'scale'): o_.keyframe_insert(p_, frame=f)
    vis_wins(objs, [(t0, t1)])
streaks(din, 60.3, 72.5, back=0.45, hz_=(0.12, 0.62), side=0.25); streaks(wom, 60.8, 71.9, back=0.3, hz_=(0.05, 0.4), side=0.25)
# the bush rustles while the dingo hides in it, then bursts as it runs out
for o_ in bush_objs:
    r0 = o_.rotation_euler.copy()
    for fr in range(F(52.0), F(60.2), 2):
        t = (fr - 1) / FPS; k_ = 0.04 if t < 59.7 else 0.12 * max(0.0, 1 - (t - 59.7) / 0.5)
        o_.rotation_euler = (r0.x + k_ * math.sin(t * 23), r0.y + k_ * math.cos(t * 19), r0.z); o_.keyframe_insert('rotation_euler', frame=fr)
# a waterhole she can't go to (the dingo is in the way)
pond = common.prim('cylinder', 'waterhole', (BX + 2.1, BY - 2.6, 0.003), (0.55, 0.4, 0.006), common.toon('water', '#58b6e8', emit=True), vertices=32)
common.outline(pond, 0.003); vis_wins([pond], [(132.9, 137.0)])

# ---- the hero mound turns to glass when the action is inside it (Zack D see-through, only for hidden parts)
MXR = [(72.36, 88.4), (93.3, 121.3), (125.3, 133.3), (136.9, 143.4)]
mglass = glass_copy(HERO['hump'], glass_mat('xr_mound', col=(0.55, 0.85, 0.6), rim=1.8, tint=(0.9, 1.0, 0.92)), 'mound_glass')
swap([HERO['hump']] + HERO['dress'], mglass, MXR)
print('PROPS %.0f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------------------------------------------------------- no merging
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return t
BAD = []; BITES = []
for f in range(F(51.9), F(151.3), 2):
    sc.frame_set(f)
    if wb.hide_render or db.hide_render: continue
    n = len(bvh(wb).overlap(bvh(db)))
    if n and (93.4 <= (f - 1) / FPS <= 103.4 or 112.3 <= (f - 1) / FPS <= 119.5) and n < 800: BITES.append((f, n)); continue   # jaws ON her butt, her back ON its face (aadi v4 notes 21, 23)
    if n: BAD.append((f, n))
print('OVERLAP frames:', len(BAD), BAD, flush=True); print('BITE contact frames:', len(BITES), BITES[:20], flush=True)
if 'check' in argv:
    if 'save' in argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'check.blend'))
    sys.exit(0)

# ---------------------------------------------------------------------------------------------------------------- camera
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.02; cd.clip_end = 400; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
def bonept(rig, bone, t, end='mid'):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]
    p = pb.head if end == 'head' else pb.tail if end == 'tail' else (pb.head + pb.tail) / 2
    return rig.matrix_world @ p
def mid(rig, t): return (bonept(rig, 'hips', t, 'head') + bonept(rig, 'chest', t, 'tail')) / 2
# ---- camera v3 (aadi v2 notes: "study the beaver and prairie dog camera"): the beaver Short's system, rebuilt here.
# Every narrated line gets ONE composition that drifts slowly while the line plays (push-in / slide / orbit, never still), and the
# camera only travels between lines, in a short arcing glide that lands as the next line starts. So a shot never leaves its
# subject before its line ends. Follow shots track a smoothed point on a character (no gait bob); everything is close (the subject
# fills a third to half of the frame), and the camera changes height and side often (low, eye level, high, front, rear, side).
TRK = {}
def _sample(rig):
    lf = [fc_of(rig, 'location', k) for k in range(3)]; hf = fc_of(rig, 'rotation_euler', 2)
    out = {}
    for f in range(1, NF + 2, 2):
        sc.frame_set(f); hd_ = rig.pose.bones['head']
        out[f] = (mid(rig, (f - 1) / FPS) if False else (rig.matrix_world @ ((rig.pose.bones['hips'].head + rig.pose.bones['chest'].tail) / 2)),
                  rig.matrix_world @ ((hd_.head + hd_.tail) / 2), hf.evaluate(f))
    fs = sorted(out); sm_ = {}
    for i, f in enumerate(fs):                                   # smooth over +-4 samples (0.27 s): no gait bob in follow shots
        win = [out[fs[j]] for j in range(max(0, i - 4), min(len(fs), i + 5))]
        sm_[f] = (sum((w[0] for w in win), V()) / len(win), sum((w[1] for w in win), V()) / len(win), sum(w[2] for w in win) / len(win))
    return fs, sm_
for rig in (wom, din): TRK[rig.name] = _sample(rig)
def trk(rig, t, part):
    fs, d_ = TRK[rig.name]; f = (t * FPS) + 1; i = max(0, min(len(fs) - 2, int((f - 1) // 2))); a, b = fs[i], fs[i + 1]
    u = max(0.0, min(1.0, (f - a) / (b - a))); A, B = d_[a], d_[b]
    p = A[0].lerp(B[0], u) if part == 'mid' else A[1].lerp(B[1], u)
    return p, A[2] + (B[2] - A[2]) * u
def sm1(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
SH = []                                                          # (t, pose(t, k) -> (loc, tgt, lens))
def fix(t, la, ta, lens=28, lb=None, tb=None, lens_b=None):
    la, ta = V(la), V(ta); lb = V(lb) if lb is not None else None; tb = V(tb) if tb is not None else None
    if lb is None:                                               # auto drift (beaver): 10% push-in + a small slide
        dv = ta - la; sd = V((dv.y, -dv.x, 0)).normalized() * dv.length * 0.04 * (1 if len(SH) % 2 else -1); lb = la + dv * 0.1 + sd; tb = ta + sd * 0.5
    if tb is None: tb = ta
    lb_ = lens_b or lens
    SH.append((t, lambda t_, k: (la.lerp(lb, k), ta.lerp(tb, k), lens + (lb_ - lens) * k)))
def fol(t, rig, oa, ob=None, part='mid', toff=(0, 0, 0), lens=28, lens_b=None, world=False, tpart=None):
    """camera = smoothed point on rig + offset (in the rig's heading frame: x forward, y left, z up; or world)"""
    oa = V(oa); ob = V(ob) if ob is not None else oa * 0.86; toff = V(toff); lb_ = lens_b or lens
    def pose(t_, k):
        p, hd = trk(rig, t_, part); R_ = Matrix.Identity(3) if world else Euler((0, 0, hd)).to_matrix()
        pt = p if tpart is None else trk(rig, t_, tpart)[0]
        return p + R_ @ oa.lerp(ob, k), pt + R_ @ toff, lens + (lb_ - lens) * k
    SH.append((t, pose))
def fol2(t, w, oa, ob=None, toff=(0, 0, 0), lens=26, lens_b=None):
    """chase: camera = world offset from a point between her (w=0) and the dingo (w=1); aims at that point (both in frame)"""
    oa = V(oa); ob = V(ob) if ob is not None else oa * 0.9; toff = V(toff); lb_ = lens_b or lens
    def pose(t_, k):
        p = trk(wom, t_, 'mid')[0].lerp(trk(din, t_, 'mid')[0], w); return p + oa.lerp(ob, k), p + toff, lens + (lb_ - lens) * k
    SH.append((t, pose))
def orbit(t, c, r, z, a0, a1, lens=18, tz=0.0):          # drone shot circling a point (aadi v4 note 18)
    c = V(c)
    SH.append((t, lambda t_, k: (c + V((r * math.cos(a0 + (a1 - a0) * k), r * math.sin(a0 + (a1 - a0) * k), z)), c + V((0, 0, tz)), lens)))
def at(t, line_start):                                           # a shot that must be settled when its line starts
    return line_start - 0.12
MO = BY - MOUTH
c0 = V(MID); hk_l, hk_t = V((BX + 0.08, MO - 2.35, 0.34)), V((BX, MO + 0.02, 0.2))
# 1 hook ---------------------------------------------------------------------------------------------------------------------------
fix(0.0, hk_l, hk_t, 30, (BX + 0.06, MO - 1.95, 0.3), (BX, MO - 0.45, 0.22), 32)        # "If a wombat": in on her face as she steps out
fol(1.38, wom, (-0.85, -0.45, 0.16), (-0.72, -0.38, 0.13), toff=(-0.3, 0, -0.08), lens=34)   # "keep her baby alive": from BEHIND her, the joey peeking out
fol(at(0, 2.70), wom, (0.62, -0.16, 0.04), (0.5, -0.12, 0.03), part='head', lens=32)    # "she only needs one thing": her face, nodding
fol(at(0, 4.64), wom, (-1.2, -0.28, 0.14), (-1.0, -0.22, 0.12), toff=(-0.3, 0, 0.02), lens=30)   # "a really good butt": on her butt
SKYMOVE = 5.8
# 2 midday -------------------------------------------------------------------------------------------------------------------------
BAKE_T = 8.6; BAKE_L, BAKE_T0 = V((c0.x + 1.0, c0.y + 2.3, 1.05)), V((c0.x + 0.05, c0.y, 0.0))
fix(BAKE_T, BAKE_L, BAKE_T0, 24, (c0.x + 1.25, c0.y + 1.75, 0.55), (c0.x + 0.05, c0.y, 0.06), 26)   # baking ground (looks south, toward the sun)
fol(at(0, 10.48), wom, (0.62, -0.46, 0.05), (0.52, -0.38, 0.04), part='head', lens=34)  # 3 can't sweat: her panting face
fol(at(0, 11.96), wom, (1.5, -1.3, 0.45), (1.36, -1.18, 0.4), part='mid', toff=(0.3, 0, 0.0), lens=26)   # wanders, swirly eyes, faints: 3/4 front, whole body, WIDER (aadi v5 note 2)
# 4 dig -----------------------------------------------------------------------------------------------------------------------------
fol(at(0, 14.70), wom, (0.95, -1.0, 0.28), (0.55, -0.95, 0.2), lens=28)                # off to dig
fol(15.6, wom, (0.55, -1.25, 0.1), (0.28, -1.15, 0.05), part='head', toff=(-0.12, 0, -0.04), lens=28)   # claws through the turf: low side-front
fol(17.0, wom, (-0.05, -1.15, 0.12), (0.35, -1.1, 0.06), part='head', toff=(-0.12, 0, -0.05), lens=28)  # "clay and roots": the camera orbits
fix(at(0, 18.52), (0.75, FY - 3.3, 0.35), (0.75, YC, -0.3), 24, (0.85, FY - 3.0, 0.22), (0.85, YC, -0.32), 24)   # 5 a few metres down
fix(at(0, 19.94), (0.9, FY - 3.2, 0.25), (0.9, YC, -0.32), 24, (1.15, FY - 3.5, 0.15), (1.1, YC, -0.38), 24)   # stays cool all day
fix(at(0, 22.20), (1.45, FY - 4.1, 0.2), (1.45, YC, -0.42), 23, (1.55, FY - 4.4, 0.28), (1.5, YC, -0.42), 23)  # "that's the burrow"
fol(at(0, 23.44), wom, (-0.8, -0.78, 0.12), (-0.58, -0.72, 0.08), toff=(-0.22, 0, 0), lens=30)   # 6 dirt flies backwards past her
fol(at(0, 25.50), wom, (-0.75, -0.7, 0.06), (-0.6, -0.6, 0.04), toff=(-0.3, 0, -0.08), lens=36)   # "she's not alone": behind her
fol(26.5, wom, (-0.6, -0.62, 0.0), (-0.5, -0.55, -0.01), toff=(-0.3, 0, -0.1), lens=40)       # the baby (aadi's ref: rear 3/4, low)
fol(at(0, 29.68), wom, (-0.62, -0.85, 0.06), (-0.48, -0.76, 0.04), toff=(-0.15, 0, -0.02), lens=30)   # right in the line of fire
fol(at(0, 31.68), wom, (-0.45, -0.75, 0.04), (-0.55, -0.62, 0.02), toff=(-0.25, 0, -0.08), lens=36)   # x-ray: the pouch opens backwards
fol(at(0, 33.82), wom, (-0.45, -0.8, 0.02), (-0.52, -0.7, 0.02), toff=(-0.3, 0, -0.03), lens=34)    # towards her tail
fol(at(0, 34.98), wom, (-0.68, -0.5, 0.06), (-0.58, -0.44, 0.05), toff=(-0.3, 0, -0.08), lens=38)    # not a crumb lands on her baby: from BEHIND, the smiling joey
fol(at(0, 37.18), wom, (0.1, -1.4, 0.12), (0.0, -1.55, 0.16), lens=28)                      # "the backwards pouch"
fol(at(0, 38.98), wom, (0.05, -1.2, 0.1), (0.05, -1.08, 0.08), lens=28)                    # 7 starving: SIDE view (aadi v4 note 6)
fol(at(0, 41.10), wom, (0.1, -1.25, 0.12), (0.12, -1.4, 0.16), part='mid', toff=(0.15, 0, 0), lens=26)    # no grass underground
fix(42.62, (ROOMX - 0.4, FY - 1.2, 0.25), (ROOMX - 0.7, FY + 60.0, 9.0), 24, (ROOMX - 0.55, FY - 1.0, 1.3), (ROOMX - 0.8, FY + 60.0, 9.5), 24)   # crane up out of the den to the sky: sun sets, moon rises (beaver)
fol(44.3, wom, (-1.15, 0.6, 0.55), (-1.35, 0.8, 0.5), toff=(0.35, 0, 0.0), lens=28)          # 8 tilt down, the camera follows her out of the burrow
fol(at(0, 45.42), wom, (0.75, -0.48, 0.1), (0.62, -0.42, 0.08), part='head', lens=30)    # 8 she comes out to graze: her face
fol(at(0, 47.00), wom, (0.9, -1.05, 0.4), (1.55, -1.8, 0.85), lens=26)                    # 9 eight hours a night: zooms OUT while time races
fol(at(0, 48.82), wom, (0.45, 0.38, -0.02), (0.38, 0.32, -0.03), part='head', toff=(0, 0, -0.08), lens=34)  # other side, close: nibbling down to the roots
fol(at(0, 51.34), wom, (0.92, -1.0, 0.32), (1.02, -1.2, 0.36), lens=28)                   # "the midnight snack"
fol(at(0, 52.70), wom, (0.95, -1.2, 0.45), (1.0, -1.6, 0.75), lens=26)                     # 10 the more she eats...
fix(at(0, 54.44), (-4.0, YC - 6.0, 4.3), (-4.0, YC + 0.8, 0.0), 17, (-4.5, YC - 6.4, 4.7), (-4.3, YC + 0.8, 0.0), 16)   # ...the farther she wanders: door + her in one wide shot
fol(56.64, din, (0.85, 0.55, 0.12), (0.72, 0.45, 0.1), part='head', lens=32)                 # 11 far from home: the dingo creeping in, its face (aadi v4 note 6)
fol(at(0, 58.30), din, (-0.85, 0.42, 0.42), (-0.72, 0.36, 0.38), part='head', toff=(1.4, -0.1, -0.2), lens=30)   # over its shoulder: it finds her
fol2(at(0, 59.78), 0.6, (0.5, -3.5, 0.55), (0.15, -3.3, 0.5), lens=24)     # 12 60 km/h: it launches after her, both in frame, side on
fol2(at(0, 62.18), 0.3, (-1.75, -1.85, 0.42), (-1.55, -1.7, 0.4), lens=26)   # 13 40 km/h: from AHEAD of her, 3/4 front: her face, the dingo right behind her
fol2(at(0, 63.66), 0.35, (0.4, -3.7, 0.8), (-0.4, -3.8, 0.85), toff=(0.0, 0.5, 0.35), lens=24)   # 14 the sprinter passes them
fol2(at(0, 65.68), 0.45, (2.3, -1.6, 0.7), (2.05, -1.45, 0.65), lens=26)     # 15 not fast enough: from behind the dingo, both running away from us
fol(at(0, 67.72), wom, (1.4, -2.6, 1.3), (0.6, -2.4, 1.1), world=True, toff=(-1.8, 0.8, 0.0), lens=24)   # 16 never far from a door
orbit(at(0, 70.20), (-19.0, YC + 3.0, 0.0), 5.6, 3.2, math.radians(-112), math.radians(-70), 20)               # 18 drone circles her burrows
fix(at(0, 72.48), (BX - 2.15, BY - 1.75, 1.05), (BX, BY - 0.75, 0.15), 26, (BX - 2.05, BY - 0.95, 1.05), (BX, BY + 0.3, 0.15), 26)   # runs for the nearest one: west side, mound glass, she runs in (aadi v5 note 4)
fix(at(0, 74.12), (BX - 0.95, BY - 3.1, 0.72), (BX, BY - 0.8, 0.25), 28, (BX - 0.6, BY - 2.85, 0.6), (BX, BY - 0.75, 0.25), 28)   # "the escape plan"
fix(at(0, 75.90), (BX + 0.7, BY + 2.4, 0.6), (BX, BY + 1.2, 0.22), 32, (BX + 0.6, BY + 2.25, 0.55), (BX, BY + 1.2, 0.22), 34)   # you'd think she's safe
fix(at(0, 77.54), (BX + 1.7, BY - 1.4, 0.6), (BX, BY - 0.2, 0.28), 26, (BX + 1.5, BY - 1.1, 0.56), (BX, BY - 0.15, 0.28), 27)   # until it follows her in
fix(at(0, 80.12), (BX + 1.15, BY + 0.55, 0.88), (BX, BY + 0.75, 0.22), 30, (BX + 1.1, BY + 0.48, 0.92), (BX, BY + 0.72, 0.22), 30)   # 16 inside, can't turn
fix(at(0, 82.74), (BX + 0.02, BY + 0.2, 1.3), (BX, BY + 0.75, 0.15), 30, (BX + 0.06, BY + 0.35, 1.2), (BX, BY + 0.75, 0.15), 31)   # 17 as wide as her body
fix(at(0, 85.80), (BX + 1.5, BY - 1.2, 0.5), (BX, BY - 0.1, 0.25), 28, (BX + 1.4, BY - 1.1, 0.48), (BX, BY - 0.15, 0.25), 28)   # she stops
fix(at(0, 86.96), (BX - 0.8, MO - 1.25, 0.36), (BX, MO, 0.24), 30, (BX - 0.7, MO - 1.4, 0.38), (BX, MO, 0.24), 30)   # plugs it with her butt
fix(at(0, 88.74), (BX - 0.7, MO - 1.6, 0.4), (BX, MO, 0.24), 28, (BX - 0.6, MO - 1.75, 0.42), (BX, MO, 0.24), 28)    # "the butt gate"
fix(at(0, 90.26), (BX - 0.75, MO - 0.5, 0.34), (BX, MO, 0.24), 32, (BX - 0.65, MO - 0.42, 0.32), (BX, MO, 0.24), 34)   # 18 her butt: the only thing it can reach
fol(91.55, din, (0.55, 0.6, 0.06), (0.48, 0.52, 0.05), part='head', lens=30)   # the dingo's face, front on
fix(93.40, (BX + 0.6, MO - 0.8, 0.3), (BX, MO - 0.02, 0.25), 30, (BX + 0.52, MO - 0.7, 0.29), (BX, MO - 0.02, 0.25), 32)   # the bite: front-right, jaws ON her butt in the door (v5a)
fix(95.10, (BX + 0.62, MO - 0.3, 0.3), (BX, MO + 0.02, 0.24), 34, (BX + 0.5, MO - 0.25, 0.29), (BX, MO + 0.04, 0.24), 37)   # hard cartilage: close on her butt, the plate (aadi v5 note 5)
fix(98.08, (BX - 0.6, MO - 0.78, 0.3), (BX, MO - 0.02, 0.25), 32, (BX - 0.52, MO - 0.68, 0.29), (BX, MO - 0.02, 0.25), 34)   # front-left: the teeth skid off (v5a)
fix(at(0, 101.68), (BX + 0.75, MO - 0.85, 0.24), (BX, MO - 0.1, 0.16), 32, (BX + 0.66, MO - 0.76, 0.23), (BX, MO - 0.1, 0.16), 34)   # 19 barely a tail to grab
fix(at(0, 103.60), (BX + 0.9, MO - 1.2, 0.85), (BX, MO, 0.24), 30, (BX + 0.8, MO - 1.1, 0.8), (BX, MO, 0.24), 32)   # "the iron butt"
fix(at(0, 105.16), (BX + 1.2, MO - 1.3, 0.55), (BX, MO + 0.1, 0.42), 28, (BX + 1.1, MO - 1.2, 0.6), (BX, MO + 0.1, 0.42), 28)   # bite-proof
fix(at(0, 106.86), (BX + 1.25, BY - 0.95, 0.72), (BX, BY - 0.3, 0.45), 28, (BX + 1.15, BY - 0.85, 0.7), (BX, BY - 0.3, 0.46), 28)   # the only gap left
fix(at(0, 109.16), (BX + 1.1, BY - 0.62, 0.62), (BX, BY - 0.1, 0.5), 30, (BX + 1.0, BY - 0.52, 0.6), (BX, BY - 0.05, 0.5), 31)   # 20 pushes its head in
fix(at(0, 111.44), (BX + 0.8, BY - 0.4, 0.6), (BX, BY - 0.05, 0.53), 32, (BX + 0.74, BY - 0.36, 0.6), (BX, BY - 0.02, 0.53), 33)   # big mistake
fix(at(0, 112.44), (BX - 1.1, BY - 0.4, 0.55), (BX, BY + 0.05, 0.4), 30, (BX - 1.0, BY - 0.35, 0.56), (BX, BY + 0.08, 0.42), 30)   # butt into position: from the LEFT
fix(at(0, 114.22), (BX + 0.9, BY - 1.3, 0.95), (BX, BY - 0.05, 0.42), 28, (BX + 0.8, BY - 1.2, 0.92), (BX, BY - 0.03, 0.42), 29)   # shoves up: high, behind the dingo (its legs scramble)
fix(at(0, 116.26), (BX - 0.9, BY - 0.2, 0.42), (BX, BY - 0.05, 0.45), 32, (BX - 0.82, BY - 0.15, 0.44), (BX, BY - 0.03, 0.45), 33)   # squashed on the roof: low left, close
fix(at(0, 117.96), (BX + 0.45, BY + 1.45, 1.05), (BX, BY - 0.2, 0.4), 26, (BX + 0.35, BY + 1.35, 1.0), (BX, BY - 0.25, 0.4), 27)   # "the twerk": from over the burrow, into its face
fol(at(0, 119.42), din, (0.22, -0.92, 0.14), (0.3, -0.8, 0.12), part='head', lens=32)    # 21 wrenches free: its face + stars
fix(at(0, 121.18), (BX + 1.4, BY - 1.9, 0.55), (BX, BY - 1.25, 0.32), 28, (BX + 1.35, BY - 2.1, 0.55), (BX + 0.05, BY - 1.4, 0.3), 28)   # can't get in
fix(at(0, 122.14), (BX + 1.25, WAIT[1] - 1.05, 0.55), (WAIT[0], WAIT[1], 0.18), 28, (BX + 1.1, WAIT[1] - 0.95, 0.48), (WAIT[0], WAIT[1], 0.18), 30)   # lies down outside
fix(123.75, (BX + 0.02, BY + 1.3, HZ + 0.03), (BX, BY + 0.3, HZ - 0.02), 30, (BX + 0.02, BY + 1.12, HZ + 0.02), (BX, BY + 0.3, HZ - 0.02), 34)   # "starve": her face, slow push
fix(at(0, 125.36), (BX + 1.45, BY + 0.2, 0.42), (BX, BY + 0.15, 0.22), 28, (BX + 1.35, BY + 0.15, 0.4), (BX, BY + 0.1, 0.22), 29)   # 22 the food goes in, slow gut
fix(at(0, 128.48), (BX + 1.3, BY + 0.12, 0.38), (BX, BY + 0.05, 0.22), 30, (BX + 1.25, BY + 0.1, 0.36), (BX, BY + 0.0, 0.22), 30)   # two weeks
fix(at(0, 131.26), (BX + 1.6, BY - 0.5, 0.6), (BX, BY + 0.0, 0.2), 26, (BX + 1.7, BY - 0.7, 0.66), (BX, BY - 0.1, 0.2), 26)    # days without eating
fix(at(0, 133.20), (BX + 2.2, BY - 4.0, 1.3), (BX + 0.6, BY - 1.4, 0.1), 24, (BX + 2.1, BY - 3.85, 1.15), (BX + 0.7, BY - 1.5, 0.1), 24)   # 23 the dingo outside
fix(at(0, 135.04), (BX + 2.1, BY - 3.55, 0.75), (BX + 2.1, BY - 2.6, 0.0), 30, (BX + 2.1, BY - 3.4, 0.68), (BX + 2.1, BY - 2.6, 0.0), 32)   # the puddle, centred and held
fix(at(0, 137.00), (BX + 1.3, BY + 0.22, 0.42), (BX, BY + 0.17, 0.22), 30, (BX + 1.2, BY + 0.25, 0.4), (BX, BY + 0.2, 0.22), 30)   # x-ray: she barely needs to
fix(at(0, 138.62), (BX + 0.95, BY + 0.32, 0.36), (BX, BY + 0.3, 0.2), 34, (BX + 0.88, BY + 0.3, 0.34), (BX, BY + 0.3, 0.2), 35)   # water from the grass
fix(at(0, 141.62), (BX + 1.15, BY + 0.25, 0.38), (BX, BY + 0.2, 0.2), 32, (BX + 1.2, BY + 0.2, 0.4), (BX, BY + 0.18, 0.2), 31)   # wastes almost none
fix(143.36, (WAIT[0] + 1.95, WAIT[1] - 0.25, 0.4), (WAIT[0], WAIT[1] + 0.25, 0.2), 26, (WAIT[0] + 1.85, WAIT[1] - 0.2, 0.38), (WAIT[0], WAIT[1] + 0.25, 0.2), 27)   # 24 hungry first
fix(at(0, 145.46), (BX + 1.3, WAIT[1] - 1.4, 0.45), (WAIT[0] - 0.4, WAIT[1] - 0.3, 0.2), 26, (BX + 1.1, WAIT[1] - 1.6, 0.42), (BX - 0.8, BY - 2.2, 0.2), 26)   # and leaves
hd_ = fc_of(din, 'rotation_euler', 2).evaluate(F(148.0)); fw = V((math.cos(hd_), math.sin(hd_), 0)); sd_ = V((-math.sin(hd_), math.cos(hd_), 0))
mz = lambda t: (bonept(din, 'head', t, 'tail') + bonept(din, 'jaw', t, 'tail')) / 2           # the muzzle, mouth open
c = mid(din, 147.0); c2 = mid(din, 148.5)
fix(at(0, 146.34), c + fw * 1.6 + sd_ * 2.2 + V((0, 0, 0.55)), c + V((0, 0, 0.1)), 22, c2 + fw * 0.75 + sd_ * 1.05 + V((0, 0, 0.18)), c2 + fw * 0.15, 26)   # out here: the dingo, whole, the camera closing in
c = mz(148.9); fix(at(0, 148.72), c + fw * 0.38 + sd_ * 0.3 + V((0, 0, 0.03)), c, 32, c + fw * 0.3 + sd_ * 0.24 + V((0, 0, 0.02)), c, 34)   # sharp teeth (arrow)
def _claws(t_, k):                                               # long claws (arrow): TRACKS the paw (it starts walking at 150.3) (v5a)
    c = bonept(din, 'fpL', t_, 'tail'); return c + (fw * 0.5 - sd_ * 0.45 + V((0, 0, 0.07))).lerp(fw * 0.44 - sd_ * 0.4 + V((0, 0, 0.06)), k), c + V((0, 0, 0.08)), 30 + 2 * k
SH.append((at(0, 149.54), _claws))
fix(150.15, (BX + 0.6, MO - 0.75, 0.28), (BX, MO, 0.22), 34, (BX + 0.5, MO - 0.8, 0.26), (BX, MO, 0.22), 38)   # "it's a butt"
fix(151.95, hk_l, hk_t, 30, hk_l, hk_t, 30)                                                       # whip back to the opening frame (loop)
# ---- the sky move after "a really good butt" (aadi v5 note 1, 6th time: "too fast and too up"). v6: SLOW and LOW.
# The camera tilts up from her butt only as far as the sun (high in the south sky, far away so it does not move on screen), drifts
# over to the midday spot while the frame holds nothing but sky and sun, holds on the sun for "midday", then tilts gently down onto
# her and the baking ground. Elevation = the lowest one at which the frame is pure sky (+ sun) from BOTH places (ray test).
SKY_A, SKY_B, SKY_C, SKY_D = 5.8, 6.85, 7.05, 7.3              # up 5.8-6.85, travel 6.85-7.05, hold 7.05-7.3, down 7.3-BAKE_T
SKY_LENS = 34; SUN_D = 260.0
def _ang(d): return math.atan2(d.y, d.x), math.atan2(d.z, math.hypot(d.x, d.y))
def _dir(yw, pt): return V((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt)))
def _sky_clear(P, d, lens):
    sc.frame_set(F(6.95)); dg_ = bpy.context.evaluated_depsgraph_get(); q_ = d.to_track_quat('-Z', 'Y')
    hw, hh = 18.0 * 9 / 16 / lens, 18.0 / lens; hits = set()
    for ix in range(13):
        for iy in range(23):
            r_ = (q_ @ V((hw * (ix / 6 - 1), hh * (iy / 11 - 1), -1))).normalized(); st, trav = P.copy(), 0.0
            for _i in range(6):
                h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg_, st, r_, distance=400 - trav)
                if not h_: break
                if ob_.hide_render or ob_.name.startswith(('big_sun', 'sun_ray', 'cloud')) or (ob_.name.startswith('sun') and (p_ - P).length > 60):
                    trav += (p_ - st).length + 0.01; st = p_ + r_ * 0.01; continue
                hits.add(ob_.name); break
    return hits
def _skymove():
    ib = max(j for j in range(len(SH)) if SH[j][0] < SKY_A)
    P0, T0_, L0 = SH[ib][1](SKY_A, sm1((SKY_A - SH[ib][0]) / max(0.2, SKY_A - SH[ib][0])))
    P0u = P0 + V((0, 0, 0.12)); P1 = BAKE_L
    yb, pb = _ang(BAKE_T0 - BAKE_L)                               # the sun sits straight above where the baking shot looks
    best = None                                                   # lowest clear elevation over a few sun bearings (a gum crown hangs over the midday spot)
    for dy in (0, 12, -12, 24, -24, 36, -36, 48, -48):
        for el in [math.radians(e_) for e_ in range(34, 61, 3)]:
            if best is not None and el >= best[0]: break
            d = _dir(yb + math.radians(dy), el); h0 = _sky_clear(P0u, d, SKY_LENS)
            h1 = _sky_clear(P1, d, SKY_LENS) if not h0 else h0
            if not h0 and not h1: best = (el, yb + math.radians(dy)); print('SKY clear: bearing %+d deg, elevation %.0f deg' % (dy, math.degrees(el)), flush=True); break
    if best is None: best = (math.radians(70), yb); print('SKY: no clear elevation, using 70', flush=True)
    SD = _dir(best[1], best[0]); C = (P0u + P1) / 2 + SD * SUN_D
    sunb.location = C; rays.location = C; k_ = SUN_D / 24.0; sunb.scale = (2.6 * k_,) * 3; rays.scale = (k_,) * 3
    rays.rotation_euler = SD.to_track_quat('Z', 'Y').to_euler()
    rays.keyframe_insert('rotation_euler', frame=F(6.6)); rays.rotation_euler.rotate_axis('Z', 0.9); rays.keyframe_insert('rotation_euler', frame=F(10.0))
    y0, p0 = _ang(T0_ - P0); ys, ps = _ang(SD)
    ys = y0 + ((ys - y0 + math.pi) % (2 * math.pi) - math.pi); yb_ = ys + ((yb - ys + math.pi) % (2 * math.pi) - math.pi)
    print('SKY MOVE: up %.0f deg (pitch %.0f -> %.0f), down %.0f deg, sun elevation %.0f' % (math.degrees(ps - p0), math.degrees(p0), math.degrees(ps),
          math.degrees(ps - pb), math.degrees(best[0])), flush=True)
    def pose(t_, k):
        if t_ < SKY_B:
            w = sm2((t_ - SKY_A) / (SKY_B - SKY_A)); P = P0.lerp(P0u, w); d = _dir(y0 + (ys - y0) * w, p0 + (ps - p0) * w); ln = L0 + (SKY_LENS - L0) * w
        elif t_ < SKY_C:
            w = sm2((t_ - SKY_B) / (SKY_C - SKY_B)); P = P0u.lerp(P1, w); d = SD; ln = SKY_LENS
        elif t_ < SKY_D:
            P = P1; d = SD; ln = SKY_LENS
        else:
            w = sm2((t_ - SKY_D) / (BAKE_T - SKY_D)); P = P1; d = _dir(ys + (yb_ - ys) * w, ps + (pb - ps) * w); ln = SKY_LENS + (24 - SKY_LENS) * w
        return P, P + d * 3.0, ln
    SH.append((SKY_A, pose))
def sm2(x): x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
_skymove()
SH.sort(key=lambda s_: s_[0])
ENDS = [s_[0] for s_ in SH[1:]] + [DUR + 1.0]
def pose_at(i, t):
    t0_, fn = SH[i]; t1_ = ENDS[i]; return fn(t, sm1((t - t0_) / max(0.2, t1_ - t0_)))
def cam_at(t):
    i = max(j for j in range(len(SH)) if SH[j][0] <= t + 1e-6)
    loc, tg, ln = pose_at(i, t)
    for j, sgn in ((i + 1, 1), (i, -1)):                         # glide into the next shot / out of the last one
        if j <= 0 or j >= len(SH): continue
        b = SH[j][0]
        if j in CUTS or b == SKYMOVE or SH[j - 1][0] == SKYMOVE: continue
        g = min(0.45, 0.4 * (ENDS[j - 1] - SH[j - 1][0]), 0.4 * (ENDS[j] - b))
        if b - g < t < b + g:
            w = sm2((t - (b - g)) / (2 * g)); la, ta, na = pose_at(j - 1, t); lb, tb, nb = pose_at(j, t)
            d = (la - lb).length; loc = la.lerp(lb, w) + V((0, 0, 1)) * 0.03 * d * math.sin(math.pi * w); tg = ta.lerp(tb, w); ln = na + (nb - na) * w
            break
    if loc.z < 0.0: loc.y = min(loc.y, FY - 0.4)               # underground shots stay in front of the cut face
    return loc, tg, ln
CUT_T = (2.58, 4.52, 56.64, 72.36, 93.40, 95.10, 98.08, 101.56, 143.36, 150.15)   # 56.64: the dingo enters on a cut; the rest: glides that passed through her body / the mound / the dingo (v5 scan) and the v5a bite shots
CUTS = set([j for j in range(1, len(SH)) if any(abs(SH[j][0] - c_) < 1e-3 for c_ in CUT_T)])
assert len(CUTS) == len(CUT_T), ('cut times not on shot starts', sorted(SH[j][0] for j in CUTS))
for j in range(1, len(SH)):
    b = SH[j][0]
    if b == SKYMOVE or SH[j - 1][0] == SKYMOVE: continue
    sc.frame_set(F(b)); dg_ = bpy.context.evaluated_depsgraph_get(); la = pose_at(j - 1, b)[0]; lb = pose_at(j, b)[0]; dv = lb - la
    if dv.length < 0.05: continue
    st, trav = la.copy(), 0.0
    for _i in range(8):
        h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg_, st, dv.normalized(), distance=dv.length - trav)
        if not h_: break
        if ob_.hide_render or 'glass' in ob_.name or ob_.name.startswith(('seam', 'streak', 'speed')): trav += (p_ - st).length + 0.01; st = p_ + dv.normalized() * 0.01; continue
        CUTS.add(j); break
print('CAMERA cuts instead of glides at: %s' % ', '.join('%.2f' % SH[j][0] for j in sorted(CUTS)), flush=True)
CUT_FR = set(F(SH[j][0]) for j in CUTS)
prev_e = None
for f in range(1, NF + 1):
    t = (f - 1) / FPS; loc, tg, ln = cam_at(t)
    q = (tg - loc).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev_e) if prev_e is not None else q.to_euler('XYZ'); prev_e = e
    cam.location = loc; cam.rotation_euler = e; cd.lens = ln
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ---- auto-framing (aadi v4 note 17: "the biggest mistake: animals going out of frame, some part of the body alone visible")
# every visible animal that is partly in frame gets the WHOLE body in frame: the camera dollies straight back along its view
# axis (smoothed over time) until both bodies fit with a margin. Close-ups that are meant to be tight are listed in FIT_SKIP.
FIT_SKIP = [(0.0, 1.0), (2.7, 4.6), (5.6, 8.75), (42.5, 44.35), (123.6, 125.3), (0.0, 1e9)]   # last entry: autofit OFF (v5)   # sky tilts: a dolly back along an UP view sinks the camera underground
FIT_M = 0.06
def _fit_needed(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); need = 0.0
    mw_c = cam.matrix_world; fwd = (mw_c.to_quaternion() @ V((0, 0, -1)))
    for ob in (wb, db):
        if ob.hide_render: continue
        e = ob.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
        pts = [mw @ me.vertices[i].co for i in range(0, len(me.vertices), 7)]; e.to_mesh_clear()
        pr = [world_to_camera_view(sc, cam, p_) for p_ in pts]
        inside = sum(1 for q in pr if q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1)
        if inside == 0 or inside == len(pr): continue
        fr_ = [q for q in pr if q.z > 0.05]
        if fr_ and max(max(q.y for q in fr_) - min(q.y for q in fr_), max(q.x for q in fr_) - min(q.x for q in fr_)) < 0.12: continue   # tiny in the distance: leave it
        for q in pr:
            if q.z <= 0.05: need = max(need, 0.25 - q.z); continue
            for o_ in (abs(q.x - 0.5), abs(q.y - 0.5)):
                if o_ > 0.5 - FIT_M: need = max(need, q.z * (o_ / (0.5 - FIT_M) - 1.0))
    return min(1.5, need)
_step = 6 if 'quick' in argv else 3
_need = {}
for f in range(1, NF + 1, _step):
    t = (f - 1) / FPS
    _need[f] = 0.0 if any(a_ <= t <= b_ for a_, b_ in FIT_SKIP) else _fit_needed(f)
_raw = [0.0] * (NF + 2)
for f in range(1, NF + 1):
    f0 = 1 + ((f - 1) // _step) * _step; f1 = min(f0 + _step, max(_need)); u = (f - f0) / _step
    _raw[f] = _need[f0] * (1 - u) + _need.get(f1, _need[f0]) * u
_mx = [max(_raw[max(1, f - 15):min(NF, f + 15) + 1]) for f in range(NF + 2)]
DOLLY = [sum(_mx[max(1, f - 10):min(NF, f + 10) + 1]) / len(_mx[max(1, f - 10):min(NF, f + 10) + 1]) for f in range(NF + 2)]
for f in range(1, NF + 1):
    if DOLLY[f] < 1e-3: continue
    sc.frame_set(f); fwd = cam.matrix_world.to_quaternion() @ V((0, 0, -1)); cam.location = cam.location - fwd * DOLLY[f]
    cam.keyframe_insert('location', frame=f)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
_cam_at0 = cam_at
def cam_at(t):
    loc, tg, ln = _cam_at0(t); d_ = DOLLY[min(NF, max(1, int(round(t * FPS)) + 1))]
    return (loc - (tg - loc).normalized() * d_ if d_ > 1e-3 else loc), tg, ln
print('AUTOFIT frames dollied: %d (max %.2f m)' % (sum(1 for x in DOLLY if x > 1e-3), max(DOLLY)), flush=True)
# ---- occluder lift: a mound, bush or tree right in front of the lens (or the lens inside it) raises the camera until it is clear
OCC = ('bmound', 'mound.', 'bush', 'tree_bush', 'gum', 'rock')
def _occ_hit(dg, q_, o_):
    for sx, sy in ((0, 0), (-0.3, -0.4), (0.3, -0.4), (0, -0.25), (-0.3, 0.3), (0.3, 0.3)):
        d_ = (q_ @ V((sx * 0.6, sy * 0.9, -1))).normalized(); st = o_.copy(); trav = 0.0
        for _i in range(6):
            h_, p_, n_, i_, ob_, m_ = sc.ray_cast(dg, st, d_, distance=1.0 - trav)
            if not h_: break
            if ob_.hide_render or ob_.name.startswith(('wombat', 'dingo', 'mound_glass', 'glass')): trav += (p_ - st).length + 0.01; st = p_ + d_ * 0.01; continue
            if ob_.name == 'mound' or ob_.name.startswith(OCC): return True
            break
    return False
_lift = {}
for f in range(1, NF + 1, _step):
    t = (f - 1) / FPS; up_ = 0.0
    if not any(a_ <= t <= b_ for a_, b_ in FIT_SKIP[:5]):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); q_ = cam.matrix_world.to_quaternion(); o_ = cam.matrix_world.translation.copy()
        while up_ < 0.5 and _occ_hit(dg, q_, o_ + V((0, 0, up_))):
            up_ += 0.1
    _lift[f] = up_
_rl = [0.0] * (NF + 2)
for f in range(1, NF + 1):
    f0 = 1 + ((f - 1) // _step) * _step; _rl[f] = max(_lift.get(f0, 0.0), _lift.get(f0 + _step, 0.0))
_ml = [max(_rl[max(1, f - 12):min(NF, f + 12) + 1]) for f in range(NF + 2)]
LIFT = [sum(_ml[max(1, f - 8):min(NF, f + 8) + 1]) / len(_ml[max(1, f - 8):min(NF, f + 8) + 1]) for f in range(NF + 2)]
for f in range(1, NF + 1):
    if LIFT[f] < 1e-3: continue
    sc.frame_set(f); cam.location = cam.location + V((0, 0, LIFT[f])); cam.keyframe_insert('location', frame=f)
    tg_ = _cam_at0((f - 1) / FPS)[1]; q_ = (tg_ - cam.location).to_track_quat('-Z', 'Y')   # keep aiming at the subject from up there
    cam.rotation_euler = q_.to_euler('XYZ', cam.rotation_euler); cam.keyframe_insert('rotation_euler', frame=f)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
_cam_at1 = cam_at
def cam_at(t):
    loc, tg, ln = _cam_at1(t); l_ = LIFT[min(NF, max(1, int(round(t * FPS)) + 1))]
    return loc + V((0, 0, l_)), tg, ln
print('OCCLUDER LIFT frames: %d (max %.2f m)' % (sum(1 for x in LIFT if x > 1e-3), max(LIFT)), flush=True)
ADS = [sc.world.node_tree.animation_data] + [mm.node_tree.animation_data for mm in bpy.data.materials if mm.node_tree]
ADS += [l.animation_data for l in bpy.data.lights] + [ob.animation_data for ob in bpy.data.objects if ob.type == 'LIGHT']
for ad in ADS:                                                   # time of day holds, then switches (hidden by the sky tilt / time-lapse); the sunset blends
    if ad and ad.action:
        for fc in ad.action.fcurves:
            lin = not fc.data_path.startswith('hide')
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if lin and TOD_SMOOTH[0] <= kp.co[0] <= TOD_SMOOTH[1] else 'CONSTANT'

# nothing blocks the action: clear grass between the camera and what it films (sampled along the whole camera path)
CAMS = {}
for f in range(1, NF + 1, 12 if 'quick' in argv else 6):
    l_, tg_, _ln = cam_at((f - 1) / FPS)
    CAMS[f] = (f, l_, l_ + (tg_ - l_) * 0.8, None)
def clear_sightlines(cams, r=0.3, upto=1.0):
    segs = [(V((l.x, l.y)), V((l.x, l.y)).lerp(V((t.x, t.y)), upto)) for (_f, l, t, _ln) in cams.values()]
    for o in [o for o in bpy.data.objects if (o.name.startswith('tallgrass') or o.name.startswith('tussock')) and o.type == 'MESH']:
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; kill = []
        for fa in bm.faces:
            c_ = mw @ fa.calc_center_median(); p = V((c_.x, c_.y))
            for a_, b_ in segs:
                d = b_ - a_; u = max(0.0, min(1.0, (p - a_).dot(d) / max(d.length_squared, 1e-9)))
                if (a_ + d * u - p).length < r: kill.append(fa); break
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
clear_sightlines(CAMS)
RUNP = {}
for rig in (wom, din):
    for k_, t_ in enumerate([59.8 + 0.1 * j for j in range(150)]):
        p_ = trk(rig, t_, 'mid')[0]; RUNP[(rig.name, k_)] = (0, p_ + V((0, 0, 0.001)), p_, None)
clear_sightlines(RUNP, r=0.4)
# whole props between the camera and its subject go too (aadi: nothing may block the action): bushes, trees, tufts, logs, rocks
_segs = [(V((l.x, l.y)), V((t.x, t.y))) for (_f, l, t, _ln) in CAMS.values()]
def _alive(o):
    try: o.name; return True
    except ReferenceError: return False
print('BUSH parts alive %d/%d' % (sum(map(_alive, bush_objs)), len(bush_objs)), flush=True)
_keep = set(o for o in bush_objs if _alive(o))
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o not in _keep and o.name.split('.')[0] in ('bush', 'tuft', 'tussock', 'shrub', 'log', 'bark', 'rock', 'leaf', 'tree', 'root') and not o.name.startswith('tuft')]:
    bb_ = [o.matrix_world @ V(c_) for c_ in o.bound_box]; cxy = sum((V((b.x, b.y)) for b in bb_), V((0, 0))) / 8
    rad = max((V((b.x, b.y)) - cxy).length for b in bb_)
    if rad > 3.0: continue
    for a_, b_ in _segs:
        d = b_ - a_; u = max(0.0, min(1.0, (cxy - a_).dot(d) / max(d.length_squared, 1e-9)))
        if (a_ + d * u - cxy).length < 0.12 + rad * 0.8: bpy.data.objects.remove(o); break
key_outlines(sorted(set(range(1, NF + 1, 15 if 'quick' in argv else 6)) | set(f_ + d_ for f_ in CUT_FR for d_ in (-2, -1, 0, 1) if 1 <= f_ + d_ <= NF)), px=3.0)
SOIL = [o for o in bpy.data.objects if o.type == 'MESH' and 'ink' in o.modifiers and min((o.matrix_world @ V(c_)).z for c_ in o.bound_box) < -3.0]
for o in SOIL:                                                   # outdoors the cut-face block's top edge must not draw a seam line
    fc = o.animation_data.action.fcurves.find('modifiers["ink"].thickness') if o.animation_data and o.animation_data.action else None
    if not fc: continue
    for kp in fc.keyframe_points:
        t = (kp.co[0] - 1) / FPS
        if t < IN0 or t > IN1: kp.co[1] = 0.0
print('CAMERA + INK %.0f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------------------------------------------------------- post data
def px(p, t):
    sc.frame_set(F(t)); v = world_to_camera_view(sc, cam, V(p)); return [round(v.x * 1080), round((1 - v.y) * 1920)]
def trk(fn, t0, t1, step=0.1):
    out = []; t = t0
    while t <= t1 + 1e-6: out.append([round(t, 2)] + px(fn(t), t)); t += step
    return out
def wpt(t, dz=0.25): c = mid(wom, t); return (c.x, c.y, c.z + dz)
def dpt(t, dz=0.3): c = mid(din, t); return (c.x, c.y, c.z + dz)
def whead(t, dz=0.12): c = bonept(wom, 'head', t); return (c.x, c.y, c.z + dz)
def dhead(t, dz=0.14): c = bonept(din, 'head', t); return (c.x, c.y, c.z + dz)
def lab(kind, t, dur, fn, **kw):
    d = dict(kind=kind, t=t, dur=dur, xy=px(fn(t), t), track=trk(fn, t, t + dur)); d.update(kw); return d
LABELS = []
for txt, t, fn in (('the burrow', 22.2, lambda t: (1.2, YC, -0.1)), ('the backwards pouch', 37.18, wpt), ('the midnight snack', 51.34, whead),
                   ('the escape plan', 74.12, lambda t: (BX, MO, 0.75)), ('the butt gate', 88.74, lambda t: (BX, MO, 0.6)),
                   ('the iron butt', 103.6, lambda t: (BX, MO, 0.6)), ('the twerk', 117.96, lambda t: (BX, BY, 0.85))):
    LABELS.append(lab('sign', t, 1.5, fn, text=txt))
MOUTHW = lambda t: (BX, MO - 0.05, 0.22)
LABELS += [lab('big1', 3.4, 1.1, lambda t: wpt(t, 0.45)),                                                        # "one thing"
           lab('sparkle', 5.2, 0.9, lambda t: (BX + 0.08, MO - 0.58, 0.3)),                                     # really good butt
           lab('heat', 8.5, 2.1, lambda t: (MID[0] + 1.1, MID[1] + 0.8, 0.0)),
           lab('thermo', 8.9, 1.6, lambda t: (MID[0] - 0.55, MID[1], 0.6), text='45°C', col='red'),
           lab('nosweat', 10.6, 1.3, lambda t: whead(t, 0.16)),
           lab('danger', 13.3, 1.0, lambda t: whead(t, 0.1)),
           lab('sign', 16.0, 1.6, lambda t: whead(t, 0.12), text='claws'),
           lab('measure', 18.8, 1.4, lambda t: (0.75, FY, 0.0), xy2=px((0.75, FY, -0.45), 18.8)),
           lab('thermo', 19.2, 2.0, lambda t: (-0.3, FY, 0.35), text='45°C', col='red'),
           lab('thermo', 20.0, 2.0, lambda t: (1.0, FY, -0.35), text='20°C', col='blue'),
           lab('arrowsign', 23.9, 1.4, lambda t: wpt(t, 0.05), dir=-1, text='dirt'),
           lab('danger', 29.9, 1.2, lambda t: wpt(t, -0.05)),
           lab('arrowsign', 32.4, 2.0, lambda t: (lambda q_: (q_.x, q_.y, q_.z))((sc.frame_set(F(t)), lipr.matrix_world.translation.copy())[1]), dir=-1, text='opens'),
           lab('tick', 35.9, 1.2, lambda t: jpt(t, 0.12)),                                                # the joey is fine
           lab('nograss', 41.0, 1.6, lambda t: whead(t, 0.2)),
           lab('bubble', 39.8, 0.9, lambda t: wpt(t, 0.0), text='GRRMBL'),
           lab('clock', 47.15, 1.75, lambda t: whead(t, 0.25), text='8 hrs'),
           lab('ff', 47.1, 1.75, lambda t: wpt(t, 0.35), text='x8'),
           lab('pin', 52.9, 4.0, lambda t: (DOORX - 0.4, YC, 0.25), text='home'),
           lab('sign', 53.9, 0.9, lambda t: wpt(t, 0.25), text='20 m'),
           lab('sign', 55.0, 0.9, lambda t: wpt(t, 0.25), text='100 m'),
           lab('sign', 56.0, 1.0, lambda t: wpt(t, 0.25), text='300 m'),
           lab('danger', 58.7, 1.1, lambda t: dhead(t, 0.15)),
           lab('sign', 60.4, 1.6, lambda t: dpt(t, 0.35), text='60 km/h', col='red'),
           lab('sign', 62.3, 1.3, lambda t: wpt(t, 0.4), text='40 km/h'),
           lab('arrowsign', 104.0, 1.6, lambda t: (BX, MO - 0.02, 0.3), dir=1, text='butt'),
           lab('sign', 64.6, 0.9, lambda t: (RX0 + (RX1 - RX0) * (t - RUN0) / (RUN1 - RUN0), RY, 2.2), text='44 km/h')]
for k, (x, y, s, rz) in enumerate(Wd['BURROWS']):
    LABELS.append(lab('pin', 70.3 + 0.2 * k, 3.2 - 0.2 * k, lambda t, x=x, y=y: (x, y - 0.3, 0.9 * s + 0.2), text=''))
LABELS += [lab('noturn', 81.1, 1.4, lambda t: (BX, BY + 0.75, 0.75)),
           lab('measure', 83.6, 1.8, lambda t: (BX - HR, BY + 0.55, HZ), xy2=px((BX + HR, BY + 0.55, HZ), 83.6)),
           lab('bubble', 87.55, 0.8, MOUTHW, text='THUNK!'),
           lab('arrowsign', 90.4, 1.05, lambda t: (BX, MO - 0.1, 0.35), dir=0, text='only target'),
           lab('circle', 101.9, 1.3, lambda t: (BX, MO - 0.03, 0.13)),
           lab('arrowsign', 107.8, 1.4, lambda t: (BX, MO + 0.1, 0.52), dir=0, text='gap'),
           lab('danger', 111.4, 0.7, lambda t: whead(t, 0.1)),
           lab('bubble', 114.35, 0.45, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 115.0, 0.45, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 115.65, 0.6, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 118.2, 0.6, lambda t: (BX, BY - 0.2, 0.55), text='BONK!'),
           lab('bubble', 122.6, 1.0, lambda t: dhead(t, 0.08), text='...'),
           lab('clock', 122.75, 1.0, lambda t: dpt(t, 0.25), text='waiting'),
           dict(kind='bar', text='2 weeks', fill=(128.5, 131.2), t=128.3, dur=4.4, xy=[540, 420]),
           lab('nodrink', 135.0, 1.6, lambda t: (BX + 2.1, BY - 2.6, 0.3)),
           lab('tick', 141.9, 1.0, lambda t: wpt(t, 0.2)),
           lab('growl', 143.8, 1.5, lambda t: dpt(t, -0.05)),
           lab('bubble', 144.2, 0.9, lambda t: dpt(t, 0.1), text='GRRMBL'),
           lab('sign', 147.45, 0.75, lambda t: dpt(t, 0.5), text='best weapon'),
           lab('arrowsign', 148.75, 0.75, lambda t: mz(t), dir=0, text='teeth'),
           lab('cross', 149.2, 0.32, lambda t: mz(t)),
           lab('arrowsign', 149.58, 0.72, lambda t: bonept(din, 'fpL', t, 'tail'), dir=0, text='claws'),
           lab('cross', 149.95, 0.2, lambda t: bonept(din, 'fpL', t, 'tail')),
           lab('sparkle', 150.65, 0.85, lambda t: (BX + 0.08, MO - 0.02, 0.3))]
LABELS += [dict(kind='sign', text='>> day %d' % d_, t=t, dur=1.1, xy=[300, 260]) for d_, t in ((2, 126.4), (3, 129.0), (4, 131.4))]
json.dump(dict(fps=FPS, nf=NF, labels=LABELS, board=[1], overlap=BAD, whip=[[151.95, DUR]]), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)
# ---- 60 fps (v6): the final renders every frame AND the half-frame between (frame_set(f, subframe=0.5)). Anything that JUMPS between
# two neighbouring frames (camera cuts, her/its JUMP re-placements, clods / speed streaks / stalks looping back) must not be
# interpolated through on the half-frame (that is a 1-frame glide through her body): those keys become CONSTANT.
import array
def _snap_jumps():
    n_fc = n_kp = 0
    for act in bpy.data.actions:
        for fc in act.fcurves:
            if fc.data_path.startswith('hide'): continue
            kps = fc.keyframe_points; n = len(kps)
            if n < 3: continue
            co = array.array('f', [0.0]) * (2 * n); kps.foreach_get('co', co)
            fr = co[0::2]; va = co[1::2]; hit = False
            for i in range(n - 1):
                if fr[i + 1] - fr[i] > 1.01: continue
                d = abs(va[i + 1] - va[i])
                if d < 1e-4: continue
                dp = abs(va[i] - va[i - 1]) if i > 0 and fr[i] - fr[i - 1] < 1.01 else 0.0
                dn = abs(va[i + 2] - va[i + 1]) if i + 2 < n and fr[i + 2] - fr[i + 1] < 1.01 else 0.0
                if d > 4.0 * max(dp, dn) and d > 0.01:
                    kps[i].interpolation = 'CONSTANT'; n_kp += 1; hit = True
            n_fc += hit
    print('60FPS: %d keys snapped (CONSTANT) on %d curves' % (n_kp, n_fc), flush=True)
_snap_jumps()
# (v6a) ink width of things that grow from nothing is capped: see patch_v6a.py (run it on the built blend)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend')); print('FILM BUILT %.0f s' % (time.time() - T0), flush=True)
