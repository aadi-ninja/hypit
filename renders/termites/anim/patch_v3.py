# Termite animatic v002 -> v003 without a rebuild (the laptop build takes 30 min). Same changes as anim.py @ v003:
#   camera off the tongue's axis at 44.87/45.25 s, aardvark hidden after it walks off (59.7 s), giraffe beside the tower
#   (same depth, so the taller tower reads), breathing arrows no longer scaled about the world origin.
#   blender -b V2/anim.blend --python patch_v3.py -- V3/anim.blend V2/anim_overlays.json V3/anim_overlays.json
# Then re-render only frames 1347-1400, 1792-2962 and 3411-4188 (everything else is unchanged).
import bpy, json, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:]
OUTB, OVIN, OVOUT = argv[0], argv[1], argv[2]
FPS = 30
def F(t): return int(round(t * FPS)) + 1
sc = bpy.context.scene; cam = sc.camera
# 1. camera keys
for fc in cam.animation_data.action.fcurves:
    if fc.data_path != 'location': continue
    for kp in fc.keyframe_points:
        f = int(round(kp.co.x)); d = 0.0
        if f in (F(44.87), F(45.25)):
            d = 0.55 if fc.array_index == 0 else ((0.35 if f == F(44.87) else 0.3) if fc.array_index == 2 else 0.0)
        if d:
            kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d
    fc.update()
# 2. aardvark (first one) hidden after it walks off
av = bpy.data.objects['aardvark_rig'] if 'aardvark_rig' in bpy.data.objects else [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('aardvark') and not o.name.startswith('aardvark2')][0]
for o in [av] + list(av.children_recursive):
    if not (o.animation_data and o.animation_data.action): o.animation_data_create(); o.animation_data.action = o.animation_data.action or bpy.data.actions.new(o.name + '_vis')
    for path in ('hide_render', 'hide_viewport'):
        fc = o.animation_data.action.fcurves.find(path)
        if fc:
            for kp in fc.keyframe_points:
                if kp.co.x >= F(59.7): kp.co.y = 1.0
        setattr(o, path, True); o.keyframe_insert(path, frame=F(59.7))
# 3. giraffe beside the tower: translate the rig and its IK targets by (0.7, 3.0)
gf = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('giraffe')][0]
meta = json.loads(gf['rigmeta']); movers = [gf] + [bpy.data.objects[n] for n in meta['ik'].values()]
D = (0.7, 3.0)
for o in movers:
    fcs = [fc for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []) if fc.data_path == 'location' and fc.array_index < 2]
    if fcs:
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.co.y += D[fc.array_index]; kp.handle_left.y += D[fc.array_index]; kp.handle_right.y += D[fc.array_index]
            fc.update()
    else:
        o.location.x += D[0]; o.location.y += D[1]
# 4. breathing arrows: drop the scale keys (they scaled the arrows about the world origin)
for o in bpy.data.objects:
    if o.name.startswith(('hot', 'cool')) and o.type == 'MESH' and o.animation_data and o.animation_data.action:
        fc = o.animation_data.action.fcurves.find('scale', index=0)
        for i in range(3):
            fc = o.animation_data.action.fcurves.find('scale', index=i)
            if fc: o.animation_data.action.fcurves.remove(fc)
        if o.name.endswith('_h'):
            r = 0.08 if o.name.startswith('hot') else 0.045; o.scale = (r * 2.4, r * 2.4, 0.16)
        else: o.scale = (1, 1, 1)

# 6. tongue ahead of the camera through the tunnel: tip at the hole as the camera reaches it
from mathutils import Euler
tg = bpy.data.objects['tongue']; L = 13.0
for t, out in ((44.87, 4.0), (45.25, 6.8)):
    tg.location.x = -L + out; tg.keyframe_insert('location', index=0, frame=F(t))
# 7. camera keys: through the middle of the hole at 45.5; the claw beats closer to the vault top
def setkey(t, loc, tgt, lens=None):
    f = F(t); sc.frame_set(f); prev = cam.rotation_euler.copy()
    loc = Vector(loc); q = (Vector(tgt) - loc).to_track_quat('-Z', 'Y'); e = q.to_euler('XYZ', prev)
    cam.location = loc; cam.rotation_euler = e; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
BX = 1512.0
setkey(45.55, (BX + 0.2, 1.0, 1.05), (BX - 1.2, -0.6, 0.35))
Xr = 900.0
setkey(136.2, (Xr - 0.2, -3.2, 3.2), (Xr - 0.3, 2.8, 2.6), 28)
setkey(138.0, (Xr + 0.6, -2.6, 2.9), (Xr - 0.3, 2.8, 2.5), 28)
# 8. the second aardvark is on screen in the cut set from 113.7 s (its first key hid it before it dug in)
av2 = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('aardvark2')][0]
for o in [av2] + list(av2.children_recursive):
    if not (o.animation_data and o.animation_data.action): continue
    for path in ('hide_render', 'hide_viewport'):
        fc = o.animation_data.action.fcurves.find(path)
        if not fc: continue
        for kp in list(fc.keyframe_points):
            if F(113.73) <= kp.co.x < F(129.3): fc.keyframe_points.remove(kp)
        setattr(o, path, False); o.keyframe_insert(path, frame=F(113.73))
        setattr(o, path, True); o.keyframe_insert(path, frame=F(129.3))
# 9. the little water pools at the bottom of the wells were caught by the wells' grow-in (huge blue blobs): hide them
for o in bpy.data.objects:
    if o.name.startswith('wellwater'):
        if o.animation_data: o.animation_data_clear()
        o.hide_render = o.hide_viewport = True

# 5. overlays: re-project the signs the changes touch
OV = json.load(open(OVIN))
for sg in OV['signs']:
    redo = False
    if sg['kind'] == 'measure' and sg.get('text') == 'giraffe':
        sg['a'] = [6.0, 0.6, 0.0]; sg['b'] = [6.0, 0.6, 5.0]; redo = True
    if ((sg['t0'] < 46.0 and sg['t1'] > 44.8) or (sg['t0'] < 139.6 and sg['t1'] > 135.0)) and not any(k in sg for k in ('bonefixed',)): redo = redo or any(k in sg for k in ('a', 'b', 'at'))
    if not redo: continue
    for f in range(F(sg['t0']) - 1, F(sg['t1']) + 1):
        t = (f - 1) / FPS
        if not (sg['t0'] - 0.01 <= t <= sg['t1']): continue
        sc.frame_set(f); d = {}
        for k in ('a', 'b', 'at'):
            if k in sg:
                v = world_to_camera_view(sc, cam, Vector(sg[k])); d[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
        sg['frames'][str(f)] = d
os.makedirs(os.path.dirname(OVOUT) or ".", exist_ok=True); json.dump(OV, open(OVOUT, "w"))
os.makedirs(os.path.dirname(OUTB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print('PATCHED', OUTB, flush=True)
