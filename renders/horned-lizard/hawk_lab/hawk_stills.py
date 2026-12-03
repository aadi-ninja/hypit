# Hawk test stills in the real film look (aadi 2026-12-03: 'the hawk is trash' -> rebuild with layered feathers).
# Stage 1 (background): swap the film's hawk for a fresh LOOK_B ferruginous hawk on the same perch, apply look B,
# key one camera per still and save a lab .blend:
#   blender -b <film.blend> --factory-startup --python hawk_stills.py -- <lab.blend> [perch_frame]
# Stage 2 (UI, GPU): render the stills exactly like the film (EEVEE viewport):
#   blender <lab.blend> --python ../../beaver-v3/final/render_vp.py -- --frames 1,2,3,4,5,6 --out <dir> --samples 16
# Frames: 1 face 3/4 close, 2 face profile close, 3 perched 3/4, 4 perched side, 5 perched front, 6/7 flight below/above,
#         8/9 wing joint close below/above, 10/11 mid-flap (wings up) below/above, 12/13 mid-flap (wings down) below/above, 14 face front, 15 face from below
import bpy, os, sys, math
os.environ['LOOK_B'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(HERE, '..', 'src')); sys.path.insert(0, SRC)
import chars                                         # library, rigs, motion on sys.path (bird reads LOOK_B at import)
import bird, look_b
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]; OUT = argv[0]; PF = int(argv[1]) if len(argv) > 1 else 35
sc = bpy.context.scene; sc.frame_set(PF)
old = bpy.data.objects['hawk_root']; M0 = old.matrix_world.copy(); loc0 = M0.translation.copy(); head0 = M0.to_euler().z
GF = int(argv[2]) if len(argv) > 2 else 0          # >0: stand on open ground where the lizard is at frame GF (no branches in the close-ups)
if GF:
    sc.frame_set(GF); lz = bpy.data.objects['lizard_rig'].matrix_world.translation.copy() + Vector((0.0, 0.0, 0.0))
    dg = bpy.context.evaluated_depsgraph_get(); hit, hp, *_ = sc.ray_cast(dg, lz + Vector((0, 0, 5)), Vector((0, 0, -1)))
    loc0 = Vector((lz.x, lz.y, (hp.z if hit else lz.z) + 0.185)); sc.frame_set(PF)
# old hawk, its materials, and the lizard out of the way
for o in [old] + list(old.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials):
    if m.users == 0 and (m.name.startswith('hawk') or m.name.startswith('zone_hawk')): bpy.data.materials.remove(m)
for r in ('lizard_rig', 'lizard'):
    R = bpy.data.objects.get(r)
    if R:
        for o in [R] + list(R.children_recursive): o.hide_render = True; o.hide_viewport = True
hk = bird.build('ferruginous_hawk', name='hawk')
P = bird.parts(hk)
# perched on the old perch (frames 1-5), flying 1.6 m above it (frame 6)
for f in (1, 2, 3, 4, 5, 14, 15): bird.pose(hk, f, tuple(loc0), heading=head0, legs=1.0, spread=0.0, grip=0.15, look=(0.0, 0.0), fan=0.3)
fly = loc0 + Vector((0, 0, 1.6))
for f in (6, 7, 8, 9): bird.pose(hk, f, tuple(fly), heading=head0, pitch=0.05, flap=0.0, amp=0.0, spread=1.0, legs=0.0, fan=0.8)
for f, ph in ((10, 0.25), (11, 0.25), (12, 0.75), (13, 0.75)):   # mid-flap, wings up / wings down (aadi: no seam at the joint at any flap angle)
    bird.pose(hk, f, tuple(fly), heading=head0, pitch=0.05, flap=ph, amp=0.8, spread=1.0, legs=0.0, fan=0.8)
for fc in hk.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
look_b.apply(roots=('hawk_root',), cool=(0.88, 0.92, 1.08), inner=0.9, smooth_skip=('_talon', '_claw', '_beak'))
# cameras: one keyed camera, aimed at the head or the body per frame
cam = bpy.data.objects.new('hawk_lab_cam', bpy.data.cameras.new('hawk_lab_cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.clip_start = 0.01; cam.data.sensor_fit = 'AUTO'
def aim(f, target, yaw, dist, elev=0.10, lens=50):
    d = Vector((math.cos(head0 + yaw) * math.cos(elev), math.sin(head0 + yaw) * math.cos(elev), math.sin(elev)))
    cam.location = target + d * dist; cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
def wpos(name, f):
    sc.frame_set(f); return bpy.data.objects[name].matrix_world.translation.copy()
for f in range(1, 16):
    sc.frame_set(f); hd = P['neck'].matrix_world @ Vector((0.045, 0, 0.03)); bd = hk.matrix_world @ Vector((0.02, 0, -0.03))
    if f == 1: aim(f, hd, 0.75, 0.62, 0.08, 60)          # face 3/4 close
    if f == 2: aim(f, hd, 1.57, 0.58, 0.04, 60)          # face profile
    if f == 3: aim(f, bd, 0.70, 1.05, 0.12)              # perched 3/4
    if f == 4: aim(f, bd, 1.57, 1.10, 0.08)              # perched side
    if f == 5: aim(f, bd, 0.05, 1.05, 0.10)              # perched front
    if f == 6: aim(f, bd, 0.90, 1.55, -0.80, 32)         # flight from below (underwing)
    if f == 7: aim(f, bd, 2.20, 1.55, 0.85, 32)          # flight from above (coverts, primaries)
    wj = bpy.data.objects['hawk_wrist_L'].matrix_world.translation.copy()
    if f == 8: aim(f, wj, 0.90, 0.70, -0.85, 40)         # wing joint close, from below
    if f == 9: aim(f, wj, 2.20, 0.70, 0.90, 40)          # wing joint close, from above
    if f in (10, 12): aim(f, bd, 0.90, 1.55, -0.80, 32)  # mid-flap from below
    if f in (11, 13): aim(f, bd, 2.20, 1.55, 0.85, 32)   # mid-flap from above
    if f == 14: aim(f, hd, 0.02, 0.58, 0.06, 60)         # face front close (beak, lower jaw)
    if f == 15: aim(f, hd, 0.70, 0.50, -0.55, 60)        # face from low below (lower jaw)
for fc in cam.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_start, sc.frame_end = 1, 15
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('HAWK LAB SAVED', OUT, 'perch', tuple(round(v, 3) for v in loc0), flush=True)
