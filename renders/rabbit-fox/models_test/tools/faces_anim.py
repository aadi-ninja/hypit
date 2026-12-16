# Face close-ups (rest pose) + low-res preview mp4 of the model's whole animation, side-on with a follow camera.
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
src, out, tag, headbone = a[0], a[1], a[2], a[3]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'Standard'
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
acts = [x for x in bpy.data.actions if x.frame_range[1] > 1 and x.name.endswith('_' + arm.name)]
best = max(acts, key=lambda x: x.frame_range[1]); pref = best.name[:-(len(arm.name) + 1)]
for o in bpy.data.objects:
    x = bpy.data.actions.get('%s_%s' % (pref, o.name))
    if x: o.animation_data_create(); o.animation_data.action = x

if os.environ.get('FURFIX'):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs or not bs.inputs['Alpha'].is_linked: continue
        src = bs.inputs['Alpha'].links[0].from_socket
        mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'GREATER_THAN'; mth.inputs[1].default_value = float(os.environ.get('FURFIX'))
        nt.links.new(src, mth.inputs[0]); nt.links.new(mth.outputs[0], bs.inputs['Alpha'])
        m.surface_render_method = 'DITHERED'; print('FURFIX', m.name)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.85, 0.95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), 0, math.radians(-30)); sc.collection.objects.link(so)
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
def head(): return arm.matrix_world @ arm.pose.bones[headbone].head
def nose_dir():
    pb = arm.pose.bones[headbone]; return (arm.matrix_world.to_3x3() @ (pb.tail - pb.head)).normalized()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get(); sc.frame_set(int(os.environ.get('FACEF', '0')))
lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
for m in meshes:
    e = m.evaluated_get(bpy.context.evaluated_depsgraph_get())
    for v in e.to_mesh().vertices:
        p = e.matrix_world @ v.co; lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    e.to_mesh_clear()
L = max(hi - lo); print('L', L, 'head', head())
bpy.ops.mesh.primitive_plane_add(size=L * 40, location=((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z)); g = bpy.context.object
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.35, 0.6, 0.22, 1); g.data.materials.append(gm)
sc.render.resolution_x = sc.render.resolution_y = 1024
fwd_axis = Vector((1, 0, 0)) if (hi - lo).x > (hi - lo).y else Vector((0, 1, 0))
# which end is the head: sign of head relative to centre
cen = (lo + hi) / 2; sgn = 1 if (head() - cen).dot(fwd_axis) > 0 else -1; F = fwd_axis * sgn
up = Vector((0, 0, 1)); S = F.cross(up)
h = head() + F * L * 0.06; KF = float(os.environ.get('FACEK', '1'))
for nm, d, k in (('face_front', F, 0.32), ('face_threeq', (F + S * 0.9).normalized(), 0.32), ('face_side', S, 0.32), ('face_threeq_low', (F - S * 0.9 + up * -0.15).normalized(), 0.3)):
    cd.lens = 50; cam.location = h + d * L * k * KF + up * L * 0.03; cam.rotation_euler = (h - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, tag + '_' + nm + '.png'); bpy.ops.render.render(write_still=True)
if os.environ.get('FACEONLY'): sys.exit(0)
# preview of whole animation (side-on follow), 540x960
s, e = [int(v) for v in best.frame_range]; sc.frame_start, sc.frame_end = s, e
sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.eevee.taa_render_samples = 8; sc.render.fps = int(os.environ.get('FPS', '30'))
cd.lens = 35
for f in range(s, e + 1, 2):
    sc.frame_set(f); c = arm.matrix_world @ arm.pose.bones[os.environ.get('ROOTB', headbone)].head
    tgt = Vector((c.x, c.y, lo.z + L * 0.22))
    cam.location = tgt + S * (-L * 2.4) + up * L * 0.25; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
sc.render.image_settings.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'MEDIUM'
sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
sc.render.filepath = os.path.join(out, tag + '_anim_preview_'); bpy.ops.render.render(animation=True)
print('DONE', s, e)
