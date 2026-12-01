# Prairie dogs vs coyotes: the characters, built fresh from the library base rigs (never a copied mesh).
#   prairie_dog(name, pup=False)  -> rodent rig: black-tailed prairie dog (plump, short legs, tiny ears, short black-tipped tail)
#   coyote(name)                  -> canine rig: lean tan-grey coyote (thin legs, big ears, long snout, black-tipped bushy tail)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent, canine

# Prairie dog, reworked to read as a prairie dog, not a beaver: lighter sandy coat, slim pear-shaped body that sits up,
# longer legs, big round head with a short muzzle and big eyes, tiny ears, no orange beaver teeth, short black-tipped tail.
PD = dict(body='prairie', length=0.8, girth=1.0, legs=0.85, head=1.1, snout=1.0, ear=1.0, tail='thin', tail_len=1.0,
          palette=['#c98847', '#f1d3a2', '#4a2a14', '#2a1a14', '#2a1d16'], scale=0.5, teeth=False, eye=1.3)
PUP = dict(PD, head=1.25, length=0.8, girth=0.98, legs=0.8, scale=0.28, eye=1.5,
           palette=['#d39556', '#f6dfb6', '#5a3418', '#2a1a14', '#2a1d16'])
# Coyote: cooler and greyer than the hero (style reference: predator reads apart instantly), cream underside, dark tail tip.
# aadi r4: look like his reference photo: warm tawny-rust coat, grizzled grey-tan saddle, cream throat/belly, big ears,
# long narrow muzzle, long slim legs, bushy black-tipped tail, amber eyes with a pupil and dark eyeliner.
COYOTE = dict(height=1.0, length=0.95, girth=0.70, head=0.92, snout=1.3, ear=1.2, tail='bushy',
              palette=['#c08654', '#f3e7d2', '#8f7b66', '#1c1c20', '#231c18'], scale=0.86, eye=1.2)

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def prairie_dog(name='mum', pup=False, col=None, **over):
    p = dict(PUP if pup else PD); p.update(over)
    return _tag(rodent.build('squirrel', name=name, col=col, **p))

def coyote(name='coyote', col=None, **over):
    p = dict(COYOTE); p.update(over)
    rig = _tag(canine.build('wolf', name=name, col=col, **p))
    from common import toon
    AMB = toon('coyote_amber_eye', '#e9a23b', emit=True)          # amber eyes like the beaver film's wolf (red only for the peek gag)
    PUP_ = toon('coyote_pupil', '#120c08', emit=True); LINER = toon('coyote_liner', '#2a1d16')
    from common import prim
    import bpy; bpy.context.view_layer.update()
    for o in list(rig.children_recursive):
        if not o.name.startswith(name + '_eye') or o.type != 'MESH': continue
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = AMB
        c = o.matrix_world.translation.copy(); er = o.dimensions.x / 2; sd = 1 if c.y > rig.matrix_world.translation.y else -1
        p_ = prim('uv_sphere', name + '_pupil', (c.x + er * 0.30, c.y + sd * er * 0.78, c.z + er * 0.05), (er * 0.42, er * 0.32, er * 0.50), PUP_, segments=12, ring_count=8)
        l_ = prim('uv_sphere', name + '_liner', (c.x + er * 0.12, c.y - sd * er * 0.22, c.z), (er * 1.55, er * 1.0, er * 1.18), LINER, segments=16, ring_count=10)
        for x_ in (p_, l_):
            for cl in list(x_.users_collection): cl.objects.unlink(x_)
            for cl in o.users_collection: cl.objects.link(x_)
            x_.parent = o; x_.matrix_parent_inverse = o.matrix_world.inverted(); x_['kind'] = 'char'
    return rig
