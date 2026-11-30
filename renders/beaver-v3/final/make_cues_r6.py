# round-6 SFX cue sheet for renders/library/audio/mix.py: base cues + sync points of the new acting
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, '..', 'audio', 'sfx', 'sfx_cues.json')))['cues']
shots = json.load(open(os.path.join(HERE, 'shots_r6.json')))
drop = {('sticks.mp3', 24.55), ('sticks.mp3', 26.45), ('sticks.mp3', 27.45), ('mud.mp3', 44.92), ('dig.mp3', 46.3), ('dig.mp3', 76.6),
        ('sticks.mp3', 79.6), ('splash.mp3', 94.5)}
cues = [dict(sfx=c['sfx'], time=c['time'], gain=c.get('gain', 0.6)) for c in base if (c['sfx'], c['time']) not in drop]
add = [('splash.mp3', 11.98, 0.8),                                                   # wolf lands in the stream
       ('splash.mp3', 25.48, 0.6),                                                   # beaver dives in with the branch
       ('sticks.mp3', 26.06, 0.65), ('sticks.mp3', 27.66, 0.6), ('sticks.mp3', 29.26, 0.6), ('sticks.mp3', 30.86, 0.65),   # each wedge
       ('mud.mp3', 45.10, 0.7), ('mud.mp3', 45.80, 0.6),                             # plugging the old door, paws packing
       ('dig.mp3', 46.95, 0.7), ('dig.mp3', 76.85, 0.6),
       ('sticks.mp3', 79.65, 0.5), ('sticks.mp3', 80.51, 0.5), ('sticks.mp3', 81.37, 0.55), ('sticks.mp3', 82.23, 0.6), ('mud.mp3', 82.5, 0.5),   # three bundles over the vent
       ('ice_crackle.mp3', 88.40, 0.7), ('ice_crackle.mp3', 89.05, 0.55),
       ('splash.mp3', 95.12, 0.6), ('splash.mp3', 105.62, 0.25),
       ('growl.mp3', 19.62, 1.0), ('growl.mp3', 20.55, 0.9), ('growl.mp3', 83.35, 1.0), ('growl.mp3', 19.68, 0.7), ('growl.mp3', 83.41, 0.7), ('growl.mp3', 84.05, 0.8),     # angry wolf: red eyes + growls
       ('leak.mp3', 42.98, 0.7), ('leak.mp3', 43.65, 0.6), ('leak.mp3', 44.35, 0.55)]                                  # pond water pouring into the old door
drop |= {('growl.mp3', 19.6), ('growl.mp3', 82.6), ('leak.mp3', 43.1)}
drop |= {('mud.mp3', 37.42), ('mud.mp3', 38.12)}
add += [('dig.mp3', 37.55, 0.45), ('mud.mp3', 38.42, 0.75), ('dig.mp3', 39.18, 0.45), ('mud.mp3', 40.07, 0.75),   # scoop mud + stone at the pile, press into the gaps
        ('sticks.mp3', 82.52, 0.35), ('sticks.mp3', 83.33, 0.4),                                                  # vent sticks nudged aside, settling back
        ('leak.mp3', 46.0, 0.35)]                                                                                 # old tunnel draining
cues = [c for c in cues if (c['sfx'], c['time']) not in drop]
cues += [dict(sfx=a, time=b, gain=c) for a, b, c in add]
for s in shots:
    if s.get('sky') == 'night': cues.append(dict(sfx='chime.mp3', time=s['skytilt'][0] + 0.3, gain=0.6))
    if s.get('sky') in ('dawn', 'fall', 'winter'): cues.append(dict(sfx='chime.mp3', time=s['skytilt'][0] + 0.2, gain=0.4))
    g = s.get('glide')
    if g and g[2] > 1.6 and not s.get('label'): cues.append(dict(sfx='whoosh.mp3', time=max(0, g[0] - g[1] - 0.05), gain=0.4))
cues.sort(key=lambda c: c['time'])
json.dump(dict(cues=cues), open(os.path.join(HERE, 'cues_r6.json'), 'w'), indent=1)
print(len(cues), 'cues')
