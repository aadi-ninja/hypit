# ONE command for every film check, run in parallel Blender workers over frame chunks. Exits non-zero on failure.
#   python renders/library/checks/check_all.py film.blend [--range A B] [--jobs 4] [--out DIR] [--blender PATH] [--step 1]
# Writes DIR/check_report.json + DIR/check_report.txt. Merges the old check_continuity.py + check_clips.py.
# Checks:
#  continuity  POP = a character point jumps > 5 cm AND > 2.5x its motion on the previous frame, while in view;
#              characters appearing / vanishing while in view
#  boundary    a character body in front of the cutaway face (scene["front_y"])
#  collision   character body vs set (trees, rocks, banks...), character vs character, carried prop vs its carrier (BVH)
#  facing      at beats with a `target`, the actor's heading must point at it (< 60 deg)
#  framing     beat subjects inside the frame and not occluded (their own camera if the beat names one)
#  sky         no sky below the horizon in the bottom corners of the active camera
#  assets      no lollipop / leaf-disc branches (old asset names) and no helper objects (cutters, level boxes) rendered
#  foot_slide  a paw in ground contact must not slide (> 6 mm/frame horizontally while touching the ground)
# Tagging (optional, makes checks precise): obj['kind'] in set|char|prop|water|fx|helper, prop['carrier'] = rig name,
#   scene['beats'] = json [{actor, action, f0, f1, subject, target:[x,y,z]|None, camera:name|None}]
import sys, os, json, subprocess, time, math
ME = os.path.abspath(__file__)

