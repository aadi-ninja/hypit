# Copy of beaver-v3/final/render_vp.py for the prairie-dog film: it reads ITS OWN folder's shots.json (motion-blur glide windows), written by run_film.py.
# FAST render: EEVEE viewport (OpenGL) render in UI mode. The scene stays on the GPU between frames
# (a `-b` F12 render re-syncs ~5000 objects on the CPU every frame: ~2.2 s/frame, GPU ~5%; this: ~0.8 s/frame, GPU ~85%).
#   D:\renders\blender\blender.exe film.blend --python render_vp.py -- [--range A B | --frames a,b,c] [--step 2] [--out frames2] [--samples 12] [--pct 100]
# Opens a Blender window, renders, then quits. Skips frames already on disk (safe to restart).
import bpy, sys, os, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
def run():
    sc = bpy.context.scene
    if '--camera' in argv: sc.camera = bpy.data.objects[arg('--camera')]
    if '--frames' in argv: frames = [int(x) for x in arg('--frames').split(',')]
    elif '--range' in argv: i = argv.index('--range'); frames = list(range(int(argv[i + 1]), int(argv[i + 2]) + 1))
    else: frames = list(range(sc.frame_start, sc.frame_end + 1))
    if '--step' in argv: frames = frames[::int(arg('--step'))]          # --step 2 from an odd start = the 30 fps frames
    OUT = os.path.join(HERE, arg('--out', 'frames')); os.makedirs(OUT, exist_ok=True)
    sc.eevee.taa_samples = int(arg('--samples', '12')); sc.render.resolution_percentage = int(arg('--pct', '100'))
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
    # helpers that are only hidden from the final render (boolean cutters, water-level boxes) must also be hidden here
    for o in bpy.data.objects:
        ad = o.animation_data; keyed = ad and ad.action and any(fc.data_path == 'hide_render' for fc in ad.action.fcurves)
        if o.hide_render and not keyed: o.hide_set(True)
    GL = []
    sp_ = os.path.join(HERE, 'shots.json')
    if os.path.exists(sp_): GL = [s['glide'] for s in json.load(open(sp_)) if s.get('glide')]
    in_glide = lambda f: any(b - g - 0.03 <= (f - 1) / 60.0 <= b + g + 0.03 for b, g, d in GL)
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    area = max(scr.areas, key=lambda ar: ar.width * ar.height); area.type = 'VIEW_3D'
    sp = area.spaces.active; sp.shading.type = 'RENDERED'; sp.overlay.show_overlays = False; sp.show_gizmo = False
    sp.region_3d.view_perspective = 'CAMERA'
    region = [r for r in area.regions if r.type == 'WINDOW'][0]
    t0 = time.time(); n = 0
    with bpy.context.temp_override(window=win, area=area, region=region):
        for f in frames:
            p = os.path.join(OUT, 'f_%05d.jpg' % f)
            if os.path.exists(p) and os.path.getsize(p) > 1000: continue
            sc.render.use_motion_blur = in_glide(f); sc.frame_set(f)
            bpy.ops.render.opengl(view_context=True)
            bpy.data.images['Render Result'].save_render(p); n += 1
            if n % 50 == 0: print('PROGRESS frame %d  %.2f s/frame' % (f, (time.time() - t0) / n), flush=True)
    print('DONE %d frames, %.2f s/frame' % (n, (time.time() - t0) / max(n, 1)), flush=True)
    bpy.ops.wm.quit_blender()
bpy.app.timers.register(run, first_interval=3.0)
