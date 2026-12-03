# v9 Gate 6: a 60 fps film from the 30 fps build without rebuilding. Blender time remapping (old 1 : new 2) evaluates the
# animation at half frames; the camera, keyed every 30 fps frame with CONSTANT steps, is switched to LINEAR so it moves on
# every 60 fps frame. Render new frames 2..2N (= build frames 1..N in half steps: 2N-1 frames); post.py --fps 60 reads the
# 30 fps film_meta.json/anchors.json and blends anchors between build frames.
#   blender -b film.blend --python make60.py -- out/film60.blend
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; N = sc.frame_end
for ob in (o for o in sc.objects if o.type == 'CAMERA'):
    for ad in (ob.animation_data, ob.data.animation_data):
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sc.render.fps = 60; sc.render.fps_base = 1.0; sc.render.frame_map_old = 1; sc.render.frame_map_new = 2
sc.frame_start, sc.frame_end = 2, 2 * N
bpy.ops.wm.save_as_mainfile(filepath=out)
print('MAKE60 DONE frames %d..%d (%d frames)' % (sc.frame_start, sc.frame_end, sc.frame_end - sc.frame_start + 1))
