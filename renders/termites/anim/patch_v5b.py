# Termite animatic v005b (on the built v005 blend): the soil pile in front of the brick-rolling close-up (25.3-30.0 s) sat
# between the camera and the worker and showed only as empty ink circles; it is hidden while the camera is inside it.
#   blender -b V5/anim.blend --python patch_v5b.py -- V5/anim.blend   (then re-render frames 760-901, post as usual)
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
def F(t): return int(round(t * 30)) + 1
n = 0
for o in bpy.data.objects:
    if not o.name.startswith('wpile'): continue
    for f, h in ((F(25.3) - 1, False), (F(25.3), True), (F(30.0), False)):
        o.hide_render = h; o.keyframe_insert('hide_render', frame=f); o.hide_viewport = h; o.keyframe_insert('hide_viewport', frame=f)
    n += 1
print('HID', n, 'pile objects', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED V5B', argv[0], flush=True)
