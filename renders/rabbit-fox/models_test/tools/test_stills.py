# Test stills of an imported GLB: rest look from 4 angles + face, plus frames sampled from its animation.
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
src, out, tag = a[0], a[1], a[2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = sc.render.resolution_y = 1024
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
acts = [x for x in bpy.data.actions if x.frame_range[1] > 1]
print('ACTS', [(x.name, tuple(x.frame_range)) for x in acts])
def bbox(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
    for m in meshes:
        e = m.evaluated_get(dg); mw = e.matrix_world
        for v in e.to_mesh().vertices:
            w = mw @ v.co; lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        e.to_mesh_clear()
    return lo, hi
# world + light + ground
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.85, 0.95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(45), 0, math.radians(-30)); sc.collection.objects.link(so)
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
lo, hi = bbox(sc.frame_current)
size = hi - lo; c = (lo + hi) / 2
print('BBOX', tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi), 'size', tuple(round(x, 3) for x in size))
bpy.ops.mesh.primitive_plane_add(size=max(size) * 20, location=(c.x, c.y, lo.z)); g = bpy.context.object
gm = bpy.data.materials.new('g'); gm.diffuse_color = (0.45, 0.7, 0.3, 1); g.data.materials.append(gm)
gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0.35, 0.6, 0.22, 1)
L = max(size)
def shoot(name, direction, f=None, focus=None, dist=1.6, lens=50):
    if f is not None: sc.frame_set(f)
    lo2, hi2 = bbox(sc.frame_current); cc = focus if focus is not None else (lo2 + hi2) / 2
    ext = max(hi2 - lo2) if focus is None else L * 0.35
    d = Vector(direction).normalized(); cd.lens = lens
    cam.location = cc + d * ext * dist * (lens / 50); cam.rotation_euler = (cc - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, tag + '_' + name + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)
# longest horizontal axis = body length
fwd = 'x' if size.x > size.y else 'y'
side = (0, -1, 0.12) if fwd == 'x' else (-1, 0, 0.12)
print('FWD axis', fwd)
f0 = sc.frame_current
shoot('side_a', side, f0); shoot('side_b', tuple(-v if i < 2 else v for i, v in enumerate(side)), f0)
shoot('top', (0.01, 0.01, 1), f0)
for d, nm in (((1, 0, 0.2), 'xpos'), ((-1, 0, 0.2), 'xneg'), ((0, 1, 0.2), 'ypos'), ((0, -1, 0.2), 'yneg')):
    shoot('view_' + nm, d, f0)
if arm and acts:
    armacts = [x for x in acts if x.name.endswith('_'+arm.name)] or acts
    best = max(armacts, key=lambda x: x.frame_range[1]); pref = best.name[:-(len(arm.name)+1)] if best.name.endswith('_'+arm.name) else None
    print('ANIM', best.name, 'prefix', pref)
    for o in bpy.data.objects:
        x = bpy.data.actions.get('%s_%s' % (pref, o.name)) if pref else (best if o == arm else None)
        if x: o.animation_data_create(); o.animation_data.action = x
    s, e = [int(v) for v in best.frame_range]
    sc.frame_start, sc.frame_end = s, e
    n = int(os.environ.get('NSHOT', '12'))
    for i in range(n):
        f = s + int((e - s) * i / n)
        shoot('anim_%03d' % f, side, f, dist=1.8)
