# Prairie dogs vs coyotes, Gate 4 storyboard: one rendered frame per beat on the ONE set, beats locked to the VO word timings.
#   blender -b --factory-startup --python build_story.py -- OUT_DIR       -> OUT_DIR/storyboard.blend + OUT_DIR/shots.json
# Beat b is posed over frames 100b+1..100b+60 and rendered at frame 100b+60 (camera keyed per beat, constant).
# The film camera is ONE continuous glide through these camera keys (see 'glide' in shots.json); the animatic holds each frame.
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'D:/renders/prairie-dogs/gate4'; os.makedirs(OUT, exist_ok=True)
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, motion
from motion import apply, set_rest
from rigbase import set_expression
from lib3 import key_outlines
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import set as SET
FY = SET.FY; NF_ = SET.NURSERY_FLOOR; LF = SET.LISTEN_FLOOR; PI = math.pi
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 6
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35)); sc.collection.objects.link(so)
sky.build('world'); sc['front_y'] = FY
H = SET.build(); print('SET built %.1f s' % (time.time() - T0), flush=True)

# ---------------------------------------------------------------- cast
ADULT2 = ['#bd8c55', '#eed6a8', '#6f4a2c', '#3a2418', '#2e2219']
ADULT3 = ['#d0a26b', '#f3e1bd', '#80583a', '#3a2418', '#2e2219']
CAST = {'mum': chars.prairie_dog('mum')}
for i in range(3): CAST['pup%d' % i] = chars.prairie_dog('pup%d' % i, pup=True)
CAST['aunt'] = chars.prairie_dog('aunt', palette=ADULT2, scale=0.48)
CAST['uncle'] = chars.prairie_dog('uncle', palette=ADULT3, scale=0.52)
for i in range(4): CAST['nb%d' % i] = chars.prairie_dog('nb%d' % i, palette=[ADULT2, ADULT3][i % 2], scale=0.5)
for i in range(2): CAST['young%d' % i] = chars.prairie_dog('young%d' % i, palette=ADULT3, scale=0.46)
CAST['coyote'] = chars.coyote('coyote')
for r in CAST.values(): set_rest(r, (0, 30, 0), 0)

def S(x, y): return (x, y)
SURF = 'surf'
# a cast entry: name: (x, y, ground, head, action, kwargs, expression)   ground = 'surf' (mound-aware surface) or a constant floor z
def pups_nursery(act='sleep', exp='sleepy'):
    return {'pup0': (0.48, FY + 0.12, NF_, 0.4, act, {}, exp), 'pup1': (0.64, FY + 0.12, NF_, -0.3, act, {}, exp), 'pup2': (0.80, FY + 0.12, NF_, 2.6, act, {}, exp)}
HF = SET.HOME_FLOOR
def pups_home(act='idle_breathe', exp='happy'):
    return {'pup0': (0.30, FY + 0.12, HF, 0.5, act, {}, exp), 'pup1': (0.42, FY + 0.13, HF, -0.4, act, {}, exp), 'pup2': (0.54, FY + 0.12, HF, 2.7, act, {}, exp)}
NB = H['neighbour_mounds']
TOP = (0.12, FY + 0.16, 0.25)                 # sentinel spot on the crater rim: constant ground so both hind paws sit level
def on_top(head=0.9, act='stand_sentinel', kw=None, exp='calm'): return (TOP[0], TOP[1], TOP[2], head, act, kw or {}, exp)
COY_DOOR = (-0.50, FY + 0.30, SURF, 0.0, 'poke_head', dict(target=(0.0, FY + 0.1, 0.28)), 'determined')   # side-on (reads as a coyote, not a rabbit): head down into the crater
COY_RING = (-0.36, FY + 0.22, SURF, 0.0, 'poke_head', dict(target=(0.0, FY + 0.1, 0.0)), 'determined')    # no crater yet: muzzle right over the little hole
DEEP = dict(soil='deep', grass='done', crater=1.0); VENT = dict(soil='vent', grass='done', crater=1.0, dome=1.0); FULL = dict(soil='full', grass='done', crater=1.0, dome=1.0)

