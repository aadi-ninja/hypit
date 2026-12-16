# Build the reusable environment library into one .blend, every asset/variant in its own collection, plus a labelled contact sheet.
#   D:\renders\blender\blender.exe -b --factory-startup --python renders/library/build_library.py -- [out_dir]     (default D:/renders/library)
# Output: <out_dir>/library.blend (gitignored: regenerate any time), <out_dir>/library_sheet.png, ./library_sheet.jpg (repo copy)
import bpy, os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'D:/renders/library'; os.makedirs(OUT, exist_ok=True)
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import common, trees, rocks_plants, water, ground, sky, seasons, props
from common import coll
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 1600, 520; sc.eevee.taa_render_samples = 16; sc.render.fps = 60
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = 0.14
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (0.785, 0.26, -0.61); sc.collection.objects.link(so)
sky.build('world', state='day')
ROOT = coll('LIBRARY')
ROWS = []          # (row name, y, [(label, collection, x)])
def row(name, y, items, spacing):
    out = []
    for i, (label, fn) in enumerate(items):
        c = coll('%s__%s' % (name, label), ROOT); x = i * spacing; fn(x, y, c); out.append((label, c, x))
    ROWS.append((name, y, out, spacing))
Z = 0.0
row('trees', 0.0, [(v, (lambda v: lambda x, y, c: trees.build(v, loc=(x, y, Z), col=c))(v)) for v in trees.VARIANTS], 1.6)
row('rocks_plants', 4.0, [(v, (lambda v: lambda x, y, c: rocks_plants.build(v, loc=(x, y, Z), size=(1.0 if v in ('cattail', 'reeds') else 2.0), col=c))(v)) for v in rocks_plants.VARIANTS], 0.5)
row('props', 8.0, [(v, (lambda v: lambda x, y, c: props.build(v, loc=(x - 0.3, y, Z + 0.05), col=c))(v)) for v in props.VARIANTS], 0.9)
def water_item(v):
    def fn(x, y, c):
        o = water.build(v, x0=x - 0.5, x1=x + 0.5, y0=y - 0.6, y1=y + 0.6, bed=-0.35, level=-0.08, ripples=14, col=c)
        common.box('banks', x - 0.75, x - 0.5, y - 0.6, y + 0.6, -0.4, 0.0, [common.toon('grass', '#9fd16b')], c)
        common.box('banks', x + 0.5, x + 0.75, y - 0.6, y + 0.6, -0.4, 0.0, [common.toon('grass', '#9fd16b')], c)
        common.box('bed', x - 0.5, x + 0.5, y - 0.6, y + 0.6, -0.4, -0.35, [common.toon('bed', '#b9965f')], c)
    return fn
row('water', 12.0, [(v, water_item(v)) for v in water.VARIANTS], 1.8)
def ground_item(v):
    def fn(x, y, c):
        if v == 'ground': ground.build('ground', x0=x - 0.6, x1=x + 0.6, y0=y - 0.5, y1=y + 0.5, top=0.0, col=c)
        elif v == 'cutaway':
            cuts = [ground.build('tunnel', p0=(x + 0.65, -0.35), p1=(x - 0.1, -0.35), radius=0.11, face_y=y - 0.5, depth=0.45, col=c),
                    ground.build('den', cx=x - 0.3, floor=-0.48, rx=0.3, height=0.28, bowl=0.04, face_y=y - 0.5, depth=0.45, col=c)]
            ground.build('cutaway', x0=x - 0.7, x1=x + 0.6, y0=y - 0.5, y1=y + 0.5, top=0.0, bottom=-1.0, cutters=cuts, col=c)
            for k in cuts: bpy.data.objects.remove(k)
        elif v == 'tunnel': ground.build('tunnel', p0=(x + 0.4, -0.3), p1=(x - 0.4, -0.3), radius=0.12, face_y=y - 0.3, depth=0.3, col=c).hide_render = False
        elif v == 'den': ground.build('den', cx=x, floor=-0.5, rx=0.4, height=0.35, bowl=0.05, face_y=y - 0.3, depth=0.3, col=c).hide_render = False
    return fn
