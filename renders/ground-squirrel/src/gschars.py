# v5 (aadi 11 Dec: beaver-quality characters): California ground squirrels built on the library rodent rig (same system as the
# beaver + prairie dog films): grey-brown coat with pale flecks, buff belly, pale eye ring, long bushy grey tail with a pale fringe.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent
# v5d (aadi 12 Dec: cuter mum + pups, NO white spots): fleck 0, rounder bigger head, shorter snout, bigger eyes
GS = dict(body='prairie', gs_tail=True, fleck=0.0, length=1.0, girth=0.9, legs=0.85, head=1.08, snout=0.95, ear=1.5, tail_len=1.15,
          palette=['#6a5442', '#dcceb2', '#3d2f24', '#1e1612', '#5f4c3c'], teeth=False, eye=1.45, scale=0.5, clean=True)     # aadi's photo: dark speckled coat
PUP = dict(GS, head=1.35, length=0.9, legs=0.8, eye=1.75, snout=0.8, fleck=0.0, palette=['#755e4a', '#e2d5ba', '#45362a', '#1e1612', '#6a5544'])
NB = [['#5f4c3d', '#d6c8ab', '#3a2d22', '#1e1612', '#574536'], ['#715a46', '#e0d2b6', '#42332a', '#1e1612', '#654f3e'],
      ['#584739', '#d2c4a8', '#352a20', '#1e1612', '#4f3f32']]

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def squirrel(name, scale, pup=False, col=None, **over):
    p = dict(PUP if pup else GS); p.update(over); p['scale'] = scale
    return _tag(rodent.build('squirrel', name=name, col=col, **p))