BEATS = [
 dict(t=0.0, txt='She digs a front door and an oval room under the grass; the pups snuggle inside', st=dict(soil='shallow', grass='tall', ring=True, crater=0),
      cast=dict(mum=(0.50, FY + 0.12, HF, 0.0, 'dig_forward', dict(target=(0.66, FY + 0.12, HF)), 'determined'), **pups_home()),
      cam=((0.35, -2.5, 0.75), (0.25, -0.3, -0.2))),
 dict(t=6.2, txt='But the grass is tall: the coyote creeps right up unseen', st=dict(soil='shallow', grass='tall', ring=True, crater=0),
      cast=dict(mum=(0.56, FY + 0.12, HF, PI, 'idle_breathe', {}, 'calm'), **pups_home('sleep', 'sleepy'),
                coyote=(-1.25, 0.95, SURF, -0.6, 'walk', dict(path=[(-0.95, 0.75, 0)]), 'determined')),
      cam=((-0.15, -3.1, 1.0), (-0.25, 0.2, -0.05))),
 dict(t=12.15, txt='So she bites down every tall stem around the burrow', st=dict(soil='shallow', grass='half', ring=True, crater=0),
      cast=dict(mum=(0.95, 0.1, SURF, 0.0, 'bite_grass', {}, 'determined'), **pups_home('sleep', 'sleepy')),
      cam=((0.75, -2.6, 1.1), (0.7, 0.1, -0.1))),
 dict(t=17.4, txt='The lawn is clear: now she sees the coyote coming from far away', label='LOOKOUT LAWN', anchor=(1.25, 0.9, 0.02),
      st=dict(soil='shallow', grass='done', ring=True, crater=0),
      cast=dict(mum=(0.2, FY + 0.24, SURF, 1.2, 'stand_sentinel', {}, 'calm'), **pups_home('idle_breathe', 'calm'),
                coyote=(-1.7, 2.7, SURF, -0.7, 'walk', dict(path=[(-1.5, 2.55, 0)]), 'determined')),
      cam=((0.6, -2.6, 1.5), (0.6, 0.6, 0.0))),
 dict(t=19.0, txt='But one paw deep is no place to hide: from below the pups, the coyote\'s red eyes slide over the hole; the family shakes', st=dict(soil='shallow', grass='done', ring=True, crater=0),
      cast=dict(mum=(0.56, FY + 0.12, HF, -PI / 2 + 0.3, 'shiver', {}, 'scared'), pup0=(0.20, FY + 0.12, HF, -PI / 2, 'shiver', {}, 'scared'),
                pup1=(0.32, FY + 0.12, HF, -PI / 2 - 0.3, 'shiver', {}, 'scared'), pup2=(0.43, FY + 0.12, HF, -PI / 2 + 0.2, 'shiver', {}, 'scared'), coyote=COY_RING),
      cam=((0.2, FY - 0.5, -1.0), (0.1, FY + 0.15, 0.22)), lens=20, red_eyes=True, shake=True),
 dict(t=22.0, txt='So she digs three meters down, deeper than any coyote can reach', st=dict(DEEP, crater=0, ring=True, straw=False, ruler=True),
      cast=dict(mum=(0.02, FY + 0.12, -1.99, -0.5, 'dig_forward', dict(target=(0.3, FY + 0.12, -2.02)), 'determined')),
      cam=((0.1, -4.2, -0.55), (0.0, -0.5, -1.05))),
 dict(t=29.2, txt='A room at the bottom, lined with dry grass', label='NURSERY', anchor=(0.62, FY, -1.92),
      st=dict(DEEP, crater=0, ring=True, ruler=True),
      cast=dict(mum=(0.30, FY + 0.12, NF_, 0.0, 'idle_breathe', {}, 'happy'), **pups_nursery()),
      cam=((0.4, -3.0, -1.4), (0.35, -0.5, -1.95))),
 dict(t=30.6, txt='But a storm: rain pours straight down the hole and floods the nursery floor', st=dict(DEEP, crater=0, ring=True, sky_state='storm', rain=True, stream=True, puddle=True),
      cast=dict(mum=(0.30, FY + 0.12, NF_, 0.0, 'shiver', {}, 'scared'), **pups_nursery('shiver', 'scared')),
      cam=((0.25, -4.6, -0.4), (0.15, -0.5, -1.0)), shake=True),
 dict(t=34.8, txt='So she piles dirt in a tall ring and packs it with her nose', st=dict(DEEP, crater=0.5, sky_state='storm', rain=True),
      cast=dict(mum=(0.46, FY + 0.2, SURF, PI, 'nose_tamp', dict(target=(0.28, FY + 0.15, 0.1)), 'determined')),
      cam=((0.15, -2.4, 0.6), (0.1, -0.35, 0.12))),
 dict(t=40.5, txt='A volcano of packed dirt round the door', label='CRATER MOUND', anchor=(-0.28, FY, 0.18),
      st=dict(DEEP, sky_state='storm', rain=True),
      cast=dict(mum=(0.50, FY + 0.22, SURF, PI - 0.2, 'nose_tamp', dict(target=(0.25, FY + 0.15, 0.2)), 'determined')),
      cam=((0.05, -2.5, 0.7), (0.05, -0.35, 0.2))),
 dict(t=42.1, txt='Water runs around it, and now she has a tower to keep watch from', st=dict(DEEP, sky_state='storm', rain=True, rivulets=True),
      cast=dict(mum=on_top(-0.3)),
      cam=((0.5, -2.5, 1.1), (0.1, -0.2, 0.15))),
 dict(t=46.0, txt='But deep down with one door, the air turns stale... the pups are farting', st=dict(DEEP, stale=False),
      cast=dict(mum=(0.24, FY + 0.12, NF_, 0.0, 'idle_breathe', {}, 'sleepy'), **pups_nursery('idle_breathe', 'happy')),
      cam=((0.55, -2.3, -1.7), (0.55, -0.5, -2.02)), fart=True),
 dict(t=50.6, txt='So she digs a tunnel the other way, up to a second door with a low mound', st=dict(VENT, dome=0.5),
      cast=dict(mum=(1.30, FY + 0.12, -1.30, 1.2, 'dig_up', {}, 'determined'), **pups_nursery()),
      cam=((1.1, -3.8, -0.6), (1.0, -0.5, -1.1))),
 dict(t=55.6, txt='Wind over the tall mound pulls stale air out; fresh air flows in the low door', st=dict(VENT, wind=True),
      cast=dict(mum=(0.30, FY + 0.12, NF_, 0.0, 'idle_breathe', {}, 'happy'), **pups_nursery('idle_breathe', 'happy')),
      cam=((0.72, -5.4, -0.15), (0.7, -0.5, -0.95))),
 dict(t=61.3, txt='Wind-driven airflow through two doors', label='NATURAL AIR CONDITIONING', anchor=(0.62, FY, -1.55),
      st=dict(VENT, wind=True),
      cast=dict(mum=(0.30, FY + 0.12, NF_, 0.0, 'idle_breathe', {}, 'happy'), **pups_nursery('idle_breathe', 'happy')),
      cam=((0.72, -5.4, -0.15), (0.7, -0.5, -0.95))),
 dict(t=63.4, txt="But she can't stand guard up top and feed the pups below", st=dict(VENT),
      cast=dict(mum=on_top(-0.3, exp='scared'), **pups_nursery('idle_breathe', 'scared')),
      cam=((0.72, -5.4, 0.0), (0.65, -0.5, -0.9))),
 dict(t=66.8, txt='So her family moves in', st=dict(VENT),
      cast=dict(mum=on_top(-0.3, exp='happy'),
                aunt=(1.9, 0.35, SURF, PI, 'walk', dict(path=[(1.45, 0.15, 0)]), 'happy'), uncle=(2.3, 0.75, SURF, PI, 'walk', dict(path=[(1.85, 0.6, 0)]), 'happy')),
      cam=((1.0, -2.9, 0.75), (1.0, 0.3, 0.1))),
 dict(t=71.1, txt='One guards, one eats, one babysits', label='COTERIE', anchor=(1.45, FY + 0.2, 0.45),
      st=dict(VENT),
      cast=dict(uncle=(1.45, FY + 0.2, SURF, -0.4, 'stand_sentinel', {}, 'calm'), mum=(0.85, 0.25, SURF, 0.6, 'bite_grass', {}, 'happy'),
                aunt=(0.30, FY + 0.12, NF_, 0.0, 'idle_breathe', {}, 'happy'), **pups_nursery('idle_breathe', 'happy')),
      cam=((0.72, -5.4, 0.0), (0.7, -0.5, -0.9))),
 dict(t=72.4, txt='But the coyote comes back', st=dict(VENT),
      cast=dict(mum=on_top(0.9, exp='scared'), uncle=(0.95, 0.35, SURF, 0.4, 'bite_grass', {}, 'calm'),
                coyote=(2.1, 2.2, SURF, -2.4, 'walk', dict(path=[(1.85, 1.9, 0)]), 'determined')),
      cam=((0.75, -2.8, 0.8), (0.9, 0.9, 0.25))),
 dict(t=74.4, txt='She stands tall and barks: coyote, how big, how fast! Everyone runs for the holes', st=dict(VENT),
      cast=dict(mum=on_top(0.9, exp='determined'),
                uncle=(1.3, 0.1, SURF, -2.0, 'trot', dict(path=[(1.45, FY + 0.25, 0)]), 'scared'),
                nb0=(NB[0][0] + 0.45, NB[0][1], SURF, PI, 'trot', dict(path=[(NB[0][0] + 0.12, NB[0][1], 0)]), 'scared'),
                nb1=(NB[1][0] - 0.45, NB[1][1], SURF, 0.0, 'trot', dict(path=[(NB[1][0] - 0.12, NB[1][1], 0)]), 'scared'),
                coyote=(2.0, 1.75, SURF, -2.4, 'trot', dict(path=[(1.6, 1.4, 0)]), 'determined')),
      cam=((0.7, -2.4, 0.8), (0.55, 0.4, 0.25)), bark=True),
 dict(t=86.2, txt='The call tells everyone what is coming', label='ALARM CALL', anchor='mum_head',
      st=dict(VENT),
      cast=dict(mum=on_top(0.9, exp='determined'),
                coyote=(1.6, 1.4, SURF, -2.4, 'trot', dict(path=[(1.2, 1.0, 0)]), 'determined')),
      cam=((0.75, -2.6, 0.6), (0.65, 0.3, 0.3))),
 dict(t=87.8, txt='The coyote shoves its head into the hole...', st=dict(VENT),
      cast=dict(coyote=COY_DOOR, **pups_nursery('shiver', 'scared')),
      cam=((0.1, -3.3, 0.3), (0.0, -0.5, -0.3)), red_eyes=True),
 dict(t=90.3, txt='...but just inside, she waits in a little side room, listening', st=dict(FULL),
      cast=dict(coyote=COY_DOOR, mum=(0.36, FY + 0.12, LF, PI, 'idle_breathe', {}, 'determined')),
      cam=((0.15, -2.6, 0.15), (0.1, -0.5, -0.2)), red_eyes=True),
 dict(t=94.2, txt='She hears it before it can reach her', label='LISTENING POST', anchor=(0.42, FY, -0.38),
      st=dict(FULL),
      cast=dict(coyote=COY_DOOR, mum=(0.36, FY + 0.12, LF, PI, 'idle_breathe', {}, 'determined')),
      cam=((0.3, -2.6, -0.05), (0.2, -0.5, -0.1)), red_eyes=True),
 dict(t=96.2, txt='It digs until it is exhausted, but the pups are three meters down. It gives up and leaves', st=dict(FULL, ruler=True),
      cast=dict(coyote=(-0.55, FY + 0.24, SURF, 0.0, 'dig_forward', dict(target=(-0.2, FY + 0.15, 0.15)), 'sleepy'),
                mum=(0.36, FY + 0.12, LF, PI, 'idle_breathe', {}, 'calm'), **pups_nursery()),
      cam=((0.3, -5.2, 0.1), (0.15, -0.5, -0.9))),
 dict(t=101.8, txt='She pops out and yips the all-clear; hundreds of neighbours yip back', st=dict(FULL),
      cast=dict(mum=on_top(0.6, 'jump_yip', dict(yips=1), 'happy'), uncle=(1.45, FY + 0.22, SURF, 0.4, 'jump_yip', dict(yips=1), 'happy'),
                **{'nb%d' % i: (NB[i][0] + 0.12, NB[i][1] - 0.12, SURF, -1.2, 'jump_yip', dict(yips=1), 'happy') for i in range(4)},
                coyote=(-2.3, 3.3, SURF, 2.3, 'trot', dict(path=[(-2.7, 3.7, 0)]), 'sleepy')),
      cam=((0.6, -3.4, 1.5), (0.5, 2.0, 0.2))),
 dict(t=108.96, txt='Next spring the pups grow up, leave home, and one digs a hole in the prairie...', st=dict(FULL),
      cast=dict(young0=(1.75, 0.65, SURF, 0.3, 'walk', dict(path=[(2.15, 0.85, 0)]), 'happy'),
                young1=(2.55, 0.25, SURF, 0.0, 'dig_forward', dict(target=(2.75, 0.25, 0.0)), 'determined'),
                mum=on_top(0.3, exp='happy')),
      cam=((1.35, -2.9, 0.9), (1.35, 0.3, 0.12))),
]
VO_END = 113.6
for i, b in enumerate(BEATS): b['end'] = BEATS[i + 1]['t'] if i + 1 < len(BEATS) else VO_END

