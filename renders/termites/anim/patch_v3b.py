# Termite animatic v003b: two one-frame glitches found by the laptop flash scan (applied on top of the v003 blend).
#   - dig crumbs flicked out of the hole flew right past the lens (navy ink hexagons over the top third, frames 23-24, 77-78):
#     the crumbs are removed (the dig still shows the crumb ring and the moving legs/head)
#   - the spit/poop bits flew in from too far and crossed the lens at 26.5 s: they now start right next to the ball
#   - ink width keys that jump >2x between samples (prop teleporting next to the lens) are held, not blended: that made the
#     navy band at 26.5 s (spit ball's ink hull ~3 m wide for 2 frames)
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
def ink_step_guard():
    # ink width is keyed every 3 frames from the camera distance; when a prop teleports (parked at z=-5 -> next to the lens)
    # the width jumps 50x between keys and the in-between frames get a giant ink hull over the lens. Hold such keys (CONSTANT).
    n = 0
    for o in bpy.data.objects:
        ad = o.animation_data
        if not (ad and ad.action): continue
        for fc in ad.action.fcurves:
            if not fc.data_path.endswith('.thickness'): continue
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            jumps = []
            for a, b in zip(kps, kps[1:]):
                lo, hi = sorted((abs(a.co.y), abs(b.co.y)))
                if hi > 2.0 * max(lo, 1e-6): jumps.append((a.co.x, a.co.y, b.co.x, b.co.y))
            # every in-between frame gets the SMALLER width (the prop is either parked out of shot or about to be close)
            for ax, ay, bx, by in jumps:
                small = ay if abs(ay) < abs(by) else by
                for x in range(int(round(ax)) + 1, int(round(bx))): fc.keyframe_points.insert(x, small, options={'FAST'})
                n += 1
            if jumps:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
                fc.update()
    print('INK GUARD held', n, 'keys', flush=True)
ink_step_guard()
bpy.ops.wm.save_as_mainfile(filepath=argv[0]); print('PATCHED B', argv[0], flush=True)