def master(argv):
    blend = argv[0]; get = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
    jobs = int(get('--jobs', 4)); out = get('--out', os.path.dirname(os.path.abspath(blend))); os.makedirs(out, exist_ok=True)
    blender = get('--blender', r'D:\renders\blender\blender.exe'); step = get('--step', '1')
    if '--range' in argv: i = argv.index('--range'); a, b = int(argv[i + 1]), int(argv[i + 2])
    else:
        r = subprocess.run([blender, '-b', blend, '--python-expr', 'import bpy;print("RANGE", bpy.context.scene.frame_start, bpy.context.scene.frame_end)'], capture_output=True, text=True)
        a, b = [int(x) for x in [l for l in r.stdout.splitlines() if l.startswith('RANGE')][0].split()[1:]]
    T0 = time.time(); n = b - a + 1; cuts = [a + round(i * n / jobs) for i in range(jobs + 1)]; procs = []
    for j in range(jobs):
        ja, jb = cuts[j], cuts[j + 1] - 1
        if jb < ja: continue
        res = os.path.join(out, '_chk_%d.json' % j)
        procs.append((subprocess.Popen([blender, '-b', blend, '--python', ME, '--', '--worker', str(max(a, ja - 2)), str(jb), res, step],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), res))
    fails = {}; stats = {}
    for p, res in procs:
        p.wait()
        if not os.path.exists(res): fails.setdefault('worker', []).append('worker crashed: ' + res); continue
        d = json.load(open(res)); os.remove(res)
        for k, v in d['fails'].items(): fails.setdefault(k, []).extend(v)
        for k, v in d['stats'].items(): stats[k] = stats.get(k, 0) + v
    for k in fails: fails[k] = sorted(set(map(tuple, fails[k])) if fails[k] and isinstance(fails[k][0], list) else fails[k])
    ok = not any(fails.values())
    rep = dict(blend=blend, frames=[a, b], jobs=jobs, seconds=round(time.time() - T0, 1), ok=ok, counts={k: len(v) for k, v in fails.items()}, stats=stats, fails=fails)
    json.dump(rep, open(os.path.join(out, 'check_report.json'), 'w'), indent=1, default=list)
    lines = ['CHECK %s  frames %d-%d  %s  (%.0f s, %d workers)' % (os.path.basename(blend), a, b, 'PASS' if ok else 'FAIL', rep['seconds'], jobs)]
    for k in ('continuity', 'collision', 'boundary', 'facing', 'framing', 'sky', 'assets', 'foot_slide', 'hoof', 'joint', 'worker'):
        v = fails.get(k, []); lines.append('  %-11s %4d  %s' % (k, len(v), '; '.join(str(x) for x in v[:6]) + (' ...' if len(v) > 6 else '')))
    open(os.path.join(out, 'check_report.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    sys.exit(0 if ok else 1)

DRESSING = ('drygrass', 'kit', 'splash', 'pour', 'blade', 'fl', 'grass', 'flower', 'tuft', 'reed', 'cattail', 'pebble', 'chip', 'dchip', 'leaf', 'snow', 'stem')
def parity_inside(t, p):
    """confirm a nearest-normal hit with ray parity (boolean-cut sets can carry flipped normals): inside only if
    rays up and sideways both cross the surface an odd number of times"""
    from mathutils import Vector
    for d in (Vector((0, 0, 1)), Vector((0, 1, 0))):
        n = 0; o = p.copy()
        for _ in range(24):
            hit = t.ray_cast(o, d, 50.0)
            if hit[0] is None: break
            n += 1; o = hit[0] + d * 1e-4
        if n % 2 == 0: return False
    return True

def worker(fa, fb, res, step):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; fails = {k: [] for k in ('continuity', 'collision', 'boundary', 'facing', 'framing', 'sky', 'assets', 'foot_slide', 'hoof', 'joint')}; stats = {'frames': 0}
    beats = json.loads(sc['beats']) if 'beats' in sc else []
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    def kind(o):
        p = o
        while p:
            if 'kind' in p: return p['kind']
            p = p.parent
        if o.name.startswith(('cav_', 'wnet', 'wold')) or o.name.endswith('_lvl'): return 'helper'
        if o.name.startswith(('pond', 'down', 'water', 'ripple', 'trench')): return 'water'
        if o.name.startswith(('clod', 'crumb', 'flychip', 'bubble', 'flake', 'fallingleaf', 'wisp', 'stalewisp', 'drip', 'leak', 'legring', 'star', 'sun_disc', 'moon_disc', 'crater', 'cloud', 'hill')): return 'fx'
        return 'set'
    def body_of(r): return [c for c in r.children if c.type == 'MESH' and c.name.endswith('_body')]
    def cam_view(cam, p): v = world_to_camera_view(sc, cam, p); return v
    def in_view(p, cam=None):
        v = cam_view(cam or sc.camera, p); return -0.02 < v.x < 1.02 and -0.02 < v.y < 1.02 and v.z > 0
    def points(r):
        mw = r.matrix_world; out = {'root': mw.translation.copy()}
        if 'head' in r.pose.bones: out['head'] = mw @ r.pose.bones['head'].tail
        for b in r.pose.bones:
            if b.name[:-1] in ('fh', 'hf', 'fp', 'hp'): out[b.name] = mw @ b.tail
        return out
    def visible(r): return not r.hide_render and all(not c.hide_render for c in body_of(r))
    # ---- assets (once) ----
    for o in bpy.data.objects:
        if o.hide_render or o.type != 'MESH': continue
        if any(s in o.name.lower() for s in ('lollipop', 'bleaf', 'cleaf', 'leafdisc', 'drag_branch')): fails['assets'].append('%s: old leaf-disc branch asset is rendered' % o.name)
        if kind(o) == 'helper' and not o.name.startswith(('wnet', 'wold')): fails['assets'].append('%s: helper object is rendered' % o.name)
    prev = {}; lastj = {}; contact = {}
    dg = None
    for f in range(fa, fb + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); stats['frames'] += 1
        cur = {r.name: points(r) for r in rigs if visible(r)}
        # continuity
        hopping = {bt['actor'] for bt in beats if bt['f0'] - 2 <= f <= bt['f1'] + 2 and bt['action'] == 'hop'}
        for name, P in cur.items():
            if name in prev:
                for k, p in P.items():
                    if name in hopping and k not in ('root', 'head'): lastj[(name, k)] = 0.0; continue   # legs tuck on purpose in a jump
                    q = prev[name].get(k)
                    if q is None: continue
                    j = (p - q).length; key = (name, k); pj = lastj.get(key)
                    if f > fa + 1 and j > 0.05 and (pj is None or j > 2.5 * max(pj, 0.01)) and (in_view(p) or in_view(q)): fails['continuity'].append([f, name, k, round(j, 3)])
                    lastj[key] = j
            elif f > fa + 1 and in_view(P['root']): fails['continuity'].append([f, name, 'appears in view', 0])
        for name in prev:
            if name not in cur and in_view(prev[name]['root']): fails['continuity'].append([f, name, 'vanishes in view', 0])
        # foot slide: paw touching the ground (ray down) must stay put
        scraping = {bt['actor'] for bt in beats if bt['f0'] <= f <= bt['f1'] and bt['action'] in ('dig_forward', 'dig_up', 'place_and_wedge')}
        afloat = {bt['actor'] for bt in beats if bt['f0'] <= f <= bt['f1'] and bt['action'] in ('swim', 'hop', 'slide')}
        for name, P in cur.items():
            for k, p in P.items():
                if k in ('root', 'head'): continue
                if name in afloat or (name in scraping and k.startswith('f')): contact.pop((name, k), None); continue   # paws that jump/dig/paddle on purpose (and forget where they last stood)
                o_ = p + Vector((0, 0, 0.3)); hit = (False,)
                real = lambda h: h[0] and kind(h[4]) == 'set' and h[4].parent not in rigs and not h[4].name.lower().startswith(DRESSING)
                for _ in range(16):      # look through the own body, grass blades, flowers and other thin dressing to the real ground
                    hit = sc.ray_cast(dg, o_, Vector((0, 0, -1)), distance=0.6)
                    if not hit[0] or real(hit): break
                    o_ = hit[1] - Vector((0, 0, 1e-4))
                if hit[0] and not real(hit): hit = (False,)     # ran out of tries on body/dressing: that is not ground contact
                touching = hit[0] and kind(hit[4]) == 'set' and (p.z - hit[1].z) < 0.015
                key = (name, k)
                if touching and key in contact:
                    mv = (p - contact[key]).xy.length
                    if mv > 0.006: fails['foot_slide'].append([f, name, k, round(mv, 4)])
                contact[key] = p.copy() if touching else contact.pop(key, None) and None
                if not touching: contact.pop(key, None)
        # an animal in every frame (active camera): at least one visible character head inside the frame
        if cur and not any(in_view(p_) for P in cur.values() for p_ in P.values()): fails['framing'].append([f, sc.camera.name, 'no animal in frame', 0])   # any body point (close-ups show only a hoof or an eye)
        # hooves joined to the legs: the top of each hoof mesh must reach the bottom of the fetlock above it (gap 0)
        if f % 30 == 0:
            for r in rigs:
                if r.name not in cur: continue
                for hf in [c for c in r.children if c.name.split('.')[0].endswith('_hoof') and c.parent_bone]:
                    pb = r.pose.bones[hf.parent_bone]; fet = (r.matrix_world @ pb.head).z - 0.026 * r.scale[0]
                    top = max((hf.matrix_world @ Vector(c)).z for c in hf.bound_box); gap = fet - top
                    if gap > 0.003: fails['hoof'].append([f, r.name, hf.parent_bone, round(gap, 4)])
        # natural joints: a goat's front knee (carpus) never folds backwards (knee behind the shoulder-hoof line)
        if f % 6 == 0:
            for r in rigs:
                if r.name not in cur or 'fuL' not in r.pose.bones or '"bovid"' not in r.get('rigmeta', ''): continue
                M_ = r.matrix_world; fwd = (M_.to_3x3() @ Vector((1, 0, 0))).normalized()
                for sd in 'LR':
                    up, lo = r.pose.bones['fu' + sd], r.pose.bones['fl' + sd]; sh, kn, ft = M_ @ up.head, M_ @ lo.head, M_ @ lo.tail
                    t_ = (kn - sh).dot(ft - sh) / max((ft - sh).length_squared, 1e-6); back = -(kn - sh.lerp(ft, t_)).dot(fwd)
                    if back > 0.01 * r.scale[0]: fails['joint'].append([f, r.name, 'fl' + sd + ' knee bent backwards', round(back, 3)])
        # camera clearance: the camera must never be inside (or grazing) a body
        if f % 6 == 0:
            c0_ = sc.camera.matrix_world.translation
            for r in rigs:
                if r.name not in cur: continue
                for b in body_of(r):
                    if (b.matrix_world.translation - c0_).length > 3.0: continue
                    be = b.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world
                    dmin = min(((mw @ v.co) - c0_).length for v in list(me.vertices)[::9]); be.to_mesh_clear()
                    if dmin < 0.06: fails['framing'].append([f, r.name, 'camera inside / grazing the body', round(dmin, 3)])
        # sky below horizon (active camera, bottom corners)
        cam = sc.camera; c0 = cam.matrix_world.translation
        for vx in (0.02, 0.5, 0.98):
            ww = 36 * sc.render.resolution_x / max(sc.render.resolution_x, sc.render.resolution_y) / cam.data.lens if cam.data.type == 'PERSP' else 0
            hh = 36 * sc.render.resolution_y / max(sc.render.resolution_x, sc.render.resolution_y) / cam.data.lens if cam.data.type == 'PERSP' else 0
            dvec = cam.matrix_world.to_3x3() @ Vector(((vx - 0.5) * ww, -0.48 * hh, -1.0))
            if cam.data.type == 'PERSP' and not sc.ray_cast(dg, c0, dvec.normalized(), distance=500)[0]: fails['sky'].append([f, cam.name, vx])
        # collisions (every `step` frames): sampled body vertices vs set / other bodies / carried props
        if (f - fa) % max(int(step), 1) == 0 and f % 6 == 0:
            trees = {}
            for o in bpy.data.objects:
                if o.type == 'MESH' and not o.hide_render and kind(o) in ('set', 'char', 'prop') and o.data.polygons:
                    try: trees[o.name] = BVHTree.FromObject(o.evaluated_get(dg), dg)
                    except Exception: pass
            for r in rigs:
                if r.name not in cur: continue
                for b in body_of(r):
                    be = b.evaluated_get(dg); mw = be.matrix_world; me = be.to_mesh()
                    vs = [mw @ v.co for v in list(me.vertices)[::25]]; be.to_mesh_clear()
                    blo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))); bhi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
                    if 'front_y' in sc and blo.y < sc['front_y'] - 0.015: fails['boundary'].append([f, r.name, 'in front of the cut face', round(sc['front_y'] - blo.y, 3)])   # half a body hanging in the air
                    for oname, t in trees.items():
                        o = bpy.data.objects[oname]; ok_ = kind(o)
                        ob = [o.matrix_world @ Vector(c) for c in o.bound_box]
                        if any(min(c[i] for c in ob) > bhi[i] or max(c[i] for c in ob) < blo[i] for i in range(3)): continue   # AABBs apart
                        if o == b or o.parent == r: continue
                        if ok_ == 'set' and o.name.lower().startswith(DRESSING): continue          # walking through grass blades and flowers is fine
                        if ok_ == 'prop' and any(pp.get('carrier') == r.name for pp in [o] + ([o.parent] if o.parent else [])): continue
                        if ok_ == 'char' and o.parent and o.parent.type == 'ARMATURE' and not o.name.endswith('_body'): continue
                        mi = o.matrix_world.inverted(); deep = 0
                        for v in vs:
                            loc, nrm, idx, dist = t.find_nearest(mi @ v)
                            if loc is not None and dist < 0.12 and (mi @ v - loc).dot(nrm) < -0.02 and (ok_ != 'set' or parity_inside(t, mi @ v)): deep += 1
                        if deep >= 3: fails['collision'].append([f, r.name, oname, deep])
            for o in bpy.data.objects:      # carried prop through its own carrier (excluding the gripped butt end)
                if 'carrier' in o and not o.hide_render and o.get('carrier') in bpy.data.objects:
                    car = bpy.data.objects[o['carrier']]
                    for b in body_of(car):
                        t = trees.get(b.name)
                        if not t: continue
                        mi = b.matrix_world.inverted(); deep = 0; base = o.matrix_world.translation
                        for c in [o] + list(o.children_recursive):
                            if c.type != 'MESH' or c.hide_render: continue
                            for v in list(c.data.vertices)[::4]:
                                w = c.matrix_world @ v.co
                                if (w - base).length < 0.1: continue
                                loc, nrm, idx, dist = t.find_nearest(mi @ w)
                                if loc is not None and dist < 0.08 and (mi @ w - loc).dot(nrm) < -0.01: deep += 1
                        if deep >= 2: fails['collision'].append([f, o.name, 'through carrier ' + car.name, deep])
        # facing + framing at beats
        for bt in beats:
            if not (bt['f0'] <= f <= bt['f1']): continue
            r = bpy.data.objects.get(bt['actor'])
            if not r or r.name not in cur: continue
            mid = (bt['f0'] + bt['f1']) // 2
            if f == mid and bt.get('target'):
                fwd = (r.matrix_world.to_3x3() @ Vector((1, 0, 0))).xy.normalized(); to = (Vector(bt['target']) - r.matrix_world.translation).xy
                if to.length > 0.05 and math.degrees(fwd.angle(to.normalized(), 0)) > 60: fails['facing'].append([f, r.name, bt['action'], round(math.degrees(fwd.angle(to.normalized())), 1)])
            if bt.get('subject') and f in (bt['f0'] + (bt['f1'] - bt['f0']) // 4, mid, bt['f1'] - (bt['f1'] - bt['f0']) // 4):
                cam = bpy.data.objects.get(bt.get('camera') or '') or sc.camera; hp = cur[r.name].get('head', cur[r.name]['root'])
                if not in_view(hp, cam): fails['framing'].append([f, r.name, bt['action'], 'out of frame']); continue
                c0 = cam.matrix_world.translation; d = hp - c0; hit = sc.ray_cast(dg, c0, d.normalized(), distance=d.length - 0.03)
                if hit[0] and kind(hit[4]) == 'set' and not (hit[4].parent == r): fails['framing'].append([f, r.name, bt['action'], 'hidden behind ' + hit[4].name])
        prev = cur
    json.dump(dict(fails=fails, stats=stats), open(res, 'w'))

if __name__ == '__main__':
    if '--worker' in sys.argv:
        a = sys.argv[sys.argv.index('--worker') + 1:]; worker(int(a[0]), int(a[1]), a[2], a[3])
    else: master(sys.argv[1:])
