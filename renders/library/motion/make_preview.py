# Render the motion preview (both course cameras, GPU viewport method) and stack them side by side into a 720p mp4 + contact sheet.
#   python renders/library/motion/make_preview.py [lib_dir]      (needs motion_preview.blend from preview.py)
import os, sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = sys.argv[1] if len(sys.argv) > 1 else 'D:/renders/library'
BL = r'D:\renders\blender\blender.exe'; VP = os.path.join(HERE, '..', '..', 'beaver-v3', 'final', 'render_vp.py')
import shutil; shutil.copy(VP, os.path.join(LIB, 'render_vp.py'))
procs = [subprocess.Popen([BL, os.path.join(LIB, 'motion_preview.blend'), '--python', os.path.join(LIB, 'render_vp.py'), '--', '--camera', 'cam_' + c,
                           '--out', 'preview_' + c, '--samples', '8'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for c in ('rodent', 'canine')]
for p in procs: p.wait()
A, B = os.path.join(LIB, 'preview_rodent', 'f_%05d.jpg'), os.path.join(LIB, 'preview_canine', 'f_%05d.jpg')
out = os.path.join(LIB, 'motion_preview.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '60', '-i', A, '-framerate', '60', '-i', B, '-filter_complex',
                '[0:v][1:v]hstack=inputs=2',
                '-c:v', 'libx264', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
# contact sheet: one tile per action (mid frame), both courses
seq = None
try:
    import bpy  # noqa
except ImportError:
    pass
r = subprocess.run([BL, '-b', os.path.join(LIB, 'motion_preview.blend'), '--python-expr', 'import bpy;print("SEQ", bpy.context.scene["seq"])'], capture_output=True, text=True)
seq = json.loads([l for l in r.stdout.splitlines() if l.startswith('SEQ')][0][4:])
F = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 20); tiles = []
for act, (f0, f1) in seq:
    f = (f0 + f1) // 2; t = Image.new('RGB', (640, 380), (250, 247, 240))
    t.paste(Image.open(A % f).resize((320, 360)), (0, 20)); t.paste(Image.open(B % f).resize((320, 360)), (320, 20))
    ImageDraw.Draw(t).text((8, 0), '%s  (f%d)' % (act, f), font=F, fill=(30, 22, 16)); tiles.append(t)
cols = 4; rows = (len(tiles) + cols - 1) // cols; S = Image.new('RGB', (cols * 640, rows * 380), (250, 247, 240))
for i, t in enumerate(tiles): S.paste(t, ((i % cols) * 640, (i // cols) * 380))
S = S.resize((S.width // 2, S.height // 2)); S.save(os.path.join(LIB, 'motion_preview_sheet.jpg'), quality=85)
print('PREVIEW', out, os.path.getsize(out), 'sheet', os.path.join(LIB, 'motion_preview_sheet.jpg'))