# ---------------------------------------------------------------- pose every beat
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.lens = 32; sc.camera = cam
clods = [common.prim('ico_sphere', 'clod', (0, 0, -20), (0.012,) * 3, common.toon('clodsoil', '#9a6a45'), subdivisions=1) for _ in range(10)]
for d in clods: d['kind'] = 'fx'; common.vis(d, 1, False)
# red glowing coyote eyes (the peek shots): copies of its eyes, slightly bigger, with an emissive red material, keyed per beat
RED = common.toon('coyote_red_eye', '#ff2a1a', emit=True); REDEYES = []
bpy.context.view_layer.update()
for o in list(CAST['coyote'].children_recursive):              # NEW spheres (no shared data/animation with the real amber eyes)
    if o.name.startswith('coyote_eye') and o.type == 'MESH':
        M_ = o.matrix_world; d_ = max(o.dimensions) * 0.56
        r_ = common.prim('uv_sphere', 'coyote_redeye', M_.translation, (d_,) * 3, RED, segments=16, ring_count=10)
        bpy.context.view_layer.update(); r_.parent = o; r_.matrix_parent_inverse = o.matrix_world.inverted(); r_['kind'] = 'char'; REDEYES.append(r_)
# fart puffs (the stale-air gag): green clouds at the pups' rears, built where the pups sit in that beat
FARTS = []; FART_AT = []
FM = bpy.data.materials.new('fart_gas'); FM.use_nodes = True; nt_ = FM.node_tree; [nt_.nodes.remove(x) for x in list(nt_.nodes)]
_o = nt_.nodes.new('ShaderNodeOutputMaterial'); _e = nt_.nodes.new('ShaderNodeEmission'); _t = nt_.nodes.new('ShaderNodeBsdfTransparent'); _m = nt_.nodes.new('ShaderNodeMixShader')
_e.inputs[0].default_value = (0.55, 0.78, 0.12, 1); _m.inputs[0].default_value = 0.6
nt_.links.new(_t.outputs[0], _m.inputs[1]); nt_.links.new(_e.outputs[0], _m.inputs[2]); nt_.links.new(_m.outputs[0], _o.inputs[0]); FM.surface_render_method = 'BLENDED'
for b in BEATS:
    if not b.get('fart'): continue
    for nm, e in b['cast'].items():
        if not nm.startswith('pup'): continue
        x, y, g, hd = e[0], e[1], e[2], e[3]; bx, by = x - 0.11 * math.cos(hd), y - 0.11 * math.sin(hd)
        for k in range(3):
            r_ = 0.035 + 0.015 * k; c = common.prim('ico_sphere', 'fart', (bx - 0.05 * k * math.cos(hd), by - 0.05 * k * math.sin(hd), g + 0.05 + 0.04 * k), (r_, r_, r_ * 0.85), FM, subdivisions=2)
            common.disp(c, 0.012, 0.04); c['kind'] = 'fx'; FARTS.append(c)
        FART_AT.append((bx - 0.05 * math.cos(hd), by - 0.05 * math.sin(hd), g + 0.12))
