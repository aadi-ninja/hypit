# v5 (aadi 11 Dec: beaver-quality characters): California ground squirrels built on the library rodent rig (same system as the
# beaver + prairie dog films): grey-brown coat with pale flecks, buff belly, pale eye ring, long bushy grey tail with a pale fringe.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent
GS = dict(body='prairie', gs_tail=True, fleck=0.16, length=0.92, girth=0.92, legs=0.95, head=1.0, snout=1.1, ear=1.2, tail_len=1.15,
          palette=['#8c7762', '#e2d4ba', '#4d3d30', '#2a1e18', '#76685a'], teeth=False, eye=1.25, scale=0.5)
PUP = dict(GS, head=1.2, length=0.85, legs=0.9, eye=1.45, fleck=0.1, palette=['#97826c', '#ebdec6', '#55443a', '#2a1e18', '#837463'])
NB = [['#857160', '#dccdb2', '#4a3a2e', '#2a1e18', '#6f6253'], ['#927b63', '#e4d6bb', '#523f30', '#2a1e18', '#7b6c5b'],
      ['#7f6c5c', '#d8caaf', '#463a2f', '#2a1e18', '#6a5e51']]

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def squirrel(name, scale, pup=False, col=None, **over):
    p = dict(PUP if pup else GS); p.update(over); p['scale'] = scale
    return _tag(rodent.build('squirrel', name=name, col=col, **p))
