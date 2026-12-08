# FAST viewport (OpenGL) render of one animatic part on the GPU (copy of wombat/film/render_vp.py). Skips frames on disk.
# shots.json read next to the .blend). Skips frames already on disk (safe to restart).
#   blender.exe film.blend --python render_vp.py -- --out DIR [--range A B] [--step 2] [--frames a,b,c] [--samples 12]
import bpy, sys, os, time, json
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
def run():
    sc = bpy.context.scene
    if '--camera' in argv: sc.camera = bpy.data.objects[arg('--camera')]
    step = int(arg('--step', '1'))
    if '--frames' in argv: frames = [int(x) for x in arg('--frames').split(',')]
    elif '--range' in argv: i = argv.index('--range'); frames = list(range(int(argv[i + 1]), int(argv[i + 2]) + 1, step))
    elif '--part' in argv:                                   # every frame of this part's windows (shots_<part>.json next to the blend)
        J = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), 'shots_%s.json' % arg('--part'))))
        F_ = lambda t: int(round(t * 30)) + 1; frames = []
        for a, b in J['windows']: frames += list(range(F_(a), min(F_(b), J['nf'] + 1), step))
    else: frames = list(range(sc.frame_start, sc.frame_end + 1, step))
    OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)
    sc.eevee.taa_samples = int(arg('--samples', '12')); sc.render.resolution_percentage = int(arg('--pct', '100'))
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
    for o in bpy.data.objects:
        ad = o.animation_data; keyed = ad and ad.action and any(fc.data_path == 'hide_render' for fc in ad.action.fcurves)
        if o.hide_render and not keyed: o.hide_set(True)
    sp_ = os.path.join(os.path.dirname(bpy.data.filepath), 'shots.json')
    GL = json.load(open(sp_))['glides'] if os.path.exists(sp_) else []
    in_glide = lambda f: any(b - g - 0.03 <= (f - 1) / 60.0 <= b + g + 0.03 for b, g, d in GL)
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    area = max(scr.areas, key=lambda ar: ar.width * ar.height); area.type = 'VIEW_3D'
    sp = area.spaces.active; sp.shading.type = 'RENDERED'; sp.overlay.show_overlays = False; sp.show_gizmo = False
    sp.region_3d.view_perspective = 'CAMERA'
    region = [r for r in area.regions if r.type == 'WINDOW'][0]
    # v2 fix: the viewport ignores hide_render, so objects/modifiers whose render visibility is KEYED (pouch x-ray organs, scoop,
    # tongue flicks, house/cage away from home, glass ink) were drawn on every frame in v001/v002. Mirror them every frame.
    KO = [o for o in bpy.data.objects if o.animation_data and o.animation_data.action and any(fc.data_path == 'hide_render' for fc in o.animation_data.action.fcurves)]
    KM = []
    for o in bpy.data.objects:
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path.startswith('modifiers[') and fc.data_path.endswith('.show_render'):
                    md = o.path_resolve(fc.data_path.rsplit('.', 1)[0]); KM.append(md)
    print('KEYED VISIBILITY: %d objects, %d modifiers' % (len(KO), len(KM)), flush=True)
    # read the hide_render curve directly: an object disabled in the viewport drops out of the depsgraph, so frame_set stops
    # evaluating its animation and it would never come back (v003 test: sacs at 18 s and his hand at 1.5 s stayed hidden)
    KF = [(o, [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'hide_render'][0]) for o in KO]
    FPS60 = '--fps60' in argv
    def sync():
        f_ = bpy.context.scene.frame_current + bpy.context.scene.frame_subframe
        for o, fc in KF:
            h = fc.evaluate(f_) > 0.5
            if o.hide_viewport != h: o.hide_viewport = h
        for md in KM:
            if md.show_viewport != md.show_render: md.show_viewport = md.show_render
        if WORLD_KEYED: sc.world.update_tag()          # EEVEE Next re-lights from the world only when tagged: the dusk ramp jumped at 70.6 s in v004
    WORLD_KEYED = bool(sc.world and ((sc.world.animation_data and sc.world.animation_data.action) or (sc.world.node_tree and sc.world.node_tree.animation_data and sc.world.node_tree.animation_data.action)))
    t0 = time.time(); n = 0
    with bpy.context.temp_override(window=win, area=area, region=region):
        for f in frames:
            p = os.path.join(OUT, 'f_%05d.jpg' % f)
            if os.path.exists(p) and os.path.getsize(p) > 1000: continue
            if FPS60:                                    # FIN 60 fps from the 30 fps keys: output frame f = time (f-1)/60 = key frame 1+(f-1)/2
                sc.render.use_motion_blur = False; sc.frame_set(1 + (f - 1) // 2, subframe=0.5 * ((f - 1) % 2)); sync()
            else:
                sc.render.use_motion_blur = in_glide(f); sc.frame_set(f); sync()
            bpy.ops.render.opengl(view_context=True)
            bpy.data.images['Render Result'].save_render(p); n += 1
            if n % 50 == 0: print('PROGRESS frame %d  %.2f s/frame' % (f, (time.time() - t0) / n), flush=True)
    print('DONE %d frames, %.2f s/frame' % (n, (time.time() - t0) / max(n, 1)), flush=True)
def go():
    run(); bpy.ops.wm.quit_blender()
bpy.app.timers.register(go, first_interval=3.0)
