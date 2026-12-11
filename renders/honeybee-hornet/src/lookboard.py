# Japanese honeybee LOOK board (gate 4), beaver look: hollow-tree cutaway diorama + the cast.
#   blender -b --python lookboard.py -- OUT [res=720] [samples=16] [only=L01,L03] [mode=set|sheet]
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 720)); SAMPLES = int(OPT.get('samples', 16))
ONLY = OPT['only'].split(',') if 'only' in OPT else None; MODE = OPT.get('mode', 'set')
bpy.ops.wm.read_factory_settings(use_empty=True)
import hbchars
from mathutils import Vector, Matrix
from lib3 import scene_setup, camera, toon, outline
import common, sky
sc = scene_setup(res=(RES, RES * 16 // 9), samples=SAMPLES)
sc.eevee.shadow_pool_size = '1024'
bpy.data.objects['sun'].rotation_euler = (math.radians(55), 0, math.radians(35))
cam, tgt = camera((0, 0, 0), (0, 0, 0), lens=35); cam.data.clip_end = 20000; cam.data.clip_start = 0.05
PX = 3.0 * RES / 1080

def render(name, loc, target, lens=35, ink_target=None):
    if ONLY and name not in ONLY: return
    cam.location = loc; tgt.location = target; cam.data.lens = lens; bpy.context.view_layer.update()
    hbchars.ink_px(cam, PX, ink_target if ink_target is not None else target)
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)

def make_bee(cname, fly=False, ball=False):
    if fly or ball:
        S = dict(hbchars.BEE_S); P = dict(hbchars.BEE_P)
        if fly: S['fold'] = 78
        if ball: S['fold'] = 5; S['fw'] = (0.55, 0.15); S['hw'] = (0.38, 0.1); P['wing'] = '#8d979c'
        r = hbchars._insect(cname, S, P)
    else: r = hbchars.bee(cname)
    hbchars.bake(r); return hbchars.as_collection(r, cname)

def make_hornet(cname, fly=False):
    S = dict(hbchars.HORNET_S)
    if fly: S['fold'] = 80
    r = hbchars._insect(cname, S, dict(hbchars.HORNET_P)); hbchars.bake(r); return hbchars.as_collection(r, cname)

def text(s, loc, size, col='#ffffff', rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = size * 0.04
    o = bpy.data.objects.new('txt', cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    cu.materials.append(toon('txt' + col, col, emit=True)); return o

if MODE == 'sheet':
    # cast sheet: bee + hornet at true size on a bark slab, cm ruler in front
    sc.render.resolution_x, sc.render.resolution_y = RES * 16 // 9, RES
    sky.build('world', state='day'); sky.STATES['day'] = ('#eef5ee', '#d4e9f2', 0.0); sky.set_state('day')
    common.box('slab', -30, 30, -10, 30, -1, 0.0, [toon('barkfloor', '#8a735c')])
    make_bee('BEE'); make_hornet('HORNET')
    b = hbchars.instance('BEE', hbchars.place((-2.6, 0.4, 0), (0, 0, 1), math.radians(-90)))
    h = hbchars.instance('HORNET', hbchars.place((2.0, 0.6, 0), (0, 0, 1), math.radians(-90)))
    # ruler under them: 0..6 cm
    rl = common.box('ruler', -3.3, 4.9, -1.6, -1.0, 0.0, 0.05, [toon('ruler', '#f4ecd6')]); outline(rl, 0.02)
    for c in range(0, 9):
        x = -3.3 + c * 1.0 + 0.0
        if x > 4.9: break
        tk = common.box('tick', x - 0.02, x + 0.02, -1.6, -1.6 + (0.3 if c % 1 == 0 else 0.15), 0.05, 0.07, [toon('tick', '#2a201c')])
        text('%d' % c, (x, -1.05, 0.08), 0.3, '#2a201c', rot=(0, 0, 0))
    text('Japanese honeybee  1.2 cm', (-2.6, -2.3, 0.05), 0.32, '#2a201c', rot=(0, 0, 0))
    text('giant hornet  4 cm', (2.2, -2.3, 0.05), 0.32, '#2a201c', rot=(0, 0, 0))
    render('C01_cast_scale', (0.6, -12.5, 8.0), (0.6, -0.5, 0.4), lens=42)
    render('C02_bee_close', (-2.6 + 1.9, 0.4 - 1.9, 1.2), (-2.6 + 0.1, 0.4, 0.3), lens=50)
    render('C03_hornet_face', (2.0 + 4.8, 0.6 - 3.2, 2.4), (2.0 + 0.9, 0.6, 0.9), lens=50)
    sys.exit(0)

import hbset
H = hbset.build()
make_bee('BEE'); make_bee('BEEF', fly=True); make_bee('BEEB', ball=True); make_hornet('HORNET'); make_hornet('HORNETF', fly=True)
TR, D, C = hbset.TR, hbset.DOOR, hbset.COMB
yr = C['yc'] - C['depth']
rr = random.Random(4)
# bees on the hero comb: dense heater cluster on the brood + workers spread over brood and honey
bz = C['top'] - C['H'] * 0.52
for i in range(230):
    if i < 90:   # heater cluster: tight patch on the brood
        x = rr.gauss(-1.5, 3.6); z = rr.gauss(bz + 2, 4.6)
    else:
        x = rr.uniform(-12, 12); z = rr.uniform(C['top'] - C['H'] + 7, C['top'] - 2)
    if abs(x) > 12.3: continue
    hbchars.instance('BEE', hbchars.place((x, yr - 0.02 - (0.25 if i < 90 and i % 2 else 0), z), (0, -1, 0), rr.uniform(0, 6.28)), 'combbee')
# larvae in the open brood cells
lv = hbchars.larva('larva', size=0.40); lv.location = (0, -999, 0)
for i, p in enumerate(H['opens']):
    o = bpy.data.objects.new('lv', lv.data); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (math.radians(90), 0, rr.uniform(0, 6.28))
    o.modifiers.new('ink', 'SOLIDIFY')
    o.modifiers['ink'].thickness = 0.01; o.modifiers['ink'].offset = 1.0; o.modifiers['ink'].use_flip_normals = True; o.modifiers['ink'].material_offset = 1
# traffic at the knothole: walkers on the bark round the lip + a few in flight
doorc = hbset.door_pos(0.6); dn = Vector((doorc.x, doorc.y, 0)).normalized(); dt = Vector((0, 0, 1)).cross(dn)
guards = []
for i in range(16):
    a = math.radians(-160 + 320 * i / 15); r = rr.uniform(4.6, 6.4)
    p = doorc + dt * (r * math.cos(a) * 0.9) + Vector((0, 0, r * math.sin(a)))
    guards.append(hbchars.instance('BEE', hbchars.place(p, dn, a + math.radians(90) + rr.uniform(-0.3, 0.3)), 'guard'))
fliers = []
for i in range(7):
    p = doorc + dn * rr.uniform(8, 26) + dt * rr.uniform(-12, 12) + Vector((0, 0, rr.uniform(-6, 16)))
    fliers.append(hbchars.instance('BEEF', hbchars.place(p, (0, 0, 1), rr.uniform(0, 6.28)) , 'flier'))

for o in [cam, tgt]: pass
# L01 wide day, 3/4 from the door side
render('L01_wide_day', (-45, -265, 86), (-2, 3, 74), lens=42)
# L02 comb close: honey at the top, brood + heater cluster below
render('L02_comb_close', (-8, -58, 106), (-1, 6, 98), lens=45)
# L03 the door: guards on the lip, giant hornet scout hovering outside
hs = hbchars.instance('HORNETF', hbchars.place(doorc + dn * 11 + dt * -3 + Vector((0, 0, 4)), (0, 0, 1), math.atan2(-dn.y, -dn.x) - math.pi / 2), 'scout')
render('L03_door_hornet', doorc + dn * 34 + dt * -22 + Vector((0, 0, 9)), doorc + dn * 6 + Vector((0, 0, 2)), lens=45)
bpy.data.objects.remove(hs)
# L04 heat ball at the door: ~500 bees on a hornet (two shells), hornet's wing tip and a leg poking out
for g in guards: g.hide_render = True
for f in fliers: f.hide_render = True
inner = Vector((-hbset.CAV['r'] + 3.2, hbset.CAV['yc'] + 0.8, D['z'] + 1.0)); bc = inner; R1 = 2.55
hb = hbchars.instance('HORNET', Matrix.Translation(bc) @ Matrix.Rotation(-math.pi / 2 - 0.3, 4, 'Z') @ Matrix.Rotation(0.4, 4, 'X') @ Matrix.Translation(Vector((0, 1.7, -0.4))), 'trapped')
N = 260; ga = math.pi * (3 - math.sqrt(5))
for shell, (rad, n) in enumerate(((R1, N), (R1 - 0.55, 150))):
    for i in range(n):
        yv = 1 - 2 * (i + 0.5) / n; rxy = math.sqrt(1 - yv * yv); th = ga * i
        nrm = Vector((rxy * math.cos(th), rxy * math.sin(th), yv))
        p = bc + Vector((nrm.x * rad * 1.08, nrm.y * rad, nrm.z * rad * 0.95)) + nrm * rr.uniform(-0.15, 0.15)
        pass
        t = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))) * 0.55
        hbchars.instance('BEEB', hbchars.place(p, (nrm + t).normalized(), rr.uniform(0, 6.28), scale=1.0, lift=rr.uniform(-0.3, 0.1)), 'ballbee')
render('L04_heat_ball', bc + Vector((7, -17, 4)), bc + Vector((-0.5, 0, 0.3)), lens=45)
# L05 wide night (cold night beat)
for o in bpy.data.objects:
    if o.name.startswith(('ballbee', 'trapped')): o.hide_render = True
hbset.night(True)
render('L05_wide_night', (-45, -265, 86), (-2, 3, 74), lens=42)
