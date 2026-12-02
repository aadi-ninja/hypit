# Foot lock for Mum's bolt (1.9-7.6 s): a hoof that touches the ground stays where it touched down until it lifts
# (the IK target is moved by the opposite of the hoof's drift); the correction eases out over 6 frames after lift-off.
#   blender -b film_p.blend --python footlock_v3f.py -- [save]
import bpy, sys
from mathutils import Vector as V3
SAVE = 'save' in sys.argv
sc = bpy.context.scene; O = bpy.data.objects; mum = O['mum_rig']
CH = ('mum', 'kid', 'leopard', 'wolf', 'goat2')
def F(t): return int(round(t * 60)) + 1
def gz(p, dg):
    o = p + V3((0, 0, 0.3))
    for _ in range(25):
        h = sc.ray_cast(dg, o, V3((0, 0, -1)), distance=1.0)
        if not h[0]: return None
        n = h[4].name.lower()
        if n.startswith(CH) or h[4].get('kind') == 'fx' or any(k in n for k in ('grass', 'flower', 'pebble', 'tuft', 'grit', 'mist', 'cloud', 'dust')): o = h[1] - V3((0, 0, 1e-4)); continue
        return h[1].z
    return None
LEG = {'FL': 'fpL', 'FR': 'fpR', 'HL': 'hpL', 'HR': 'hpR'}
HOOF = {ln: [o for o in mum.children if o.name.startswith('mum_hoof') and not o.name.startswith('mum_hoof_pad') and o.parent_bone == b][0] for ln, b in LEG.items()}
FC = {ln: sorted([c for c in O['mum_ik_' + ln].animation_data.action.fcurves if c.data_path == 'location'], key=lambda c: c.array_index) for ln in LEG}
_r = [x for x in sys.argv[sys.argv.index('--') + 1:] if '-' in x and x[0].isdigit()] if '--' in sys.argv else []
A, B = (F(float(_r[0].split('-')[0])), F(float(_r[0].split('-')[1]))) if _r else (F(1.9), F(7.6))
state = {ln: dict(anchor=None, corr=V3((0, 0, 0)), n=0, rel=0) for ln in LEG}
moved = 0
for f in range(A, B + 1):
    sc.frame_set(f)
    for ln in LEG:
        st = state[ln]; cx, cy = FC[ln][0], FC[ln][1]
        bx, by = cx.evaluate(f), cy.evaluate(f)
        # apply the running correction first, then measure
        O['mum_ik_' + ln].location.x = bx + st['corr'].x; O['mum_ik_' + ln].location.y = by + st['corr'].y
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        h = HOOF[ln]; q = min((h.matrix_world @ v.co for v in list(h.data.vertices)[::20]), key=lambda v: v.z); g = gz(q, dg)
        on = g is not None and q.z - g < 0.015
        if on and st['anchor'] is not None and st['n'] < 30:
            d = st['anchor'] - q; d.z = 0
            if d.length < 0.12: st['corr'] = st['corr'] + d; st['n'] += 1
            else: st['anchor'] = q.copy(); st['n'] = 0
        elif on:
            st['anchor'] = q.copy(); st['n'] = 0
        else:
            st['anchor'] = None; st['corr'] = st['corr'] * 0.65                    # ease the correction out during the swing
        if st['corr'].length > 1e-5:
            cx.keyframe_points.insert(f, bx + st['corr'].x, options={'REPLACE', 'FAST'}); cy.keyframe_points.insert(f, by + st['corr'].y, options={'REPLACE', 'FAST'}); moved += 1
for ln in LEG:
    for c in FC[ln]: c.update()
print('FOOTLOCK keys', moved)
if SAVE: bpy.ops.wm.save_mainfile(); print('SAVED')
