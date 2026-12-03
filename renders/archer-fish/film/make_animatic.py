# Gate 4 animatic: one storyboard still per shot, held for the shot's length, then the normal post pass (captions, labels, VO,
# music, SFX). Cloud or laptop.
#   python make_animatic.py <stills dir with f_NNNNN.jpg at each shot's mid frame> <dir with film_meta.json, anchors.json, sfx_events.json> <out.mp4>
# Labels sit on the anchors of the mid frame for the whole shot (a still), so they land where the final film puts them mid-shot.
import json, os, sys, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
stills, meta_dir, out = (os.path.abspath(p) for p in sys.argv[1:4])
meta = json.load(open(os.path.join(meta_dir, 'film_meta.json'))); AN = json.load(open(os.path.join(meta_dir, 'anchors.json')))
work = os.path.join(os.path.dirname(os.path.abspath(out)), '_animatic'); os.makedirs(work, exist_ok=True)
lst = []; an2 = {}
for sh in meta['shots']:
    src = os.path.join(stills, 'f_%05d.jpg' % sh['mid'])
    n = sh['f1'] - sh['f0'] + 1; lst.append("file '%s'\nduration %.6f" % (src.replace('\\', '/'), n / meta['fps']))
    for f in range(sh['f0'], sh['f1'] + 1): an2[str(f)] = AN.get(str(sh['mid']), {})
lst.append("file '%s'" % os.path.join(stills, 'f_%05d.jpg' % meta['shots'][-1]['mid']).replace('\\', '/'))
open(os.path.join(work, 'list.txt'), 'w').write('\n'.join(lst) + '\n')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(work, 'list.txt'), '-vf', 'scale=1080:1920,fps=30',
                '-frames:v', str(meta['frames']), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(work, 'film_30fps.mp4')], check=True)
json.dump(an2, open(os.path.join(work, 'anchors.json'), 'w'))
for f in ('film_meta.json', 'sfx_events.json'): shutil.copy(os.path.join(meta_dir, f), os.path.join(work, f))
subprocess.run([sys.executable, os.path.join(HERE, 'post.py'), work, out, *sys.argv[4:]], check=True)
