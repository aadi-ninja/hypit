# v5 (aadi 11 Dec: beaver-quality characters): California ground squirrels built on the library rodent rig (same system as the
# beaver + prairie dog films): grey-brown coat with pale flecks, buff belly, pale eye ring, long bushy grey tail with a pale fringe.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
for p in (LIB, os.path.join(LIB, 'rigs'), os.path.join(LIB, 'motion')):
    if p not in sys.path: sys.path.insert(0, p)
import rodent
# v5d (aadi 12 Dec: cuter mum + pups, NO white spots): fleck 0, rounder bigger head, shorter snout, bigger eyes
GS = dict(body='prairie', gs_tail=True, fleck=0.0, length=1.0, girth=0.9, legs=0.85, head=1.08, snout=0.95, ear=1.5, tail_len=1.15,
          palette=['#9a7650', '#efe2c2', '#4a3222', '#1e1612', '#6e5238'], teeth=False, eye=1.45, scale=0.5, clean=True, lined13=True)   # v5d: aadi's 13-lined photo     # aadi's photo: dark speckled coat
PUP = dict(GS, head=1.35, length=0.9, legs=0.8, eye=1.75, snout=0.8, fleck=0.0, palette=['#a8845c', '#f2e8cc', '#56392a', '#1e1612', '#7a5c40'])
NB = [['#8f6c48', '#ebdcbb', '#45301f', '#1e1612', '#664a33'], ['#a37d55', '#f0e3c5', '#4e3524', '#1e1612', '#72553a'],
      ['#94704b', '#e8d9b8', '#432e1e', '#1e1612', '#684c34']]

def _tag(rig):
    rig['kind'] = 'char'
    for c in rig.children_recursive: c['kind'] = 'char'
    return rig

def squirrel(name, scale, pup=False, col=None, **over):
    p = dict(PUP if pup else GS); p.update(over); p['scale'] = scale
    return _tag(rodent.build('squirrel', name=name, col=col, **p))
