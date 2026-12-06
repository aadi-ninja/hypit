# Look board, sets: blender -b --factory-startup --python build_sets.py -- OUT [samples] [mode=surface|dawn|cutaway]
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
for p in (SRC, os.path.normpath(os.path.join(HERE, '..', '..', 'library', 'motion')), os.path.normpath(os.path.join(HERE, '..', '..', 'wombat', 'src')), os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v3', 'src'))):
    sys.path.insert(0, p)
argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True); SAMPLES = int(argv[1]) if len(argv) > 1 else 16
MODE = argv[2].split('=')[1] if len(argv) > 2 else 'surface'
bpy.ops.wm.read_factory_settings(use_empty=True)
import lib3; lib3.SHADE.update(soft=True, mul=0.4, dark=0.93)
import cast, field, sky, look
from lib3 import key_outlines
from rigbase import set_expression
from motion import set_rest
from mathutils import Vector
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True; sc.eevee.taa_render_samples = SAMPLES
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(6)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(40), math.radians(8), math.radians(-30)); sc.collection.objects.link(so)
sky.STATES['field'] = ('#d6efff', '#5aa2e0', 0.0); sky.STATES['colddawn'] = ('#ffd7b8', '#6f9bd6', -0.15)
sky.build('world'); sky.set_state('colddawn' if MODE == 'dawn' else 'field')
cd = bpy.data.cameras.new('cam'); cd.lens = 35; cd.clip_start = 0.004; cd.clip_end = 300; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = 900; sc.render.resolution_y = 1600
h = cast.hamster(); look.fur(bpy.data.materials['zone_hamster_body'], along=40, across=130, dark=(0.8, 0.78, 0.82), light=(1.12, 1.1, 1.06))
look.pass2(bodies=('hamster_body',))
V = []
def shot(fn, loc, tgt, lens=35, f=None):
    V.append((fn, Vector(loc), Vector(tgt), lens))
if MODE in ('surface', 'dawn'):
    W = field.build_surface(dawn=(MODE == 'dawn'))
    if MODE == 'dawn':
        sun.color = (1.0, 0.86, 0.75); sun.energy = 2.6; so.rotation_euler = (math.radians(74), 0, math.radians(-60))
        # cold-morning grade on the set only (animals untinted so they pop)
        for m in bpy.data.materials:
            if m.name.startswith(('zone_hamster', 'hamster', 'snake', 'ink')): continue
            nt = m.node_tree
            if not nt: continue
            em = [n for n in nt.nodes if n.type == 'EMISSION']
            if not em or not em[0].inputs[0].is_linked: continue
            src = em[0].inputs[0].links[0].from_socket; nt.links.remove(em[0].inputs[0].links[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            mx.inputs[7].default_value = (0.72, 0.82, 1.0, 1); nt.links.new(src, mx.inputs[6]); nt.links.new(mx.outputs[2], em[0].inputs[0])
        fm = bpy.data.materials['fieldsoil']; look.speckle(fm, scale=260.0, dark=(1.0, 1.0, 1.0), light=(1.4, 1.5, 1.7))   # white rime patches
    hx, hy = W['hole']; E = W['escape']
    set_rest(h, (-0.35, -0.25, field.G(-0.35, -0.25)), math.radians(15)); set_expression(h, 'calm')
    pts = [(-0.95 + 0.0, 2.25, 0.02), (-0.85, 2.45, 0.01), (-0.6, 2.7, 0), (-0.75, 2.95, 0), (-1.05, 3.1, 0), (-1.3, 3.35, 0), (-1.2, 3.6, 0), (-0.9, 3.8, 0), (-0.7, 4.0, 0), (-0.8, 4.3, 0)]
    sb, sp = cast.snake('snake', pts)
    if MODE == 'surface':
        shot('S1_field_wide', (0.2, -2.6, 1.15), (-0.2, 1.4, 0.0), 30)
        shot('S2_field_low', (-0.12, -0.75, 0.1), (-0.4, 0.4, 0.06), 30)
        shot('S3_escape_route', (E[0] - 0.55, E[1] - 0.75, 0.32), (E[0], E[1], 0.03), 35)
        shot('S4_hole', (hx + 0.12, hy - 0.42, 0.28), (hx - 0.05, hy + 0.05, 0.0), 35)
    else:
        shot('S5_cold_dawn', (0.2, -2.6, 1.15), (-0.2, 1.4, 0.0), 30)
        shot('S6_cold_dawn_low', (-0.12, -0.75, 0.1), (-0.4, 0.4, 0.06), 30)
else:
    C = field.build_cutaway()
    for o in bpy.data.objects:
        if o.name.startswith('savhill') or o.name.startswith('hill'): pass
    set_rest(h, (-0.33, C['face_y'] + 0.08, -0.418), math.radians(180)); set_expression(h, 'happy')
    shot('S7_burrow_cutaway', (0.0, -1.55, -0.12), (0.0, 0.0, -0.33), 35)
    shot('S8_pantry_close', (-0.38, -0.62, -0.3), (-0.4, 0.0, -0.38), 40)
for i, (fn, loc, tgt, lens) in enumerate(V):
    f = 10 + i; cd.lens = lens; cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
key_outlines(range(10, 10 + len(V)), px=2.6)
for i, (fn, *_r) in enumerate(V):
    sc.frame_set(10 + i); sc.render.filepath = os.path.join(OUT, fn + '.png'); bpy.ops.render.render(write_still=True); print('TILE', fn, flush=True)
print('SETS DONE', flush=True)
