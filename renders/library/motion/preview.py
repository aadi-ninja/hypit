# Preview scene: every rig preset runs every motion, in its own lane, as ONE continuous performance (no teleports).
#   blender -b --factory-startup --python renders/library/motion/preview.py -- D:/renders/library     -> preview.blend (+ beats for check_all)
import bpy, sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.dirname(HERE)
for p in (LIB, os.path.join(LIB, 'rigs'), HERE): sys.path.insert(0, p)
OUT = (sys.argv[sys.argv.index('--') + 1:] or ['D:/renders/library'])[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, sky, props, water, rodent, canine, motion
from motion import apply, set_rest, carry, wedge
from rigbase import set_expression
T0 = time.time()
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'; sc.render.fps = 60
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (0.785, 0.26, -0.61); sc.collection.objects.link(so)
sky.build('world')
BANK = 0.25
# two courses: rodents (unit 0.25 m) and canines (unit 0.6 m), same layout scaled: bank top | step down | low ground | ledge (dig wall) | pool
COURSES = {'rodent': dict(U=0.25, y0=-0.6, y1=3.2, lanes=[('beaver', 0.0), ('otter', 1.4), ('squirrel', 2.6)]),
           'canine': dict(U=0.45, y0=3.9, y1=10.6, lanes=[('fox', 5.0), ('dog', 7.1), ('wolf', 9.3)])}
G = common.toon('grass', '#9fd16b')
def course_of(y): return 'rodent' if y < 3.6 else 'canine'
def ground_fn(x, y):
    U = COURSES[course_of(y)]['U']
    if x < 7 * U: return BANK
    if x < 12 * U: return 0.0
    if x < 13.2 * U: return BANK
    return -1.0
for fam, C_ in COURSES.items():
    U, y0, y1 = C_['U'], C_['y0'], C_['y1']
    common.box('bank_top', -2.0, 7 * U, y0, y1, -1.2, BANK, [G]); common.box('low', 7 * U, 12 * U, y0, y1, -1.2, 0.0, [G])
    common.box('ledge', 12 * U, 13.2 * U, y0, y1, -1.2, BANK, [G]); common.box('pool_bed', 13.2 * U, 22 * U, y0, y1, -1.3, -1.0, [common.toon('bed', '#b9965f')])
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'kind' not in o: o['kind'] = 'set'
    w = water.build('pond', x0=13.2 * U, x1=22 * U, y0=y0, y1=y1, bed=-1.0, level=0.15, ripples=30); w['kind'] = 'water'
    water.animate_ripples(bpy.data.objects[w['ripples']], range(1, 1000), speed=lambda t: 0.04)
LANES = [(fam, pr, y) for fam, C_ in COURSES.items() for pr, y in C_['lanes']]
fl = common.box('floor', -10, 40, -25, 25, -1.45, -1.3, [G]); fl['kind'] = 'set'          # no sky under the course from any camera
U = 1.0           # course units; scaled per family below
SEQ = []          # (action, frames, kwargs)   one shared timeline for every lane
def seq(action, n, **kw): f0 = SEQ[-1][1][1] + 1 if SEQ else 1; SEQ.append((action, (f0, f0 + n - 1), kw))
seq('walk', 72, path=[(2.5 * U, 0, 0)]); seq('trot', 72, path=[(6.0 * U, 0, 0)]); seq('turn_in_place', 60, angle=math.pi)
seq('carry_drag', 72, path=[(3.6 * U, 0, 0)]); seq('place_and_wedge', 72, target=(2.7 * U, 0, BANK)); seq('idle_breathe', 48)
seq('turn_in_place', 60, angle=-math.pi); seq('climb_down_bank', 110, path=[(9.6 * U, 0, 0)]); seq('dig_forward', 72, path=[(11.5 * U, 0, 0)])
seq('dig_up', 72); seq('sleep', 60); seq('hop', 60, path=[(12.6 * U, 0, BANK)], height=0.18)
seq('swim', 90, path=[(16.5 * U, 0, 0)], water=0.15, surface=True); seq('swim', 72, path=[(18.5 * U, 0, 0)], water=0.15, surface=False)
NF = SEQ[-1][1][1]; sc.frame_start, sc.frame_end = 1, NF
BEATS = []
for fam, pr, y in LANES:
    rig = (rodent if fam == 'rodent' else canine).build(pr); rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    set_rest(rig, (0.0, y, BANK), 0.0)
    br = props.build('branch', loc=(0, y, -5)); br['kind'] = 'prop'
    for c in br.children_recursive: c['kind'] = 'prop'
    dirt = [common.prim('ico_sphere', 'clod', (0, 0, -20), (0.025,) * 3, common.toon('clodsoil', '#9a6a45'), subdivisions=1) for _ in range(8)]
    for d in dirt: d['kind'] = 'fx'; common.vis(d, 1, False)
    for act, (f0, f1), kw in SEQ:
        kw = dict(kw)
        Uf = COURSES[fam]['U']
        if 'path' in kw: kw['path'] = [(p[0] * Uf, y, p[2]) for p in kw['path']]
        if 'target' in kw: kw['target'] = (kw['target'][0] * Uf, y, kw['target'][2])
        if act == 'place_and_wedge': reach = json.loads(rig['rigmeta'])['mouth'][0] * rig.scale[0]; kw['target'] = (3.6 * Uf - reach - 0.12, y, BANK)   # in front of the nose, never under the body
        if act == 'climb_down_bank': reach = json.loads(rig['rigmeta'])['mouth'][0] * rig.scale[0]; kw['path'] = [(12 * Uf - reach - 0.3, y, 0)]   # stop short of the wall, then dig in slowly
        if act == 'dig_forward': reach = json.loads(rig['rigmeta'])['mouth'][0] * rig.scale[0]; kw['path'] = [(12 * Uf - reach - 0.07, y, 0)]; kw['target'] = (12 * Uf, y, 0.1)   # nose to the wall, facing it
        if act == 'carry_drag': br['carrier'] = rig.name; common.vis(br, 1, False); [common.vis(c, 1, False) for c in br.children]; common.vis(br, f0, True); [common.vis(c, f0, True) for c in br.children]; CARRYR = (f0, f1)
        if act == 'place_and_wedge': WEDGER = (f0, f1, kw['target'])
        if act in ('dig_forward', 'dig_up'):
            for d in dirt: common.vis(d, f0, True); common.vis(d, f1 + 1, False)
        apply(rig, act, (f0, f1), ground=ground_fn,
              particles=dirt if act in ('dig_forward', 'dig_up') else None, **kw)
        set_expression(rig, {'dig_forward': 'determined', 'dig_up': 'determined', 'sleep': 'sleepy', 'hop': 'happy', 'swim': 'calm'}.get(act, 'calm'), frame=f0)
        tgt = kw.get('target') or (((12 * Uf, y, 0.1)) if act == 'dig_forward' else None)
        BEATS.append(dict(actor=rig.name, action=act, f0=f0, f1=f1, subject=True, target=list(tgt) if tgt else None, camera='cam_' + fam))
    carry(rig, br, CARRYR[0], WEDGER[0] + 18)                       # gripped through the carry and into the placing beat
    wedge(rig, br, WEDGER[2], WEDGER[0] + 18, WEDGER[1])
    print('LANE', pr, round(time.time() - T0, 1), flush=True)
# splash where each swimmer dives in (motion.SPLASH is filled by apply('swim') at the water entry)
SPL_M = common.toon('splashw', '#f4fbff')
for (fs, p) in motion.SPLASH:
    for i in range(12):
        d = common.prim('ico_sphere', 'splash', (0, 0, -20), (0.02,) * 3, SPL_M, subdivisions=1); d['kind'] = 'fx'
        common.vis(d, 1, False); common.vis(d, fs, True); common.vis(d, fs + 36, False)
        an = 2 * math.pi * i / 12; hv, vv = 0.5 + 0.3 * ((i * 0.37) % 1), 1.6 + 0.8 * ((i * 0.61) % 1)
        for f in range(fs, fs + 37):
            tau = (f - fs) / 60; d.location = (p.x + math.cos(an) * hv * tau, p.y + math.sin(an) * hv * tau * 0.6, p.z + max(vv * tau - 4.9 * tau * tau, -0.05)); d.keyframe_insert('location', frame=f)
# two follow cameras (one per course), 3/4 view; the preview stacks them side by side
CAMS = {}
for fam, C_ in COURSES.items():
    camd = bpy.data.cameras.new('cam_' + fam); cam = bpy.data.objects.new('cam_' + fam, camd); sc.collection.objects.link(cam); camd.lens = 32; CAMS[fam] = cam
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and course_of(o.location.y) == fam]
    yc = (C_['y0'] + C_['y1']) / 2; dist = 4.0 if fam == 'rodent' else 8.0
    for f in range(1, NF + 1, 2):
        sc.frame_set(f); cx = sum(r.location.x for r in rigs) / len(rigs); cz = sum(r.location.z for r in rigs) / len(rigs)
        cam.location = (cx + 0.15 * dist, yc - dist, cz + 0.55 * dist); cam.rotation_euler = (math.radians(62), 0, math.radians(8))
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
sc.camera = CAMS['rodent']
sc.render.resolution_x, sc.render.resolution_y = 640, 720; sc.eevee.taa_render_samples = 8
sc['beats'] = json.dumps(BEATS); sc['seq'] = json.dumps([(a, fr) for a, fr, _ in SEQ])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'motion_preview.blend'))
print('PREVIEW built', NF, 'frames in %.1f s' % (time.time() - T0))