RF = []
for i, b in enumerate(BEATS):
    f0, F = 100 * i + 1, 100 * i + 60; RF.append(F)
    st = dict(b['st']); SET.state(H, f0, **st)
    for o in FARTS: common.vis(o, f0, bool(b.get('fart')))
    cam.data.lens = b.get('lens', 32); cam.data.keyframe_insert('lens', frame=f0)
    gsurf = SET.height_fn(st.get('crater', 1.0), st.get('dome', 0.0))
    for nm, rig in CAST.items():
        on = nm in b['cast']
        for o in [rig] + list(rig.children_recursive): common.vis(o, f0, on)
        if not on: continue
        x, y, g, hd, act, kw, ex = b['cast'][nm]
        gfn = gsurf if g == SURF else (lambda gz: (lambda X, Y: gz))(g)
        set_rest(rig, (x, y, gfn(x, y)), hd); kw = dict(kw)
        if 'path' in kw: kw['path'] = [(p[0], p[1], gfn(p[0], p[1])) for p in kw['path']]
        if act == 'dig_forward': kw['particles'] = clods; [common.vis(d, f0, True) for d in clods]; [common.vis(d, F + 1, False) for d in clods]
        apply(rig, act, (f0, F), ground=gfn, **kw); set_expression(rig, ex, frame=f0)
    for o in REDEYES: common.vis(o, f0, bool(b.get('red_eyes')) and 'coyote' in b['cast'])   # after the cast loop (which shows the rig's children)
    (cl, ct) = b['cam']; cam.location = cl; cam.rotation_euler = (Vector(ct) - Vector(cl)).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f0); cam.keyframe_insert('rotation_euler', frame=f0)
    print('BEAT', i + 1, '%.1f s' % (time.time() - T0), flush=True)
