# v9 quick set stills (no film build): blender -b --factory-startup --python set_stills.py -- <out dir>
import bpy, sys, math
import os
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(R, 'archer-fish', 'src'), os.path.join(R, 'library'), os.path.join(R, 'beaver-v3', 'src')]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import chars, common, sky, set as S, lib3
from mathutils import Vector
lib3.ink_mat('#0b0b0d')
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
sc.eevee.use_shadows = True
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = math.radians(8)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), math.radians(12), math.radians(-28)); sc.collection.objects.link(so)
sky.build('world'); sky.set_state('day')
W = S.build()
fish = chars.archer_fish('fish'); fish.location = (-0.85, 0.45, -0.25)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = int(os.environ.get('PCT', 50)); sc.eevee.taa_render_samples = int(os.environ.get('SMP', 16))
sc.render.image_settings.file_format = 'JPEG'
out = sys.argv[sys.argv.index('--') + 1]
sc.eevee.volumetric_start = 0.05; sc.eevee.volumetric_end = 12.0; sc.eevee.volumetric_tile_size = '4'; sc.eevee.volumetric_samples = 64
views = {'a_first': ((0.40, -2.15, 0.72), (0.10, 0.60, 0.25), 24), 'b_low': ((0.3, -1.4, 0.15), (0.2, 1.0, 0.6), 18), 'c_tunnel': ((0.2, -3.0, 0.25), (0.2, 3.0, 0.5), 20), 'd_under_up': ((0.1, 0.0, -0.35), (0.1, 0.6, 0.4), 16), 'e_under': ((-0.6, 0.0, -0.22), (-0.85, 0.45, -0.25), 30)}
for k, (l, t, lens) in views.items():
    cam.location = l; cam.rotation_euler = (Vector(t) - Vector(l)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    sc.render.filepath = '%s/%s.jpg' % (out, k); bpy.ops.render.render(write_still=True)
