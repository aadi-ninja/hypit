# Wombat v6 FINAL 60 fps render (viewport/OpenGL render, scene kept on the GPU). The blend is the 30 fps build (film.blend, 4573
# frames); 60 fps = every frame plus the half-frame between: output frame k (1..2*NF-1) shows scene time (k-1)/60 s, i.e.
# Blender time remapping (as the archer fish 60 fps: fps 60, frame_map 1 -> 2): output frame k is scene frame k + 1.
# (--subframe: frame_set(1 + (k-1)//2, subframe 0.5) instead.) Keys that jump between neighbouring frames are CONSTANT in the build, so no
# half-frame glides through anything. Skips frames already on disk (safe to restart, safe to split over several instances).
#   blender.exe film.blend --python render60.py -- --out DIR [--range K0 K1] [--every N --part I] [--samples 12] [--pct 100]
import bpy, sys, os, time
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
def run():
    sc = bpy.context.scene; NF = sc.frame_end; K = 2 * NF - 1
    SUB = '--subframe' in argv
    if not SUB: sc.render.fps = 60; sc.render.frame_map_old = 1; sc.render.frame_map_new = 2; sc.frame_end = 2 * NF
    if '--frames' in argv: ks = [int(x) for x in arg('--frames').split(',')]
    else:
        k0, k1 = (int(argv[argv.index('--range') + 1]), int(argv[argv.index('--range') + 2])) if '--range' in argv else (1, K)
        ks = list(range(k0, k1 + 1))
        if '--every' in argv: ev, pt = int(arg('--every')), int(arg('--part', '0')); ks = [k for k in ks if k % ev == pt]   # interleaved split: every instance covers the whole film
    OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)
    sc.eevee.taa_samples = int(arg('--samples', '12')); sc.render.resolution_percentage = int(arg('--pct', '100'))
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95; sc.render.use_motion_blur = False
    for o in bpy.data.objects:
        ad = o.animation_data; keyed = ad and ad.action and any(fc.data_path == 'hide_render' for fc in ad.action.fcurves)
        if o.hide_render and not keyed: o.hide_set(True)
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    area = max(scr.areas, key=lambda ar: ar.width * ar.height); area.type = 'VIEW_3D'
    sp = area.spaces.active; sp.shading.type = 'RENDERED'; sp.overlay.show_overlays = False; sp.show_gizmo = False
    sp.region_3d.view_perspective = 'CAMERA'
    region = [r for r in area.regions if r.type == 'WINDOW'][0]
    t0 = time.time(); n = 0
    with bpy.context.temp_override(window=win, area=area, region=region):
        for k in ks:
            p = os.path.join(OUT, 'f_%05d.jpg' % k)
            if os.path.exists(p) and os.path.getsize(p) > 1000: continue
            if SUB: sc.frame_set(1 + (k - 1) // 2, subframe=0.5 if k % 2 == 0 else 0.0)
            else: sc.frame_set(k + 1)
            bpy.ops.render.opengl(view_context=True)
            bpy.data.images['Render Result'].save_render(p); n += 1
            if n % 50 == 0: print('PROGRESS k %d  %.2f s/frame' % (k, (time.time() - t0) / n), flush=True)
    print('DONE %d frames, %.2f s/frame' % (n, (time.time() - t0) / max(n, 1)), flush=True)
def go():
    run(); bpy.ops.wm.quit_blender()
bpy.app.timers.register(go, first_interval=3.0)