for fc in list(cam.animation_data.action.fcurves) + list(cam.data.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 1, RF[-1]
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.eevee.taa_render_samples = 16
key_outlines(RF, px=3.6)

# ---------------------------------------------------------------- auto-fit: dolly back (and re-aim) until every head sits inside the safe frame
def heads(b): return [CAST[nm].matrix_world @ CAST[nm].pose.bones['head'].tail for nm in b['cast']]
def fits(ps):
    for p in ps:
        c = w2c(sc, cam, p)
        if not (0.06 < c.x < 0.94 and 0.27 < c.y < 0.95 and c.z > 0): return False
    return True
for i, b in enumerate(BEATS):
    sc.frame_set(RF[i]); ps = heads(b)
    if fits(ps): continue
    cl, ct = Vector(b['cam'][0]), Vector(b['cam'][1]); cen = sum(ps, Vector()) / len(ps)
    for k in range(1, 25):
        t = ct.lerp(Vector((cen.x, ct.y, cen.z)), min(1.0, k * 0.1)); d = (cl - ct) * (1 + 0.07 * k)
        loc = t + d; cam.location = loc; cam.rotation_euler = (t - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
        if fits(ps): break
    cam.keyframe_insert('location', frame=100 * i + 1); cam.keyframe_insert('rotation_euler', frame=100 * i + 1)
    print('FIT beat', i + 1, 'dolly x%.2f' % (1 + 0.07 * k), 'ok' if fits(ps) else 'STILL OUT', flush=True)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------------------------------------------------------------- shot list with projected label anchors + framing check
shots = []; W, Hh = 1080, 1920
def px(p): c = w2c(sc, cam, Vector(p)); return [round(c.x * W), round((1 - c.y) * Hh)], c
for i, b in enumerate(BEATS):
    sc.frame_set(RF[i]); rec = dict(n=i + 1, t=b['t'], end=b['end'], txt=b['txt'], label=b.get('label'), frame=RF[i], warn=[])
    if b.get('anchor'):
        a = b['anchor']
        if a == 'mum_head': m = CAST['mum']; hb = m.pose.bones['head']; a = m.matrix_world @ hb.tail
        rec['anchor_xy'], _ = px(a)
    if b.get('bark'): m = CAST['mum']; rec['bark_xy'], _ = px(m.matrix_world @ m.pose.bones['head'].tail)
    if b.get('fart'): rec['fart_xy'] = [px(Vector(a))[0] for a in FART_AT]
    if b.get('shake'): rec['shake_xy'] = [px(CAST[nm].matrix_world @ CAST[nm].pose.bones['head'].tail)[0] for nm, e in b['cast'].items() if e[4] == 'shiver']
    for nm in b['cast']:
        r = CAST[nm]; hb = r.pose.bones['head']; p = r.matrix_world @ hb.tail; xy, c = px(p)
        if not (0.02 < c.x < 0.98 and 0.02 < c.y < 0.98 and c.z > 0): rec['warn'].append('%s head out of frame' % nm)
        if nm in ('mum', 'coyote') and c.y < 0.25 and 0 < c.x < 1: rec['warn'].append('%s head in the caption band' % nm)
    shots.append(rec)
json.dump(shots, open(os.path.join(OUT, 'shots.json'), 'w'), indent=1)
for s_ in shots:
    if s_['warn']: print('WARN beat', s_['n'], s_['warn'])
sc['render_frames'] = json.dumps(RF)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'storyboard.blend'))
print('STORY BUILD DONE %d beats %.1f s' % (len(BEATS), time.time() - T0))
