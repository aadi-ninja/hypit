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
for p in (LOOK, SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))): sys.path.insert(0, p)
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
IN0, IN1 = 15.4, 43.3
Wd = world.build(F=F, outside=[(0.0, IN0), (IN1, DUR + 1)], sink_at=IN0); W = Wd['W']; G = W['ground']; YC, FY = Wd['YC'], Wd['FY']
BX, BY, HZ, HR, MOUTH = Wd['BX'], Wd['BY'], Wd['HZ'], Wd['HR'], Wd['MOUTH']; HERO = Wd['HERO']
TUN = S.TUNNEL; R = S.R; ROOMX = 3.2
def pathz(x): return S._path_z(x)
for o in bpy.data.objects:
    if o.name.startswith('turf_lid'): common.vis(o, 1, False); common.vis(o, F(IN0), True); common.vis(o, F(IN1), False)

# time of day: midday -> (sky tilt at 42.9-43.75) night -> waiting days time-lapse -> day for the ending (= the hook: seamless loop)
TODK = [('day', 0.0), ('day', 43.3), ('night', 43.35), ('night', 125.3), ('dawn', 126.2), ('day', 127.4), ('dusk', 128.6), ('night', 129.8),
        ('dawn', 131.0), ('day', 132.4)]
for st, t in TODK:
    S.set_time(st, frame=F(t), W=W)
    if st == 'day': sky.set_state('outback', frame=F(t))

# ---------------------------------------------------------------------------------------------------------------- cast
wom = chars.wombat('wombat', palette=world.WP); din = chars.dingo('dingo')
look.pass2(bodies=('wombat_body', 'dingo_body'))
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
OUTP = (BX, BY - MOUTH - 1.0, 0.0)           # stepped out onto the apron
DEEP = (BX, BY + 0.9, 0.0)                   # ran in head first, deep in the tunnel
RUMP = (BX, BY - MOUTH + 0.02, 0.22)         # bite target: the rump plate
BITE = (BX, BY - 1.28, 0.0); SNIFF = (BX, BY - 1.42, 0.0); OVER = (BX, BY - 0.98, 0.0); WAIT = (BX + 0.15, BY - 1.85, 0.0)
MID = (-3.3, YC - 0.1, 0.0)                  # midday, out in the open near her digging spot
DOORX = -0.45
GRAZE = (-2.4, YC + 0.5, 0.0)
WANDER = [(-3.7, YC + 0.55, 0.0), (-5.7, YC + 0.85, 0.0), (-7.8, YC + 0.95, 0.0)]
BUSH = (-4.75, YC + 2.55); DHIDE = (-4.71, YC + 2.57, 0.0)        # body in the bush, face just out on her side
trees.build('bush', loc=(BUSH[0], BUSH[1], 0.0), radius=0.5, leaf='#7d8f62', seed=21)
bush_objs = [o for o in bpy.data.objects if o.parent and o.parent.name.startswith('bush') and (o.matrix_world.translation.xy - V(BUSH)).length < 0.9]

