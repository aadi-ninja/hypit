# v6a patch on the BUILT v6 film.blend (runs in ~5 min, no rebuild). From the cloud stills of the v6 build:
#  A) the midday sun's ball was too small inside its rays (scale set to k instead of 2.6 k): ball radius back to 2.6/6.4 of the ray ring
#  B) black blobs: the ink width of things that grow from nothing (dust puffs, the joey popping out, jelly bean...) is keyed as
#     px * distance / scale, so a key taken while the thing was tiny is huge and paints a black shell once it has grown
#     (a dust puff became a 1 m black blob behind the dingo at 60.8 s). Those keys are capped at the width it has at full size.
# usage: blender -b film.blend --python patch_v6a.py   (saves in place)
import bpy
sc = bpy.context.scene
sun = bpy.data.objects.get('big_sun'); rays = bpy.data.objects.get('sun_rays')
if sun and rays:
    k = rays.scale[0]; sun.scale = (2.6 * k,) * 3
    print('PATCH v6a A: sun ball radius %.1f' % (2.6 * k), flush=True)
def has_s(o):
    while o is not None:
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == 'scale' for fc in ad.action.fcurves): return True
        o = o.parent
    return False
def full_scale(o):
    k = 1.0
    while o is not None:
        ad = o.animation_data; fs = [fc for fc in ad.action.fcurves if fc.data_path == 'scale'] if ad and ad.action else []
        k *= max(kp.co[1] for fc in fs for kp in fc.keyframe_points) if fs else max(o.scale)
        o = o.parent
    return k
OB = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or 'ink' not in o.modifiers or not has_s(o): continue
    ad = o.animation_data; fc = ad.action.fcurves.find('modifiers["ink"].thickness') if ad and ad.action else None
    if fc: OB[o.name] = fc
frames = sorted(set(int(kp.co[0]) for fc in OB.values() for kp in fc.keyframe_points))
S = {n: {} for n in OB}
for f in frames:
    sc.frame_set(f)
    for n, fc in OB.items():
        o = bpy.data.objects[n]
        if not o.hide_render: S[n][f] = max(o.matrix_world.to_scale())     # only frames where it is seen (hidden ones sit at scale 1)
nk = 0
for n, fc in OB.items():
    if not S[n]: continue
    full = full_scale(bpy.data.objects[n])                           # its scale when fully grown (from the scale keys up the parent chain)
    if full <= 0: continue
    if n.startswith('puff'):                                        # dust puffs: one fixed thin outline (~4 mm at full size), no keys
        o = bpy.data.objects[n]; o.animation_data.action.fcurves.remove(fc); o.modifiers['ink'].thickness = 0.004 / full; nk += 1; continue
    vis = []
    for kp in fc.keyframe_points:
        f = int(kp.co[0]); s = S[n].get(f)
        if s is None: continue
        if s < full: kp.co[1] *= max(s, 1e-9) / full; nk += 1
        vis.append((f, kp.co[1]))
    for kp in fc.keyframe_points:                                   # hidden keys take the nearest seen key's width (no ramp from a huge value)
        f = int(kp.co[0])
        if f not in S[n] and vis: kp.co[1] = min(vis, key=lambda q: abs(q[0] - f))[1]
    for kp in fc.keyframe_points: kp.handle_left[1] = kp.handle_right[1] = kp.co[1]
    fc.update()
print('PATCH v6a B: %d ink keys capped on %d growing objects' % (nk, len(OB)), flush=True)
sc.frame_set(1); bpy.ops.wm.save_mainfile(); print('PATCH v6a done', flush=True)
