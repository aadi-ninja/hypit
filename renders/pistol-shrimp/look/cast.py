# Look board step 1: cast tiles on a sand floor underwater.
#   blender -b --factory-startup --python cast.py -- OUT_DIR [tile ...]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
ONLY = set(argv[1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
import pslib as P, chars, sets
from mathutils import Vector

sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = 16
W = sets.studio()          # sand floor with ripples + caustics, water world, sun from above

def cam(name, loc, target, lens=50, res=(640, 640)):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = 0.05; c.clip_end = 6000
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

TILES = []
def tile(key, cam_o, res=(640, 640), hide=()):
    TILES.append((key, cam_o, res, hide))

# shrimp: ground of the studio is z = 0, so lift each model by -ground
S = chars.shrimp('shrimp', loc=(0, 0, 0.62))
S2 = chars.shrimp('shrimpopen', loc=(0, 40, 0.62), claw_open=70)
G = chars.goby('goby', loc=(0, 80, 1.3))
E = chars.eel('eel', loc=(0, 200, 0))
PAIR_S = chars.shrimp('pair_s', loc=(-1.5, 120 + 2.6, 0.62), rot=(0, 0, math.radians(-10)))
PAIR_G = chars.goby('pair_g', loc=(2.5, 120, 1.3), rot=(0, 0, math.radians(180)))
path2 = [(40 - 4 * i, 140 - 1.5 * i * i * 0.3 + 3 * math.sin(i), 1.4 + (0.0 if i < 8 else 0.4 * (i - 8))) for i in range(10)]
path2 = [(x, y, z) for x, y, z in path2]
E2 = chars.eel('eel2', path=[(68, 152, 1.4), (54, 148, 1.4), (41, 141, 1.4), (31, 134, 1.5), (23, 129, 2.0), (18, 126, 2.6)])
P.apply_fog()

tile('shrimp_top34', cam('c1', (-2.5, -9.0, 9.5), (0.8, 0, 0.3), lens=50))
tile('shrimp_side', cam('c2', (0.8, -13.0, 1.6), (0.9, 0, 0.3), lens=50))
tile('shrimp_front', cam('c3', (11.0, -3.5, 2.6), (1.2, 0, 0.3), lens=50))
tile('shrimp_claw_open', cam('c4', (5.2, 40 - 6.2, 2.2), (3.2, 40 - 0.6, 0.6), lens=50))
tile('goby_side', cam('c5', (0, 80 - 22, 2.0), (-0.6, 80, 1.3), lens=50))
tile('goby_34', cam('c6', (11, 80 - 13, 6.5), (0.3, 80, 1.3), lens=50))
tile('goby_face', cam('c7', (11, 80 - 3.5, 2.6), (3.4, 80, 1.6), lens=50))
tile('pair_antenna', cam('c8', (-3, 120 - 16, 6.5), (0.3, 121, 1.0), lens=50))
tile('scale', cam('c11', (6, 120 - 34, 18), (9, 123, 1.0), lens=40))
tile('eel_top', cam('c9', (0, 200 - 120, 150), (0, 200, 0), lens=40))
tile('eel_head', cam('c10', tuple(Vector((0, 200, 0)) + E['head'] + E['dir'] * 16 + Vector((0, 0, 3)) + E['dir'].cross(Vector((0, 0, 1))) * -14), tuple(Vector((0, 200, 0)) + E['head'] + E['dir'] * 1.0), lens=50))

for key, co, res, hide in TILES:
    if ONLY and key not in ONLY: continue
    sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, key + '.png'); bpy.ops.render.render(write_still=True)
    print('TILE', key)