row('ground', 16.0, [(v, ground_item(v)) for v in ground.VARIANTS], 1.7)
def sky_item(v):
    def fn(x, y, c):
        if v == 'world': return
        kw = dict(clouds=0.35, hills=0.13, sun=0.18, moon=0.18, stars=0.02)[v]
        sky.build(v, loc=(x, y, 0.5 if v != 'hills' else 0.4), size=kw, n=30, col=c)
    return fn
row('sky', 20.0, [(v, sky_item(v)) for v in sky.VARIANTS if v != 'world'], 1.5)
def season_item(v):
    def fn(x, y, c):
        if v in ('snowcap', 'frost'):
            common.box('demo_bank', x - 0.5, x + 0.5, y - 0.4, y + 0.4, -0.3, 0.0, [common.toon('grass', '#9fd16b')], c)
            seasons.build(v, x0=x - 0.5, x1=x + 0.5, y0=y - 0.4, y1=y + (0.4 if v == 'snowcap' else -0.25), z=0.0, col=c)
        elif v == 'ice_spread':
            o = seasons.build(v, bank_x=x - 0.5, mid_x=x + 0.5, y0=y - 0.4, y1=y + 0.4, z=-0.05, col=c); o.scale.x = 0.7
        elif v == 'falling_leaves': seasons.build(v, n=30, area=(x - 0.5, x + 0.5, y - 0.3, y + 0.3, 1.0, 0.0), t0=0.0, dur=1.2, col=c)
        elif v == 'snowfall': seasons.build(v, n=40, area=(x - 0.5, x + 0.5, y - 0.3, y + 0.3, 1.0, 0.0), t0=0.0, t1=2.0, col=c)
    return fn
row('seasons', 24.0, [(v, season_item(v)) for v in seasons.VARIANTS], 1.4)
# ink widths for the sheet scale
for o in bpy.data.objects:
    if o.type == 'MESH' and 'ink' in o.modifiers: o.modifiers['ink'].thickness = min(o.modifiers['ink'].thickness, 0.004) / max(max(o.scale), 0.05)
sc.frame_set(20)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'library.blend'))
TB = time.time() - T0
# ---- contact sheet: one orthographic render per row, labelled ----
camd = bpy.data.cameras.new('sheetcam'); camd.type = 'ORTHO'; cam = bpy.data.objects.new('sheetcam', camd); sc.collection.objects.link(cam); sc.camera = cam
tiles = []
for name, y, items, sp in ROWS:
    import math
    elev = dict(trees=8, rocks_plants=12, props=55, water=18, ground=4, sky=0, seasons=22)[name]
    pts = []
    for _, cc, _ in items:
        for o in cc.all_objects:
            if o.type == 'MESH' and not o.name.startswith(('flake', 'fallingleaf')) and (o.location.z > -10 or o.parent):
                pts += [o.matrix_world @ Vector(v) for v in o.bound_box]
    pts = [p for p in pts if p.z > -5]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    xs = [x for _, _, x in items]; lo.x = min(lo.x, min(xs) - sp * 0.45); hi.x = max(hi.x, max(xs) + sp * 0.45)
    if name == 'seasons': hi.z = max(hi.z, 1.0)
    ctr = (lo + hi) / 2; e = math.radians(elev); d = Vector((0, math.cos(e), -math.sin(e)))     # view direction
    cam.location = ctr - d * 30; cam.rotation_euler = (math.radians(90 - elev), 0, 0)
    w = hi.x - lo.x; hgt = (hi.z - lo.z) * math.cos(e) + (hi.y - lo.y) * math.sin(e)
    camd.ortho_scale = max(w, hgt * 1600 / 520) * 1.12; camd.clip_end = 200
    sky.set_state('night' if name == 'sky' else 'day')
    for _, cc, _ in items: cc.hide_render = False
    for oname, oy, oitems, _ in ROWS:
        for _, cc, _ in oitems: cc.hide_render = (oname != name)
    sc.render.filepath = os.path.join(OUT, '_row_%s.png' % name); bpy.ops.render.render(write_still=True)
    labs = []
    for label, cc, x in items:
        p = world_to_camera_view(sc, cam, Vector((x, y, 0.0))); labs.append((label, p.x))
    tiles.append((name, sc.render.filepath, labs))
json.dump(tiles, open(os.path.join(OUT, '_rows.json'), 'w'))
print('LIBRARY built in %.1f s (blend), total %.1f s' % (TB, time.time() - T0))
