# 30.3-32.0 s, after planting: (a) where the HL dewclaws lifted off, flatten the pastern (hock down, hoof rocked so the
# sole stays on the rock, >= 0) until they touch again; (b) hide grit bits that fly within 0.9 m of the lens.
import bpy, sys, json, math, os
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
exec(open(os.path.join(r'C:/Users/Mohith Raj/Downloads/renders/hypit/renders/mountain-goats/v2', 'plant_v3c.py')).read().split('rep = {}')[0])
HP = {'HL': mum.pose.bones['hpL'], 'HR': mum.pose.bones['hpR']}
sc.frame_set(F(31.0)); SIGN = {}
for ln in HP:
    r0 = HP[ln].rotation_euler.x; HP[ln].rotation_euler.x = r0 + 0.2; bpy.context.view_layer.update(); a = hoofgap(ln)
    HP[ln].rotation_euler.x = r0 - 0.2; bpy.context.view_layer.update(); b = hoofgap(ln); HP[ln].rotation_euler.x = r0; SIGN[ln] = 1 if a > b else -1
rep = {}
for ln in HP:
    ik = LEGS[ln][0]; cz = fc(ik, 'location', 2); cr = fc(mum, 'pose.bones["%s"].rotation_euler' % HP[ln].name, 0); H = []; D = []
    for f in range(A, B + 1):
        sc.frame_set(f); bpy.context.view_layer.update(); hg = hoofgap(ln); dg = dewgap(ln)
        if hg > 0.02 or dg > 0.08: continue
        z = cz.evaluate(f); r = cr.evaluate(f)
        for _ in range(4):
            if dg <= 0.0005 and hg >= -0.002: break
            if dg > 0.0005: z -= dg + 0.002; ik.location.z = z; bpy.context.view_layer.update(); hg = hoofgap(ln)
            k = 0
            while hg < -0.002 and k < 4:
                r += SIGN[ln] * min(0.5, math.asin(min(1.0, (-hg + 0.002) / 0.06))); HP[ln].rotation_euler.x = r; bpy.context.view_layer.update(); hg = hoofgap(ln); k += 1
            dg = dewgap(ln)
        cz.keyframe_points.insert(f, z, options={'REPLACE', 'FAST'}); cr.keyframe_points.insert(f, r, options={'REPLACE', 'FAST'}); H.append(hg); D.append(dg)
    cz.update(); cr.update()
    rep[ln] = dict(frames=len(H), hoof_mm=(round(min(H) * 1000, 1), round(max(H) * 1000, 1)) if H else None, dew_mm=(round(min(D) * 1000, 1), round(max(D) * 1000, 1)) if D else None)
print('PLANT2', json.dumps(rep))
hid = 0
for o in [o for o in O if o.name.split('.')[0] == 'grit']:
    near = False
    for f in range(A, B + 1, 3):
        sc.frame_set(f)
        if (o.matrix_world.translation - cam.matrix_world.translation).length < 0.9: near = True; break
    if near:
        for f, v in ((A - 3, True), (B + 3, False)):
            o.hide_render = o.hide_viewport = v; o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        hid += 1
print('GRIT hidden near lens', hid)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
