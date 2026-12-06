# v5a patch on the BUILT v5 film.blend (no rebuild). From the cloud check of ec5f2a3:
#  A) the moved door (x = -23) sat over a hole in the set: nothing covered x -29.9..-18, y -16..5 (the 8 m deep 'under' slab
#     showed as a trench, and the sky through the gap at the ending). A ground slab in the ground's own material fills it.
#  B) the bite shots (93.40-95.10, 98.08-101.56 s) were blocked by the dingo's body: both are re-shot from beside the door
#     (east, in line with the mouth) so the jaws ON her butt read; clean cuts in and out of them.
#  C) ink widths re-keyed every frame in the changed windows.
# usage: blender -b film.blend --python patch_v5a.py   (saves in place)
import bpy, math
from mathutils import Vector as V
sc = bpy.context.scene; cam = sc.camera; cd = cam.data; FPS = sc.render.fps; NF = sc.frame_end
F = lambda t: int(round(t * FPS)) + 1
# ---- A
GM = bpy.data.materials['wood_floor']
me = bpy.data.meshes.new('gap_floor'); x0, x1, y0, y1, z0, z1 = -30.0, -17.9, -16.0, 5.0, -0.3, -0.003
vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
me.from_pydata(vs, [], fs); me.materials.append(GM); ob = bpy.data.objects.new('gap_floor', me); sc.collection.objects.link(ob)
print('PATCH v5a A: gap floor added', flush=True)
# ---- B
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.lower().startswith('wom')][0]
sc.frame_set(F(100.0)); BX, BY = rig.matrix_world.translation.x, rig.matrix_world.translation.y   # braced: origin = PLUG = (BX, BY)
MO = BY - 0.47
print('PATCH v5a B: BX %.3f BY %.3f' % (BX, BY), flush=True)
def sm1(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def look(loc, tg): return (V(tg) - V(loc)).to_track_quat('-Z', 'Y').to_euler('XYZ')
def grab(f): sc.frame_set(f); return cam.location.copy(), cam.rotation_euler.copy(), cd.lens
def put(f, loc, rot, ln):
    cam.location, cam.rotation_euler, cd.lens = V(loc), rot, ln
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
SHOTS = [(93.40, 95.10, (BX + 0.6, MO - 0.8, 0.3), (BX, MO - 0.02, 0.25), 30, (BX + 0.52, MO - 0.7, 0.29), (BX, MO - 0.02, 0.25), 32),     # front-right: jaws ON the butt in the door
         (98.08, 101.56, (BX - 0.6, MO - 0.78, 0.3), (BX, MO - 0.02, 0.25), 32, (BX - 0.52, MO - 0.68, 0.29), (BX, MO - 0.02, 0.25), 34)]   # front-left: the teeth skid off
G = 0.46; REKEY = set()
for t0, t1, la, ta, l0, lb, tb, l1 in SHOTS:
    hold_in = grab(F(t0 - G) - 1); hold_out = grab(F(t1 + G) + 1)
    for f in range(F(t0 - G), F(t0)): put(f, *hold_in)
    prev = None
    for f in range(F(t0), F(t1)):
        k = sm1(((f - 1) / FPS - t0) / (t1 - t0)); loc = V(la).lerp(V(lb), k); tg = V(ta).lerp(V(tb), k)
        e = (tg - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev is not None else look(loc, tg); prev = e
        put(f, loc, e, l0 + (l1 - l0) * k)
    for f in range(F(t1), F(t1 + G) + 1): put(f, *hold_out)
    REKEY.update(range(F(t0 - G) - 2, F(t1 + G) + 3))
    print('PATCH v5a B: re-shot %.2f-%.2f s' % (t0, t1), flush=True)
# the claws shot (149.42-150.44) TRACKS the paw: the dingo starts walking at 150.3 and a fixed camera was left on bare dirt
din = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.lower().startswith('din')][0]
sc.frame_set(F(148.0)); hd = din.matrix_world.to_euler('XYZ').z; fw = V((math.cos(hd), math.sin(hd), 0)); sd_ = V((-math.sin(hd), math.cos(hd), 0))
t0, t1 = 149.42, 150.44; hold_out = grab(F(t1 + G) + 1); prev = None
for f in range(F(t0), F(t1)):
    sc.frame_set(f); pb = din.pose.bones['fpL']; c = din.matrix_world @ pb.tail; k = sm1(((f - 1) / FPS - t0) / (t1 - t0))
    loc = c + (fw * 0.5 - sd_ * 0.45 + V((0, 0, 0.07))).lerp(fw * 0.44 - sd_ * 0.4 + V((0, 0, 0.06)), k); tg = c + V((0, 0, 0.08))
    e = (tg - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev is not None else look(loc, tg); prev = e
    put(f, loc, e, 30 + 2 * k)
for f in range(F(t1), F(t1 + G) + 1): put(f, *hold_out)
REKEY.update(range(F(t0) - 2, F(t1 + G) + 3)); print('PATCH v5a B: claws shot tracks the paw', flush=True)
for fc in list(cam.animation_data.action.fcurves) + list(cd.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ---- C
inkobs = [o for o in sc.objects if o.type == 'MESH' and 'ink' in o.modifiers and not o.hide_render]
resx = max(sc.render.resolution_x, sc.render.resolution_y); bb = {}
for o in inkobs:
    if not (o.parent is not None and o.parent.type == 'ARMATURE') and not o.animation_data:
        W = [o.matrix_world @ V(c) for c in o.bound_box]; bb[o.name] = ([min(v[i] for v in W) for i in range(3)], [max(v[i] for v in W) for i in range(3)])
for f in sorted(REKEY):
    sc.frame_set(f); cw = cam.matrix_world.translation; lens = cd.lens; sw = cd.sensor_width
    for o in inkobs:
        if o.parent is not None and o.parent.type == 'ARMATURE': d = (o.parent.matrix_world.translation - cw).length
        else:
            if o.name in bb: lo, hi = bb[o.name]
            else:
                W = [o.matrix_world @ V(c) for c in o.bound_box]; lo, hi = [min(v[i] for v in W) for i in range(3)], [max(v[i] for v in W) for i in range(3)]
            q = V([min(max(cw[i], lo[i]), hi[i]) for i in range(3)]); d = max((q - cw).length, 1.0)
        m = o.modifiers['ink']; m.thickness = o.get('ink_px', 3.0) * d * sw / lens / resx / max(max(o.matrix_world.to_scale()), 1e-6); m.keyframe_insert('thickness', frame=f)
print('PATCH v5a C: ink re-keyed on %d frames x %d objects' % (len(REKEY), len(inkobs)), flush=True)
print('PATCH v5a done', flush=True)
bpy.ops.wm.save_mainfile()