# ---------------------------------------------------------------------------------------------------------------- her moves
WOM = [('JUMP', 0.0, 0, dict(pos=INFACE, head=-H)),                                                   # hook: her face in the hole
       ('idle_breathe', 0.0, 0.3, {}),
       ('walk', 0.3, 1.6, dict(path=[OUTP])),                                                          # steps out onto the apron
       ('idle_breathe', 1.6, 4.7, {}),
       ('twerk', 4.7, 5.7, dict(hz=3.0)),                                                              # "a really good butt": jiggle
       ('idle_breathe', 5.7, 6.6, {}),
       ('JUMP', 6.6, 0, dict(pos=MID, head=0.0)),                                                      # (sky tilt) midday in the open
       ('idle_breathe', 6.6, 10.4, {}),
       ('idle_breathe', 10.4, 12.0, dict(pitch_add=dict(jaw=16, head=-6))),                             # panting: can't sweat it out
       ('idle_breathe', 12.0, 14.3, dict(pitch_add=dict(jaw=8))),                                       # heat-struck wobble (roll added below)
       ('trot', 14.3, 15.4, dict(path=[(DOORX - 0.55, YC, 0.0), (DOORX, YC, 0.0)])),                  # to her digging spot
       ('dig_forward', 15.4, 19.5, dict(path=[(0.3, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.5)),                 # down through the turf: claws first
       ('dig_forward', 19.5, 24.0, dict(path=[(1.1, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.25)),
       ('dig_forward', 24.0, 38.9, dict(path=[(ROOMX + 0.05, YC, 0.0)], hz=1.5, stroke=2.4, tilt=0.03)),       # to the chamber
       ('idle_breathe', 38.9, 42.9, dict(pitch_add=dict(head=10, neck=6))),                             # starving: head hangs
       ('turn_in_place', 42.9, 43.6, dict(angle=math.pi)),                                              # (sky tilt) turns in the chamber
       ('JUMP', 43.7, 0, dict(pos=(0.25, YC, 0.0), head=math.pi)),                                     # night: on the ramp, climbing out
       ('walk', 43.75, 46.3, dict(path=[(DOORX - 0.2, YC, 0.0), (-1.3, YC + 0.55, 0.0), GRAZE], follow_slope=True)),            # leaves the burrow she just dug
       ('bite_grass', 46.3, 52.7, {}),                                                                  # 8 hours a night, down to the roots
       ('trot', 52.7, 53.6, dict(path=[WANDER[0]])), ('bite_grass', 53.6, 54.3, {}),                   # eats her way farther from home
       ('trot', 54.3, 55.2, dict(path=[WANDER[1]])), ('bite_grass', 55.2, 55.8, {}),
       ('trot', 55.8, 56.7, dict(path=[WANDER[2]])), ('bite_grass', 56.7, 59.85, {}),
       ('JUMP', 62.1, 0, dict(pos=(-6.2, YC + 0.4, 0.0), head=math.pi)),                               # her own sprint (the camera was on the dingo)
       ('gallop', 62.15, 65.6, dict(path=[(-13.0, YC + 0.4, 0.0)], flow=True)),                         # 40 km/h, the sprinter passes her
       ('JUMP', 65.62, 0, dict(pos=(-13.0, YC + 0.4, 0.0), head=math.pi)),
       ('gallop', 65.65, 67.6, dict(path=[(-15.6, YC + 0.4, 0.0)], flow=True)),                         # still not fast enough: it closes in
       ('JUMP', 67.65, 0, dict(pos=(-8.8, YC - 0.55, 0.0), head=math.pi)),                              # the wide shot: runs for the nearest door
       ('gallop', 67.7, 72.0, dict(path=[(-12.2, YC - 0.45, 0.0), (BX, BY - 1.7, 0.0)], flow=True)),
       ('trot', 72.0, 73.4, dict(path=[(BX, BY - 0.9, 0.0), DEEP])),                                    # head first into the mossy hole
       ('idle_breathe', 73.4, 80.2, {}),                                                                # "you'd think she's safe"
       ('turn_in_place', 80.2, 80.8, dict(angle=0.3)), ('turn_in_place', 80.8, 81.6, dict(angle=-0.6)),  # tries to turn: no room
       ('turn_in_place', 81.6, 82.3, dict(angle=0.3)),
       ('idle_breathe', 82.3, 86.0, {}),
       ('walk', 86.0, 87.6, dict(path=[PLUG], backward=True)),                                          # stops, backs up, plugs it with her butt
       ('brace', 87.6, 112.4, {}),
       ('twerk', 112.4, 114.1, dict(hz=1.6)),                                                           # gets her butt into position
       ('shove_up', 114.2, 114.6, dict(rise=0.07, snap=0.3)), ('brace', 114.6, 114.85, {}),              # shove, shove, shove...
       ('shove_up', 114.85, 115.25, dict(rise=0.07, snap=0.3)), ('brace', 115.25, 115.5, {}),
       ('shove_up', 115.5, 117.8, dict(rise=0.06, snap=0.12)),                                         # ...and holds its head against the roof
       ('twerk', 117.8, 119.3, dict(hz=2.8)),                                                           # "that's the twerk": hits it again
       ('brace', 119.3, 150.5, {}),
       ('twerk', 150.5, 151.4, dict(hz=3.0)),                                                           # "it's a butt"
       ('brace', 151.4, DUR + 0.1, {})]
run(wom, WOM)
show(wom, [(0.0, 59.85), (62.1, DUR + 1)])

DIN = [('JUMP', 56.5, 0, dict(pos=DHIDE, head=math.pi + 0.25)),
       ('crouch_lash', 56.5, 58.3, dict(crouch=0.12)),                                                  # hiding in the bush
       ('poke_head', 58.3, 59.75, dict(target=WANDER[2], lower=0.08)),                                  # leans out: spots her
       ('gallop', 59.8, 62.0, dict(path=[(-6.2, YC + 2.2, 0.0), (-10.8, YC + 2.2, 0.0)], flow=True)),   # 60 km/h, alone in frame
       ('JUMP', 65.5, 0, dict(pos=(-9.6, YC + 0.68, 0.0), head=math.pi)),
       ('gallop', 65.55, 67.6, dict(path=[(-13.5, YC + 0.68, 0.0)], flow=True)),                         # closing in
       ('JUMP', 67.65, 0, dict(pos=(-6.2, YC - 0.5, 0.0), head=math.pi)),
       ('gallop', 67.7, 72.6, dict(path=[(-10.0, YC - 0.3, 0.0), (BX + 0.55, BY - 2.45, 0.0)], flow=True)),
       ('trot', 72.6, 74.0, dict(path=[(BX + 0.05, BY - 1.55, 0.0)])),                                  # skids up to the door
       ('idle_breathe', 74.0, 77.5, {}),
       ('walk', 77.5, 78.3, dict(path=[(BX, BY - 1.05, 0.0)])),                                         # follows her through that door
       ('poke_head', 78.3, 82.6, dict(target=(BX, BY + 0.3, 0.3))),
       ('walk', 82.6, 84.0, dict(path=[(BX + 0.35, BY - 1.95, 0.0)], backward=True)),         # backs off: the door is clear for the plug
       ('idle_breathe', 84.0, 89.6, {}),
       ('walk', 89.6, 91.0, dict(path=[BITE])),
       ('bite', 91.0, 101.6, dict(target=RUMP, hz=0.75, jaw=46)),                                      # mouth wide open: bites, teeth skid off
       ('bite', 101.6, 103.3, dict(target=(BX, BY - MOUTH, 0.12), hz=1.2, jaw=30, lower=0.06)),         # goes for the tail: nothing to grab
       ('idle_breathe', 103.3, 106.6, {}),
       ('walk', 106.6, 107.6, dict(path=[OVER])),
       ('poke_head', 107.6, 114.2, dict(target=(BX, BY + 0.1, 0.52), pitch_add=dict(neck=-20, head=-10))),   # head in over her back
       ('poke_head', 114.2, 115.5, dict(target=(BX, BY + 0.1, 0.52), lower=-0.05, pitch_add=dict(neck=-30, head=-22))),
       ('poke_head', 115.5, 119.4, dict(target=(BX, BY + 0.1, 0.52), lower=-0.05, pitch_add=dict(neck=-30, head=-22))),   # bonked and pinned against the roof
       ('wrench', 119.4, 121.2, dict(target=RUMP, pitch_add=dict(neck=10))),
       ('walk', 121.2, 122.6, dict(path=[WAIT], backward=True)),
       ('lie_down', 122.6, 145.4, dict(target=(BX, BY - 0.5, 0.0))),                                   # waits for her to starve
       ('walk', 145.4, 147.3, dict(path=[(BX - 1.25, BY - 2.35, 0.0)], pitch_add=dict(head=14, neck=8))),   # hungry first: leaves, head down
       ('idle_breathe', 147.3, 150.3, dict(pitch_add={'jaw': 42, 'neck': -6})),                      # stops, snarls: sharp teeth, long claws
       ('walk', 150.3, DUR + 0.1, dict(path=[(BX - 3.6, BY - 3.0, 0.0)]))]
run(din, DIN)
show(din, [(56.5, 62.05), (65.5, 151.3)])
for rig, ms in ((wom, [('happy', 0), ('calm', 6.6), ('sleepy', 10.4), ('scared', 12.0), ('determined', 14.3), ('happy', 31.7), ('sleepy', 38.9),
                       ('calm', 43.7), ('happy', 46.3), ('calm', 52.7), ('happy', 56.7), ('scared', 62.1), ('happy', 73.5), ('scared', 77.6),
                       ('determined', 85.8), ('happy', 103.6), ('determined', 111.4), ('happy', 118.0), ('sleepy', 121.3), ('calm', 133.2),
                       ('happy', 143.7)]),
                (din, [('determined', 56.5), ('happy', 74.0), ('determined', 77.5), ('happy', 105.2), ('scared', 114.3), ('sleepy', 119.6),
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
add_wave(wom, 'rotation_euler', 0, 12.0, 14.3, lambda t: math.radians(13) * env(t, 12.0, 14.3, 0.4) * math.sin(2 * math.pi * 1.4 * (t - 12.0)))
add_wave(wom, 'location', 1, 12.0, 14.3, lambda t: 0.035 * env(t, 12.0, 14.3, 0.4) * math.sin(2 * math.pi * 1.4 * (t - 12.0) - 0.6))
# the head bonks: every shove slams the dingo's head up into the roof (pitch kick), then the twerk knocks it side to side
for t_ in (114.3, 114.95, 115.6):
    add_wave(din, 'pose.bones["head"].rotation_euler', 0, t_, t_ + 0.35, lambda t, a=t_: -math.radians(22) * math.sin(math.pi * min(1.0, (t - a) / 0.35)), step=1)
add_wave(din, 'pose.bones["head"].rotation_euler', 2, 117.8, 119.3, lambda t: math.radians(24) * env(t, 117.8, 119.3, 0.2) * math.sin(2 * math.pi * 2.8 * (t - 117.8)))
add_wave(din, 'pose.bones["neck"].rotation_euler', 2, 117.8, 119.3, lambda t: math.radians(9) * env(t, 117.8, 119.3, 0.2) * math.sin(2 * math.pi * 2.8 * (t - 117.8)))
# cartoon squash: the pinned head flattens against the roof, then springs back as it wrenches free
pbh = din.pose.bones['head']
for t_, s_ in ((114.25, (1, 1, 1)), (114.45, (1.12, 1.0, 0.72)), (114.8, (1.04, 1, 0.92)), (115.1, (1.14, 1.0, 0.68)), (115.45, (1.05, 1, 0.9)),
               (115.75, (1.18, 1.0, 0.62)), (117.7, (1.18, 1.0, 0.62)), (119.5, (1.1, 1, 0.8)), (119.75, (0.92, 1, 1.12)), (120.0, (1, 1, 1))):
    pbh.scale = s_; pbh.keyframe_insert('scale', frame=F(t_))
# her belly growls (starving): a fast small swell of the chest
add_wave(wom, 'pose.bones["chest"].rotation_euler', 0, 40.0, 42.4, lambda t: math.radians(4) * math.sin(2 * math.pi * 7 * t) * env(t, 40.0, 42.4, 0.2))
# the hungry dingo's belly growls too
add_wave(din, 'pose.bones["chest"].rotation_euler', 0, 143.7, 145.3, lambda t: math.radians(5) * math.sin(2 * math.pi * 7 * t) * env(t, 143.7, 145.3, 0.2))
print('ANIMATED %.0f s' % (time.time() - T0), flush=True)

for x0_, x1_ in ((-22.0, -1.0), (0.9, 9.0)):                    # outdoors: covers the cut block's top strip (not over her door)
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

# ---- her body x-ray windows (Zack D): hook baby, pouch, cartilage plate, gut, water
XR_HOOK = [(1.55, 2.75)]; XR_POUCH = [(25.8, 37.1)]; XR_PLATE = [(95.2, 101.5)]; XR_GUT = [(125.4, 133.2)]; XR_WATER = [(137.0, 143.3)]
XR = XR_HOOK + XR_POUCH + XR_PLATE + XR_GUT + XR_WATER
wglass = glass_copy(wb, glass_mat('xr_glass'), 'wombat_glass')
# hidden parts, bone-parented to her hips/chest (armature space from the body bounds)
PK = common.toon('newborn_skin', '#f2a1a0', emit=True)
bean = common.prim('uv_sphere', 'joey_bean', (0, 0, 0), (0.028 / WS, 0.016 / WS, 0.017 / WS), PK, segments=24, ring_count=12, rot=(0, math.radians(-15), 0))
bean_head = common.prim('uv_sphere', 'joey_bean_head', (0, 0, 0), (0.014 / WS, 0.013 / WS, 0.013 / WS), PK, segments=20, ring_count=10)
for o_ in (bean, bean_head): common.outline(o_, 0.0012)
bone_attach(bean, wom, 'hips', V((bx0 + 0.42 * LX, 0, bz0 + HZB * 0.62))); bone_attach(bean_head, wom, 'hips', V((bx0 + 0.42 * LX + 0.022 / WS, 0, bz0 + HZB * 0.62 + 0.004 / WS)))
lipr = common.prim('torus', 'pouch_open', (0, 0, 0), (1, 1, 1), common.toon('pouch_rim', '#ff9a3c', emit=True), rot=(0, math.radians(90), 0),
                   major_radius=0.03 / WS, minor_radius=0.006 / WS, major_segments=24, minor_segments=8)
sac = common.prim('uv_sphere', 'pouch_sac', (0, 0, 0), (0.06 / WS, 0.045 / WS, 0.034 / WS), glass_mat('xr_sac', col=(1.0, 0.6, 0.25), rim=3.2, tint=(1, 0.93, 0.85)), segments=24, ring_count=12)
bone_attach(lipr, wom, 'hips', V((bx0 + 0.36 * LX, 0, bz0 + HZB * 0.6))); bone_attach(sac, wom, 'hips', V((bx0 + 0.43 * LX, 0, bz0 + HZB * 0.62)))
vis_wins([bean, bean_head, sac, lipr], XR_HOOK + XR_POUCH, pre=0.05)
plate = common.prim('uv_sphere', 'xray_plate', (0, 0, 0), (0.05 * LX, by_ * 0.72, HZB * 0.62), common.toon('xr_plate', '#f08a3c', emit=True), segments=24, ring_count=12)
bone_attach(plate, wom, 'hips', V((bx0 + 0.1 * LX, 0, bz0 + HZB * 1.15))); vis_wins([plate], XR_PLATE, pre=0.05)
# the gut: mouth -> stomach -> a long coiled intestine -> out at the rump; a food crumb travels it for "two weeks"
def poly_curve(name, pts, r, mat):
    cv = bpy.data.curves.new(name, 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = r; cv.bevel_resolution = 3
    sp = cv.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, p_ in enumerate(pts): sp.points[k].co = (*p_, 1)
    o = bpy.data.objects.new(name, cv); sc.collection.objects.link(o); cv.materials.append(mat); return o
GP = [(bx1 - 0.02 * LX, 0, bz0 + HZB * 1.05), (bx1 - 0.2 * LX, 0, bz0 + HZB * 1.0), (bx0 + 0.66 * LX, 0, bz0 + HZB * 0.8)]
for k in range(56):
    u = k / 55; GP.append((bx0 + LX * (0.62 - 0.44 * u), by_ * 0.5 * math.sin(u * math.pi * 7), bz0 + HZB * (0.75 + 0.22 * math.cos(u * math.pi * 4))))
GP += [(bx0 + 0.1 * LX, 0, bz0 + HZB * 0.9), (bx0 + 0.01 * LX, 0, bz0 + HZB * 0.95)]
gut = poly_curve('xray_gut', GP, HZB * 0.09, common.toon('xr_gut', '#58c94a', emit=True)); bone_attach(gut, wom, 'hips', V((0, 0, 0)))
stom = common.prim('uv_sphere', 'xray_stomach', (0, 0, 0), (0.12 * LX, by_ * 0.42, HZB * 0.36), common.toon('xr_stomach', '#7fd35a', emit=True), segments=24, ring_count=12)
bone_attach(stom, wom, 'hips', V((bx0 + 0.66 * LX, 0, bz0 + HZB * 0.82)))
crumb = common.prim('uv_sphere', 'food_crumb', (0, 0, 0), (0.016, 0.016, 0.016), common.toon('crumb', '#ffe14a', emit=True), segments=16, ring_count=8)
common.outline(crumb, 0.002)
fp = crumb.constraints.new('FOLLOW_PATH'); fp.target = gut; fp.use_fixed_location = True
for t_, u_ in ((125.6, 0.0), (126.6, 0.12), (128.5, 0.3), (131.0, 1.0)):
    fp.offset_factor = u_; fp.keyframe_insert('offset_factor', frame=F(t_))
vis_wins([gut, stom, crumb], XR_GUT)
# water: grass in her stomach, blue drops spread out from it into her body, almost none wasted
grass_bits = []
for k in range(7):
    g_ = common.prim('cylinder', 'xr_grassbit', (0, 0, 0), (0.0035, 0.0035, 0.03), common.toon('xr_grass', '#3f9a2e', emit=True), rot=(0.4 * k, 1.1 * k, 0), vertices=6)
    bone_attach(g_, wom, 'hips', V((bx0 + LX * (0.6 + 0.012 * (k % 4)), by_ * 0.12 * math.sin(k * 2), bz0 + HZB * (0.8 + 0.05 * math.cos(k))))); grass_bits.append(g_)
drops = []
for k in range(10):
    d_ = common.prim('uv_sphere', 'xr_drop', (0, 0, 0), (0.014, 0.014, 0.019), common.toon('xr_drop', '#3fa8ff', emit=True), segments=12, ring_count=8)
    a_ = 2 * math.pi * k / 10; st_ = V((bx0 + 0.66 * LX, 0, bz0 + HZB * 0.82)); en_ = st_ + V((0.3 * LX * math.cos(a_), by_ * 0.6 * math.sin(a_), HZB * 0.4 * math.sin(a_ * 2)))
    bone_attach(d_, wom, 'hips', st_)
    for t_, p_ in ((138.6, st_), (139.0 + 0.1 * k, st_), (140.6 + 0.1 * k, en_)): d_.location = p_; d_.keyframe_insert('location', frame=F(t_))
    drops.append(d_)
vis_wins([stom] + grass_bits, XR_WATER); vis_wins(drops, [(138.6, 143.3)])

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
    disc = common.prim('cylinder', 'swirl_disc', (0, side * 1.05, 0), (2.3, 0.08, 2.3), SPW, rot=(math.radians(90), 0, 0), vertices=24)
    pts = [(2.05 * (k / 60) * math.cos(k / 60 * 6 * math.pi), side * 1.16, 2.05 * (k / 60) * math.sin(k / 60 * 6 * math.pi)) for k in range(61)]
    spi = poly_curve('swirl', pts, 0.13, SPK)
    for o_ in (disc, spi):
        o_.parent = e; o_.matrix_parent_inverse = Matrix.Identity(4)
    for t_, a_ in ((12.0, 0.0), (14.4, side * 14.0)):
        spi.rotation_euler = (0, a_, 0); spi.keyframe_insert('rotation_euler', index=1, frame=F(t_))
    for fc in spi.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    swirls += [disc, spi]
vis_wins(swirls, [(12.1, 14.3)])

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
TW = common.toon('fang', '#fbf7ee', emit=True); CLW = common.toon('claw', '#2a2220')
jb = din.data.bones['jaw']; hb = din.data.bones['head']
jt = jb.tail_local; jh = jb.head_local
fangs = []
for sd in (-1, 1):
    up = common.prim('cone', 'fang_up', (0, 0, 0), (0.0055, 0.0055, 0.016), TW, rot=(math.pi, 0, 0), vertices=8)
    bone_attach(up, din, 'head', V((jt.x - 0.012, sd * 0.016, jh.z + 0.004)))
    lo = common.prim('cone', 'fang_lo', (0, 0, 0), (0.005, 0.005, 0.013), TW, vertices=8)
    bone_attach(lo, din, 'jaw', V((jt.x - 0.016, sd * 0.014, jt.z + 0.006)))
    fangs += [up, lo]
for o_ in fangs: common.outline(o_, 0.0012)
vis_wins(fangs, [(90.4, 103.4), (147.3, 150.4)])
for o_ in fangs:                                                  # ending snarl: cartoon-big fangs so they read
    s0_ = o_.scale.copy()
    for t_, k_ in ((147.2, 1.0), (147.35, 3.6), (150.4, 3.6), (150.5, 1.0)): o_.scale = s0_ * k_; o_.keyframe_insert('scale', frame=F(t_))
claws = []
for sd in ('L', 'R'):
    b_ = din.data.bones['fp' + sd]; tip = b_.tail_local
    for k in (-1, 0, 1):
        c_ = common.prim('cone', 'dclaw', (0, 0, 0), (0.007, 0.007, 0.026), CLW, rot=(0, math.radians(115), 0), vertices=8)
        bone_attach(c_, din, 'fp' + sd, V((tip.x + 0.006, tip.y + k * 0.012, tip.z - 0.004))); common.outline(c_, 0.001); claws.append(c_)
vis_wins(claws, [(56.5, 62.05), (65.5, 151.3)])
for o_ in claws:                                                  # ending: long claws that read on a phone
    s0_ = o_.scale.copy()
    for t_, k_ in ((147.2, 1.0), (147.35, 1.8), (150.4, 1.8), (150.5, 1.0)): o_.scale = s0_ * k_; o_.keyframe_insert('scale', frame=F(t_))

# ---- the midday sun (huge, rays turning) and the baking ground (cracks spreading around her)
SUNC = V((MID[0] + 2.0, YC + 22.0, 15.0))
sunb = common.prim('uv_sphere', 'big_sun', SUNC, (2.6, 2.6, 2.6), common.toon('big_sun', '#ffd84a', emit=True), segments=32, ring_count=16)
common.outline(sunb, 0.08); rays = bpy.data.objects.new('sun_rays', None); sc.collection.objects.link(rays); rays.location = SUNC
camdir = (SUNC - V((MID[0] + 0.6, MID[1] - 2.2, 0.5))).normalized(); rays.rotation_euler = camdir.to_track_quat('Z', 'Y').to_euler()
ray_objs = []
for k in range(12):
    a_ = 2 * math.pi * k / 12
    r_ = common.prim('cone', 'sun_ray', (6.4 * math.cos(a_), 6.4 * math.sin(a_), 0), (0.85, 0.85, 1.7), common.toon('sun_ray', '#ffb432', emit=True),
                     rot=(0, H, a_), vertices=3)
    r_.parent = rays; common.outline(r_, 0.06); ray_objs.append(r_)
rays.keyframe_insert('rotation_euler', frame=F(6.6)); rays.rotation_euler.rotate_axis('Z', 0.9); rays.keyframe_insert('rotation_euler', frame=F(10.0))
vis_wins([sunb] + ray_objs, [(6.0, 12.0)])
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
spoil = common.prim('uv_sphere', 'spoil_heap', (DOORX - 0.55, YC + 0.05, -0.02), (0.36, 0.3, 0.14), bpy.data.materials.get('spoil') or common.toon('spoil2', '#d3865a'), segments=32, ring_count=12)
common.disp(spoil, 0.02, 0.1); common.outline(spoil, 0.003)
for t_, s_ in ((15.4, 0.15), (24.0, 0.7), (38.9, 1.0)):
    spoil.scale = (0.36 * s_, 0.3 * s_, 0.14 * s_); spoil.keyframe_insert('scale', frame=F(t_))
common.vis(spoil, 1, False); common.vis(spoil, F(15.4), True)
# clods: big, many, flung back between her hind legs in arcs (aadi: "debris is not shown thrown")
CLOD = common.toon('clod', '#b8673f'); clods = []
for i in range(40):
    c_ = common.prim('ico_sphere', 'clod', (0, 0, -5), (0.016 + 0.007 * (i % 3),) * 3, CLOD, subdivisions=1); common.outline(c_, 0.003); clods.append(c_)
locf = [fc_of(wom, 'location', k) for k in range(3)]; rotf = fc_of(wom, 'rotation_euler', 2)
for f in range(F(15.5), F(38.9)):
    t = (f - 1) / FPS; P = V([c.evaluate(f) for c in locf]); hd = rotf.evaluate(f); Rm = Euler((0, 0, hd)).to_matrix()
    for i, c_ in enumerate(clods):
        ph = (t * 2.9 + i / len(clods)) % 1.0                        # dig ref (aadi's video): dirt flies low, back and out to the sides past
        side = (0.05 + 0.2 * ph) * (1 if i % 2 else -1) * (0.6 + 0.4 * math.sin(i * 1.7))   # the shoulders in a 30-45 deg fan, lands in ~0.3 s
        loc = P + Rm @ V((0.3 - 0.85 * ph, side, 0.05 + 0.2 * math.sin(math.pi * ph) - 0.05 * ph))
        c_.location = loc; c_.rotation_euler = (t * 7 + i, t * 5, i)
        c_.keyframe_insert('location', frame=f); c_.keyframe_insert('rotation_euler', frame=f)
vis_wins(clods, [(15.5, 38.9)])
# a jelly bean pops up next to the x-ray baby ("the size of a jelly bean")
jbean = common.prim('uv_sphere', 'jellybean', (0, 0, 0), (0.026, 0.015, 0.015), common.toon('jellybean', '#ff4f7b', emit=True), segments=24, ring_count=12, rot=(0, 0, 0.4))
common.outline(jbean, 0.002); jbean.constraints.new('COPY_LOCATION').target = wom
jbean.constraints[0].use_offset = False
jb_off = bpy.data.objects.new('jb_off', None); sc.collection.objects.link(jb_off)
jbean.constraints.remove(jbean.constraints[0]); bone_attach(jbean, wom, 'hips', V((bx0 + 0.42 * LX, 0, bz1 + 0.06 / WS)))
for t_, s_ in ((27.3, 0.0), (27.55, 2.4), (27.7, 2.0)):
    jbean.scale = V((0.026, 0.015, 0.015)) * s_ / WS; jbean.keyframe_insert('scale', frame=F(t_))
vis_wins([jbean], [(27.3, 29.6)])

# ---- grass she actually eats: tufts that shrink to the roots while she nibbles (night grazing + the wander)
TG = common.toon('tuft', '#a7c45a'); TGd = common.toon('tuft_d', '#86a845')
def tuft(x, y, t0, t1, hide=None):
    objs = []
    for j in range(11):
        a_ = j * 2.4; o_ = common.prim('cone', 'tuft', (x + 0.04 * math.cos(a_), y + 0.04 * math.sin(a_), 0.0), (0.014, 0.014, 0.12 + 0.03 * (j % 3)),
                                       TG if j % 2 else TGd, rot=(0.3 * math.cos(a_ * 1.3), 0.3 * math.sin(a_ * 1.3), 0), vertices=5)
        o_.scale.z = 0.12 + 0.03 * (j % 3); o_.keyframe_insert('scale', index=2, frame=F(t0)); o_.scale.z = 0.012; o_.keyframe_insert('scale', index=2, frame=F(t1))
        objs.append(o_)
    if hide: vis_wins(objs, [hide])
    return objs
def mouth_at(rig, t):
    sc.frame_set(F(t)); pb = rig.pose.bones['jaw']; return rig.matrix_world @ pb.tail
m_ = mouth_at(wom, 47.0); tufts = tuft(m_.x, m_.y, 47.0, 51.0, (43.4, 52.9))
for (wx, wy, _z), (a, b) in zip(WANDER, ((53.6, 54.3), (55.2, 55.8), (56.7, 59.6))):
    m_ = mouth_at(wom, a + 0.2); tufts += tuft(m_.x, m_.y, a, b, (43.4, b + 0.3))
for o_ in tufts: o_.location.z = G(o_.location.x, o_.location.y) + 0.02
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
RUN0, RUN1 = 63.9, 65.7; RX0, RX1 = -6.4, -17.2; RY = YC + 1.05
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
puff_trail(rig_pos(din, 0.4), 59.9, 62.0); puff_trail(rig_pos(wom, 0.3), 62.2, 67.6, size=0.07)
puff_trail(rig_pos(din, 0.4), 65.6, 67.6); puff_trail(lambda t: V((RX0 + (RX1 - RX0) * (t - RUN0) / (RUN1 - RUN0) + 0.2, RY, 0)), RUN0 + 0.1, RUN1 - 0.1, every=0.07, size=0.12)
# cartoon stretch while sprinting (squash-stretch along the run)
for rig, wins in ((din, [(59.8, 62.0), (65.55, 67.6)]), (wom, [(62.15, 67.6)])):
    s0 = rig.scale[0]
    for a, b in wins:
        for t_, k in ((a - 0.05, 1.0), (a + 0.15, 1.13), (b - 0.15, 1.13), (b + 0.05, 1.0)):
            rig.scale = (s0 * k, s0, s0 / k ** 0.5); rig.keyframe_insert('scale', frame=F(t_))
# the bush rustles while the dingo hides in it, then bursts as it runs out
for o_ in bush_objs:
    r0 = o_.rotation_euler.copy()
    for fr in range(F(56.5), F(60.2), 2):
        t = (fr - 1) / FPS; k_ = 0.04 if t < 59.7 else 0.12 * max(0.0, 1 - (t - 59.7) / 0.5)
        o_.rotation_euler = (r0.x + k_ * math.sin(t * 23), r0.y + k_ * math.cos(t * 19), r0.z); o_.keyframe_insert('rotation_euler', frame=fr)
# a waterhole she can't go to (the dingo is in the way)
pond = common.prim('cylinder', 'waterhole', (BX + 2.1, BY - 2.6, 0.003), (0.55, 0.4, 0.006), common.toon('water', '#58b6e8', emit=True), vertices=32)
common.outline(pond, 0.003); vis_wins([pond], [(132.9, 137.0)])

# ---- the hero mound turns to glass when the action is inside it (Zack D see-through, only for hidden parts)
MXR = [(77.3, 88.4), (106.6, 121.3), (125.3, 133.3), (136.9, 143.4)]
mglass = glass_copy(HERO['hump'], glass_mat('xr_mound', col=(0.55, 0.85, 0.6), rim=1.8, tint=(0.9, 1.0, 0.92)), 'mound_glass')
swap([HERO['hump']] + HERO['dress'], mglass, MXR)
print('PROPS %.0f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------------------------------------------------------- no merging
def bvh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return t
BAD = []
for f in range(F(56.5), F(151.3), 2):
    sc.frame_set(f)
    if wb.hide_render or db.hide_render: continue
    n = len(bvh(wb).overlap(bvh(db)))
    if n: BAD.append((f, n))
print('OVERLAP frames:', len(BAD), BAD, flush=True)
if 'check' in argv: sys.exit(0)

# ---------------------------------------------------------------------------------------------------------------- camera
cd = bpy.data.cameras.new('cam'); cd.clip_start = 0.02; cd.clip_end = 400; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
def bonept(rig, bone, t, end='mid'):
    sc.frame_set(F(t)); pb = rig.pose.bones[bone]
    p = pb.head if end == 'head' else pb.tail if end == 'tail' else (pb.head + pb.tail) / 2
    return rig.matrix_world @ p
def mid(rig, t): return (bonept(rig, 'hips', t, 'head') + bonept(rig, 'chest', t, 'tail')) / 2
K = []                                                           # (t, loc, target, lens)
def ab(t, loc, tgt, lens=28): K.append((t, V(loc), V(tgt), lens))
def rl(t, rig, off, toff=(0, 0, 0), lens=28, at=None):
    c = mid(rig, t if at is None else at); K.append((t, c + V(off), c + V(toff), lens))
def face(t, rig, off, lens=34, dz=0.0):
    c = bonept(rig, 'head', t); K.append((t, c + V(off), c + V((0, 0, dz)), lens))
MO = BY - MOUTH
# 1 hook: push in on her face in the hole, follow her out, swing to her back for the baby, "one thing", then her butt
ab(0.0, (BX + 0.08, MO - 2.35, 0.34), (BX, MO + 0.02, 0.2), 30)
ab(1.25, (BX + 0.12, MO - 2.05, 0.22), (BX, MO - 1.35, 0.2), 38)        # pushed in on her face as she steps out
ab(2.25, (BX + 1.1, MO - 1.25, 0.38), (BX, MO - 0.85, 0.14), 30)          # round to her side-back: the baby in the pouch (x-ray)
ab(3.5, (BX + 1.3, MO - 1.25, 0.42), (BX, MO - 0.95, 0.2), 28)           # "one thing"
ab(4.55, (BX + 0.5, MO - 0.15, 0.34), (BX, MO - 0.56, 0.18), 30)           # "a really good butt": tight on her rump
ab(5.9, (BX + 0.45, MO - 0.16, 0.32), (BX, MO - 0.56, 0.18), 34)
ab(6.25, (BX + 0.45, MO - 0.16, 0.45), (BX + 0.4, MO + 3.0, 6.0), 26)       # tilt up to the sky (cut to midday inside the tilt)
c = V(MID)
ab(6.65, (c.x + 0.6, c.y - 2.2, 0.5), SUNC, 22)                           # 2 the midday sun, huge, rays turning
ab(7.7, (c.x + 0.6, c.y - 2.25, 0.55), SUNC + V((0, 0, -6)), 22)
ab(8.6, (c.x + 1.0, c.y - 2.3, 1.05), (c.x + 0.05, c.y, 0.0), 24)         # tilt down: the ground baking, cracks spread round her
ab(9.7, (c.x + 1.25, c.y - 1.7, 0.45), (c.x + 0.05, c.y, 0.08), 26)
face(10.5, wom, (0.75, -0.55, 0.05), 34)                                  # 3 can't sweat it out: her panting face
face(11.6, wom, (0.68, -0.48, 0.04), 38)
rl(12.3, wom, (1.1, -1.15, 0.22), (0, 0, 0.05), 28)                       # losing her balance
face(13.4, wom, (0.62, -0.5, 0.05), 36)                                   # swirly eyes, "could kill her"
rl(14.35, wom, (0.65, -1.5, 0.3), (0.3, 0, 0.0), 28)                      # 4 off to dig
ab(15.4, (DOORX + 0.25, FY - 1.15, 0.05), (DOORX + 0.3, YC, -0.12), 30)   # into the cutaway: claws ripping the turf
for t in (16.4, 17.4):
    c = bonept(wom, 'head', t); ab(t, (c.x + 0.12, FY - 0.95, c.z + 0.03), (c.x + 0.08, YC, c.z - 0.06), 34)   # claws through clay and roots
c = bonept(wom, 'head', 18.2); ab(18.2, (c.x + 0.1, FY - 1.05, c.z + 0.05), (c.x + 0.05, YC, c.z - 0.06), 32)
ab(19.2, (0.75, FY - 3.4, 0.35), (0.75, YC, -0.3), 24)                    # 5 pull out: a few metres down, the soil stays cool
ab(21.4, (0.85, FY - 3.3, 0.25), (0.85, YC, -0.32), 24)
ab(22.3, (1.45, FY - 4.1, 0.2), (1.45, YC, -0.42), 23)                    # "that's the burrow"
c = mid(wom, 23.6); ab(23.6, (c.x - 0.45, FY - 1.05, c.z + 0.08), (c.x - 0.35, YC, c.z - 0.04), 30)   # 6 dirt flies backwards
c = mid(wom, 25.0); ab(25.0, (c.x - 0.55, FY - 0.95, c.z + 0.04), (c.x - 0.4, YC, c.z - 0.04), 30)
c = mid(wom, 25.9); ab(25.9, (c.x - 1.05, YC - 0.02, c.z + 0.06), (c.x, YC, c.z - 0.02), 30)        # "she's not alone": the butt view, from inside the tunnel
c = mid(wom, 26.9); ab(26.9, (c.x - 0.75, FY - 0.7, c.z - 0.02), (c.x - 0.25, YC, c.z - 0.06), 36)  # x-ray: the jelly-bean baby in her pouch
c = mid(wom, 29.8); ab(29.8, (c.x - 0.8, FY - 0.85, c.z + 0.02), (c.x - 0.35, YC, c.z - 0.06), 32)  # right in the line of fire
c = mid(wom, 31.8); ab(31.8, (c.x - 0.2, FY - 1.0, c.z), (c.x - 0.25, YC, c.z - 0.05), 32)          # her pouch opens backwards
c = mid(wom, 34.4); ab(34.4, (c.x - 0.35, FY - 0.85, c.z), (c.x - 0.3, YC, c.z - 0.06), 36)
c = mid(wom, 36.0); ab(36.0, (c.x - 0.25, FY - 0.95, c.z), (c.x - 0.3, YC, c.z - 0.06), 34)
c = mid(wom, 37.3); ab(37.3, (c.x + 0.1, FY - 1.55, c.z + 0.08), (c.x, YC, c.z - 0.02), 28)       # "the backwards pouch"
c = mid(wom, 39.3); ab(39.3, (c.x + 0.15, FY - 1.4, c.z + 0.1), (c.x, YC, c.z), 28)              # 7 starving in the chamber
c = mid(wom, 41.1); ab(41.1, (c.x + 0.1, FY - 0.95, c.z + 0.04), (c.x, YC, c.z - 0.02), 34)       # no grass underground
ab(42.85, (c.x + 0.1, FY - 0.95, c.z + 0.15), (c.x, YC + 3.0, c.z + 6.0), 26)                     # sky tilt: the sun goes down
ab(43.75, (DOORX - 1.9, YC - 1.35, 0.9), (DOORX - 1.5, YC + 2.0, 4.0), 24)
ab(44.4, (DOORX - 1.2, YC - 0.95, 0.35), (DOORX + 0.0, YC, 0.02), 28)   # 8 she comes out of the burrow she just dug
rl(45.6, wom, (-0.6, -1.1, 0.25), (0, 0, 0.02), 28)
face(46.9, wom, (-0.7, -0.6, 0.06), 30, -0.06)                                # 9 nibbling real grass
face(48.5, wom, (-0.6, -0.55, 0.0), 32, -0.08)                        # eight hours a night
face(50.0, wom, (-0.85, -0.75, 0.05), 30, -0.09)                        # right down to the roots
rl(51.4, wom, (-0.8, -1.05, 0.3), (0, 0, 0.0), 28)                       # "the midnight snack"
ab(52.9, (-2.6, YC - 3.2, 3.2), (-3.0, YC + 0.6, 0.0), 22)               # 10 craning up: the trail from her burrow grows behind her
ab(56.2, (-4.6, YC - 3.6, 3.6), (-4.4, YC + 0.8, 0.0), 22)
ab(57.4, (WANDER[2][0] + 1.6, YC - 1.2, 0.35), (WANDER[2][0] + 1.6, YC + 2.4, 0.25), 26)   # 11 far from home... the bush
ab(58.4, (BUSH[0] - 1.9, BUSH[1] - 1.5, 0.42), (BUSH[0] - 0.5, BUSH[1] - 0.2, 0.3), 28)  # the dingo leans out: spots her
for t in [59.8 + 0.3 * k for k in range(8)]:                              # 12 60 km/h: only the dingo, tracked side-on
    c = mid(din, t); ab(t, (c.x - 0.35, c.y - 2.05, 0.35), (c.x - 0.3, c.y, 0.25), 26)
for t in [62.2 + 0.35 * k for k in range(10)]:                            # 13 she sprints at 40; the sprinter blows past her
    c = mid(wom, t); ab(t, (c.x - 0.25, c.y - 2.6, 0.55), (c.x - 0.2, c.y + 0.4, 0.6), 24)
for t in (65.75, 66.5, 67.3):                                             # 14 still not fast enough: in front of her, it closes in behind
    c = mid(wom, t); ab(t, (c.x - 1.35, c.y - 0.55, 0.3), (c.x + 0.6, c.y + 0.1, 0.2), 28)
ab(67.85, (-9.0, YC - 7.0, 5.2), (-12.0, YC + 3.0, 0.0), 22)             # 15 wide and high: several burrows across her land
ab(70.3, (-10.6, YC - 6.4, 4.8), (-13.0, YC + 3.6, 0.0), 22)
ab(72.4, (BX - 1.3, BY - 3.6, 1.0), (BX, BY - 0.9, 0.25), 26)            # she runs for the nearest one
ab(73.6, (BX - 1.0, BY - 3.2, 0.75), (BX, BY - 0.8, 0.25), 28)           # "the escape plan"
ab(75.9, (BX + 1.5, BY - 2.0, 0.75), (BX, BY + 0.2, 0.25), 28)           # "you'd think she's safe" (mound goes glass: she's inside)
ab(77.6, (BX + 1.7, BY - 1.4, 0.6), (BX, BY - 0.2, 0.28), 26)            # until it follows her through that door
ab(80.2, (BX + 1.15, BY + 0.55, 0.85), (BX, BY + 0.75, 0.22), 30)        # 16 inside: she can't turn and fight (from above-side)
ab(82.8, (BX + 0.0, BY + 0.2, 1.3), (BX, BY + 0.75, 0.15), 30)           # 17 exactly as wide as her body (from above)
ab(85.9, (BX + 1.5, BY - 1.2, 0.5), (BX, BY - 0.1, 0.25), 28)            # stops, backs up, plugs it with her butt
ab(87.6, (BX - 0.8, MO - 1.25, 0.36), (BX, MO, 0.24), 30)
ab(88.8, (BX - 0.7, MO - 1.6, 0.4), (BX, MO, 0.24), 28)               # "the butt gate"
ab(90.4, (BX + 1.3, MO - 1.1, 0.42), (BX, MO - 0.5, 0.25), 28)           # 18 the only thing it can reach
ab(93.4, (BX + 1.3, MO - 0.7, 0.62), (BX, MO - 0.3, 0.26), 28)          # the bite: mouth wide open
ab(95.4, (BX + 0.9, MO - 0.3, 0.36), (BX, MO - 0.05, 0.22), 32)               # x-ray: the cartilage plate
ab(98.3, (BX + 1.0, MO - 0.15, 0.95), (BX, MO - 0.15, 0.22), 30)        # side view: teeth skid off
ab(100.6, (BX + 0.95, MO - 0.15, 0.9), (BX, MO - 0.15, 0.22), 32)
ab(101.8, (BX + 0.45, MO - 0.55, 0.12), (BX, MO, 0.13), 42)              # 19 barely a tail to grab
ab(103.7, (BX + 0.8, MO - 1.5, 0.38), (BX, MO, 0.24), 28)                # "the iron butt"
ab(105.3, (BX + 1.2, MO - 1.3, 0.55), (BX, MO + 0.1, 0.42), 28)          # the only gap left: over her back
ab(109.3, (BX + 1.1, BY - 0.75, 0.62), (BX, BY - 0.25, 0.42), 28)       # 20 its head in over her back (mound glass)
ab(111.5, (BX + 0.95, BY - 0.6, 0.58), (BX, BY - 0.2, 0.45), 30)       # big mistake
ab(114.2, (BX + 0.85, BY - 0.5, 0.55), (BX, BY - 0.18, 0.46), 32)         # shove, BONK, BONK, BONK
ab(116.4, (BX + 0.75, BY - 0.45, 0.55), (BX, BY - 0.15, 0.48), 36)        # locked against the roof
ab(118.0, (BX + 1.15, BY - 0.35, 0.5), (BX, BY + 0.0, 0.4), 30)          # "the twerk"
ab(119.5, (BX + 1.4, BY - 1.9, 0.55), (BX, BY - 1.2, 0.35), 28)          # 21 wrenches free: stars
ab(121.3, (BX + 1.2, BY - 2.9, 0.6), (BX, BY - 1.5, 0.22), 26)
ab(122.2, (BX + 0.02, BY + 1.3, HZ + 0.03), (BX, BY + 0.3, HZ - 0.02), 30)   # 22 from inside the burrow: her sad hungry face
ab(124.6, (BX + 0.02, BY + 1.2, HZ + 0.03), (BX, BY + 0.3, HZ - 0.02), 32)
ab(125.4, (BX + 1.45, BY + 0.15, 0.4), (BX, BY + 0.1, 0.22), 28)         # her body goes glass: a meal's two-week trip through her gut
ab(128.4, (BX + 1.3, BY + 0.15, 0.38), (BX, BY + 0.05, 0.22), 30)
ab(131.3, (BX + 1.6, BY - 0.5, 0.6), (BX, BY + 0.0, 0.2), 26)            # days go by
ab(133.3, (BX + 2.2, BY - 4.0, 1.3), (BX + 0.6, BY - 1.4, 0.1), 24)      # 23 the dingo outside, the water she can't reach
ab(135.6, (BX + 2.0, BY - 3.8, 1.1), (BX + 0.8, BY - 1.6, 0.1), 24)
ab(137.1, (BX + 1.3, BY + 0.2, 0.42), (BX, BY + 0.15, 0.22), 30)         # x-ray: water from the grass in her belly
ab(140.4, (BX + 1.15, BY + 0.25, 0.38), (BX, BY + 0.2, 0.2), 32)
ab(143.6, (BX + 0.9, WAIT[1] - 1.05, 0.3), (WAIT[0], WAIT[1], 0.18), 30)  # 24 the dingo gets hungry first
ab(145.4, (BX + 1.3, WAIT[1] - 1.4, 0.45), (WAIT[0] - 0.4, WAIT[1] - 0.3, 0.2), 26)   # and leaves
hd_ = fc_of(din, 'rotation_euler', 2).evaluate(F(148.0)); fw = V((math.cos(hd_), math.sin(hd_), 0)); sd_ = V((-math.sin(hd_), math.cos(hd_), 0))
mz = lambda t: (bonept(din, 'head', t, 'tail') + bonept(din, 'jaw', t, 'tail')) / 2           # the muzzle, mouth open
c = mz(147.4); ab(147.4, c + fw * 0.32 + sd_ * 0.42, c, 34)                                   # 25 sharp teeth: side-on snarl
c = mz(148.7); ab(148.7, c + fw * 0.24 + sd_ * 0.3, c, 36)
c = bonept(din, 'fpL', 149.4, 'tail'); ab(149.4, c + fw * 0.4 - sd_ * 0.28 + V((0, 0, 0.1)), c + V((0, 0, 0.05)), 40); ab(150.1, c + fw * 0.38 - sd_ * 0.27 + V((0, 0, 0.1)), c + V((0, 0, 0.05)), 40)   # ...long claws
ab(150.4, (BX + 0.6, MO - 0.75, 0.28), (BX, MO, 0.22), 34)                # "it's a butt"
ab(151.45, (BX + 0.5, MO - 0.8, 0.26), (BX, MO, 0.22), 38)
ab(DUR, (BX + 0.08, MO - 2.35, 0.34), (BX, MO + 0.02, 0.2), 30)           # whip back to the hook framing (seamless loop)
for t, loc, tgt, lens in sorted(K, key=lambda k: k[0]):
    cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    cam.keyframe_insert('location', frame=F(t)); cam.keyframe_insert('rotation_euler', frame=F(t)); cd.keyframe_insert('lens', frame=F(t))
for fc in cam.animation_data.action.fcurves:                     # no flips between keys
    if fc.data_path == 'rotation_euler':
        prev = None
        for kp in fc.keyframe_points:
            if prev is not None:
                while kp.co[1] - prev > math.pi: kp.co[1] -= 2 * math.pi
                while kp.co[1] - prev < -math.pi: kp.co[1] += 2 * math.pi
            prev = kp.co[1]
# runs and tracking shots move at constant speed (no ease in/out between tracking keys)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points:
        t = (kp.co[0] - 1) / FPS
        if 59.8 <= t <= 67.4: kp.interpolation = 'LINEAR'
ADS = [sc.world.node_tree.animation_data] + [mm.node_tree.animation_data for mm in bpy.data.materials if mm.node_tree]
ADS += [l.animation_data for l in bpy.data.lights] + [ob.animation_data for ob in bpy.data.objects if ob.type == 'LIGHT']
for ad in ADS:                                                   # time of day holds, then switches (hidden by the sky tilt / time-lapse)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# nothing blocks the action: clear grass between the camera and what it films (sampled along the whole camera path)
CAMS = {}
for f in range(1, NF + 1, 12 if 'quick' in argv else 6):
    sc.frame_set(f); l_ = cam.matrix_world.translation.copy(); d_ = cam.matrix_world.to_3x3() @ V((0, 0, -1))
    CAMS[f] = (f, l_, l_ + d_ * 2.2, None)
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
key_outlines(range(1, NF + 1, 15 if 'quick' in argv else 2), px=3.0)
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
           lab('arrowsign', 32.4, 2.0, lambda t: wpt(t, -0.08), dir=-1, text='opens'),
           lab('tick', 35.9, 1.0, lambda t: wpt(t, 0.1)),
           lab('nograss', 41.0, 1.6, lambda t: whead(t, 0.2)),
           lab('bubble', 39.8, 0.9, lambda t: wpt(t, 0.0), text='GRRMBL'),
           lab('clock', 47.2, 1.8, lambda t: whead(t, 0.25), text='8 hrs'),
           lab('pin', 52.9, 4.0, lambda t: (DOORX - 0.4, YC, 0.25), text='home'),
           lab('sign', 53.9, 0.9, lambda t: wpt(t, 0.25), text='20 m'),
           lab('sign', 55.0, 0.9, lambda t: wpt(t, 0.25), text='100 m'),
           lab('sign', 56.0, 1.0, lambda t: wpt(t, 0.25), text='300 m'),
           lab('danger', 58.7, 1.1, lambda t: dhead(t, 0.15)),
           lab('speed', 59.9, 2.0, lambda t: dpt(t, 0.0)),
           lab('sign', 60.4, 1.6, lambda t: dpt(t, 0.35), text='60 km/h', col='red'),
           lab('speed', 62.3, 3.2, lambda t: wpt(t, 0.0)),
           lab('sign', 62.3, 1.3, lambda t: wpt(t, 0.4), text='40 km/h'),
           lab('sign', 64.6, 0.9, lambda t: (RX0 + (RX1 - RX0) * (t - RUN0) / (RUN1 - RUN0), RY, 2.2), text='44 km/h'),
           lab('speed', 65.8, 1.8, lambda t: wpt(t, 0.0))]
for k, (x, y, s, rz) in enumerate(Wd['BURROWS']):
    LABELS.append(lab('pin', 70.3 + 0.2 * k, 3.2 - 0.2 * k, lambda t, x=x, y=y: (x, y - 0.3, 0.9 * s + 0.2), text=''))
LABELS += [lab('noturn', 81.1, 1.4, lambda t: (BX, BY + 0.75, 0.75)),
           lab('measure', 83.6, 1.8, lambda t: (BX - HR, BY + 0.55, HZ), xy2=px((BX + HR, BY + 0.55, HZ), 83.6)),
           lab('bubble', 87.55, 0.8, MOUTHW, text='THUNK!'),
           lab('arrowsign', 91.0, 1.6, lambda t: (BX, MO - 0.1, 0.35), dir=0, text='only target'),
           lab('bubble', 94.5, 0.8, MOUTHW, text='CHOMP!'),
           lab('skid', 99.0, 2.0, lambda t: (BX + 0.02, MO - 0.04, 0.24)),
           lab('bubble', 100.5, 0.8, MOUTHW, text='SKRRT!'),
           lab('circle', 101.9, 1.3, lambda t: (BX, MO - 0.03, 0.13)),
           lab('arrowsign', 107.8, 1.4, lambda t: (BX, MO + 0.1, 0.52), dir=0, text='gap'),
           lab('danger', 111.4, 0.7, lambda t: whead(t, 0.1)),
           lab('bubble', 114.35, 0.45, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 115.0, 0.45, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 115.65, 0.6, lambda t: (BX, BY - 0.1, 0.6), text='BONK!'),
           lab('bubble', 118.2, 0.6, lambda t: (BX, BY - 0.2, 0.55), text='BONK!'),
           lab('bubble', 122.6, 1.2, lambda t: whead(t, 0.08), text='...'),
           dict(kind='bar', text='2 weeks', fill=(128.5, 131.2), t=128.3, dur=4.4, xy=[540, 420]),
           lab('nodrink', 135.0, 1.6, lambda t: (BX + 2.1, BY - 2.6, 0.3)),
           lab('tick', 141.9, 1.0, lambda t: wpt(t, 0.2)),
           lab('growl', 143.8, 1.5, lambda t: dpt(t, -0.05)),
           lab('bubble', 144.2, 0.9, lambda t: dpt(t, 0.1), text='GRRMBL'),
           lab('sign', 147.5, 1.3, lambda t: mz(t) + V((0, 0, -0.09)), text='teeth', col='red'),
           lab('sign', 149.4, 1.0, lambda t: bonept(din, 'fpL', t, 'tail') + V((0, 0, 0.12)), text='claws', col='red'),
           lab('sparkle', 150.65, 0.85, lambda t: (BX + 0.08, MO - 0.02, 0.3))]
LABELS += [dict(kind='sign', text='>> day %d' % d_, t=t, dur=1.1, xy=[300, 260]) for d_, t in ((2, 126.4), (3, 129.0), (4, 131.4))]
json.dump(dict(fps=FPS, nf=NF, labels=LABELS, board=[1], overlap=BAD, whip=[[151.95, DUR], [0.0, 0.2]]), open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'film.blend')); print('FILM BUILT %.0f s' % (time.time() - T0), flush=True)
