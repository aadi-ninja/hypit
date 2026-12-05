# Termite animatic v003b: two one-frame glitches found by the laptop flash scan (applied on top of the v003 blend).
#   - dig crumbs flicked out of the hole flew right past the lens (navy ink hexagons over the top third, frames 23-24, 77-78):
#     the crumbs are removed (the dig still shows the crumb ring and the moving legs/head)
#   - the spit/poop bits flew in from too far and crossed the lens at 26.5 s: they now start right next to the ball
#   blender -b V3/anim.blend --python patch_v3b.py -- V3/anim.blend   (then re-render 1-140, 770-830, 4480-4551)
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
for o in bpy.data.objects:
    if o.name.startswith('sflick'):
        o.animation_data_clear(); o.hide_render = o.hide_viewport = True
for n in ('ing_spit', 'ing_poop'):
    o = bpy.data.objects[n]; fcs = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'location']
    for fc in fcs:
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        # keys: hidden, start (a), jaw, hidden -> pull the start key 80% of the way to the jaw key
        for i in range(len(kps) - 1):
            a, b = kps[i], kps[i + 1]
            if abs(a.co.y) < 4 and abs(b.co.y) < 4 and b.co.x - a.co.x > 5:
                a.co.y = a.co.y + (b.co.y - a.co.y) * 0.8; a.handle_left.y = a.handle_right.y = a.co.y
        fc.update()
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED B', argv[0], flush=True)
