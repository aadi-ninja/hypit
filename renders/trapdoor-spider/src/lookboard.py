# Trapdoor spider LOOK board (gate 4), beaver look: one mossy-hillside cutaway diorama + the cast.
#   blender -b --python lookboard.py -- OUT [res=540] [samples=8] [only=L01,L03] [mode=set|sheet]
import bpy, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
OPT = dict(a.split('=') for a in argv[1:] if '=' in a); RES = int(OPT.get('res', 540)); SAMPLES = int(OPT.get('samples', 8))
ONLY = OPT['only'].split(',') if 'only' in OPT else None; MODE = OPT.get('mode', 'set')
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector
import tdset, tdchars, common, sky
from lib3 import scene_setup, camera, toon
sc = scene_setup(res=(RES, RES * 16 // 9), samples=SAMPLES)
sky.build('world', state='day'); sky.STATES['day'] = ('#d6efe6', '#a9dcfb', 0.0); sky.set_state('day')
sun = bpy.data.objects['sun']; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sun.data.energy = 3.5
sc.eevee.shadow_pool_size = '1024'
cam, tgt = camera((0, 0, 0), (0, 0, 0), lens=35)
def render(name, loc, target, lens=35):
    cam.location = loc; tgt.location = target; cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)
def babies(src, n, spots, col=None):
    """linked copies of one spiderling (cheap)"""
    out = []; mesh = bpy.data.objects[src['sp_mesh']]
    for i, (loc, rot) in enumerate(spots[:n]):
        r = bpy.data.objects.new('baby%d' % i, None); bpy.context.scene.collection.objects.link(r)
        m = mesh.copy(); bpy.context.scene.collection.objects.link(m); m.parent = r
        r.location = loc; r.rotation_euler = rot; out.append(r)
    return out

if MODE == 'sheet':
    # character sheet: hero, spiderling, wasp, beetle side by side on moss, sizes true to each other
    sc.render.resolution_x, sc.render.resolution_y = RES * 16 // 9, RES
    common.box('floor', -6, 6, -6, 6, -0.05, 0.0, [toon('sheetmoss', '#5aa84a')])
    sky.STATES['day'] = ('#e9f4ec', '#cfe8f5', 0.0); sky.set_state('day')
    sp = tdchars.spider('spider'); sp.location = (-0.42, 0, 0); sp.rotation_euler = (0, 0, math.radians(-30))
    bb = tdchars.spider('baby', length=0.075, palette=dict(body='#4a3426', abd='#8a6a50'), baby=True); bb.location = (-0.12, -0.12, 0); bb.rotation_euler = (0, 0, math.radians(-20))
    w = tdchars.wasp('wasp'); w.location = (0.18, 0.02, 0); w.rotation_euler = (0, 0, math.radians(-35))
    b = tdchars.beetle('beetle', length=0.14); b.location = (0.62, -0.08, 0); b.rotation_euler = (0, 0, math.radians(-40))
    render('C01_cast', (0.12, -1.55, 0.62), (0.08, 0, 0.05), lens=42)
    render('C02_spider_close', (-0.42 + 0.36, -0.5, 0.26), (-0.42, 0.0, 0.05), lens=40)
    render('C03_wasp_close', (0.18 + 0.45, -0.62, 0.3), (0.2, 0.04, 0.06), lens=40)
    sys.exit(0)

H = tdset.build()
YC, FY = tdset.YC, tdset.FY
def hero_in_shaft(z, name='spider'):
    s = tdchars.spider(name); s.location = (0.0, YC + 0.07, z); s.rotation_euler = (math.radians(90), 0, 0); return s
def shot(name, loc, target, lens=35, night=False, lid=0.0, ruler=True, silk=True):
    if ONLY and name not in ONLY: return
    tdset.night(night)
    H['lid'][0].rotation_euler = (math.radians(-lid), 0, 0)
    for o in H['ruler']: o.hide_render = not ruler
    H['soil_silk'].hide_render = not silk; H['soil_bare'].hide_render = silk
    render(name, loc, target, lens)

# cast for the cutaway + surface shots
sp = hero_in_shaft(-0.62)
wasp = tdchars.wasp('wasp'); wasp.location = (0.62, YC + 0.12, 0.0); wasp.rotation_euler = (0, 0, math.radians(100))
bt = tdchars.beetle('beetle', length=0.14); bt.location = (-0.62, YC + 0.05, 0.0); bt.rotation_euler = (0, 0, math.radians(-70))
shot('L01_wide_day', (0.0, FY - 3.4, -0.3), (0.0, YC, -0.85), lens=28)
shot('L06_wide_night', (0.0, FY - 3.4, -0.3), (0.0, YC, -0.85), lens=28, night=True)
# ambush: lid propped, spider at the rim, beetle walking up (night)
sp.location.z = -0.1; bt.location = (-0.34, YC + 0.02, 0.0); bt.rotation_euler = (0, 0, math.radians(-90))
shot('L02_ambush_night', (0.1, FY - 1.25, 0.32), (0.0, YC + 0.05, 0.02), lens=38, night=True, lid=32, ruler=False)
# death grip: spider holding the closed lid from below, wasp hooking it from above (cutaway close)
sp.location.z = -0.2; bt.location = (-9, 0, 0)
wasp.location = (0.3, YC + 0.06, 0.0); wasp.rotation_euler = (0, 0, math.radians(95))
shot('L04_grip_cut', (0.12, FY - 1.55, -0.05), (0.08, YC, -0.08), lens=38, ruler=False)
# wasp on the moss beside the camouflaged lid (day, close)
wasp.location = (0.32, YC + 0.05, 0.0); wasp.rotation_euler = (0, 0, math.radians(150))
shot('L03_wasp_day', (0.45, YC - 0.85, 0.3), (0.3, YC + 0.05, 0.07), lens=40, ruler=False)
# nursery: mum + spiderlings at the bottom
sp.location = (0.12, YC + 0.07, -tdset.DEPTH - 0.12); sp.rotation_euler = (0, 0, math.radians(-150)); wasp.location = (9, 9, 0)
bb = tdchars.spider('baby', length=0.075, palette=dict(body='#4a3426', abd='#8a6a50'), baby=True); bb.location = (9, 9, -5)
rr = random.Random(2); spots = []
for i in range(40):
    a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.05, 0.27)
    x = r * math.cos(a); z = -tdset.DEPTH - 0.14 + 0.05 * rr.random() + max(0, (abs(x) - 0.18)) * 0.6
    if abs(x - 0.12) < 0.14: continue
    spots.append(((x, YC + 0.03 + 0.08 * math.sin(a), z), (0, 0, rr.uniform(0, 6.28))))
babies(bb, 30, spots)
shot('L05_nursery', (0.0, FY - 1.25, -1.8), (0.0, YC, -2.02), lens=45, ruler=False)
