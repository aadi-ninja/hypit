# quick character tests: fox face (snarl), mother side, newborn, kit -> OUT/*.png
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars6 as C, toon2, models
from mathutils import Vector
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
col = bpy.data.collections.new('chars'); sc.collection.children.link(col)
F = C.fox(col)
M = C.rabbit(col, 'mother'); C.pose_rabbit(M, C.MOTHER_SIT); C.place(M, 2.0, 0, 0, math.radians(90))
N = C.rabbit(col, 'newborn'); C.pose_rabbit(N, C.CURL); C.place(N, 3.0, 0, 0, math.radians(90))
K = C.rabbit(col, 'kit'); C.pose_rabbit(K, C.KIT_REST); C.place(K, 3.6, 0, 0, math.radians(90))
sc.frame_set(int(os.environ.get('FF', 500))); C.snarl(F, float(os.environ.get('JAW', 14)))
toon2.render_setup(res=(int(os.environ.get('RES', 600)),) * 2, samples=16, sky_col=(0.66, 0.82, 0.95)); toon2.hard_sun(rot=(math.radians(50), 0, math.radians(-30)))
bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.context.object
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.3, 0.6, 0.12, 1); toon2.toonify(gm); g.data.materials.append(gm)
gp = toon2.ink(col, thickness=3); la = gp.grease_pencil_modifiers[0]; la.silhouette_filtering = 'INDIVIDUAL'; la.use_crease = False
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
def shoot(n, t, d, lens=50):
    t = Vector(t); d = Vector(d); cam.location = t + d; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
fa = F['arm']; hd = fa.matrix_world @ fa.pose.bones['Bip01_Head_022'].head; print('FOXHEAD', hd)
fw = Vector((1, 0, 0)); sd = Vector((0, 1, 0))
shoot('fox_face', hd + fw * 0.06, fw * 0.5 - sd * 0.25 + Vector((0, 0, -0.02)), 60)
shoot('fox_front', hd + fw * 0.06, fw * 0.6 + Vector((0, 0, 0.0)), 60)
lo, hi = models.bbox(F['meshes']); shoot('fox_side', (lo + hi) / 2, (0, -2.6, 0.3))
for nm, R, d in (('mother', M, 1.0), ('newborn', N, 0.45), ('kit', K, 0.6)):
    lo, hi = models.bbox(R['meshes']); c = (lo + hi) / 2
    shoot(nm + '_side', c, (0, -d, d * 0.15))
    shoot(nm + '_3q', c, (d * 0.7, -d * 0.7, d * 0.3))
print('TEST DONE')
