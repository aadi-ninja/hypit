# Render the close-up motion preview (beaver camera on top, wolf camera below) into a 720x1280 mp4.
#   python renders/library/motion/make_closeup.py [lib_dir]      (needs motion_closeup.blend from closeup.py)
import os, sys, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = sys.argv[1] if len(sys.argv) > 1 else 'D:/renders/library'
BL = r'D:\renders\blender\blender.exe'; VP = os.path.join(HERE, '..', '..', 'beaver-v3', 'final', 'render_vp.py')
shutil.copy(VP, os.path.join(LIB, 'render_vp.py'))
procs = [subprocess.Popen([BL, os.path.join(LIB, 'motion_closeup.blend'), '--python', os.path.join(LIB, 'render_vp.py'), '--', '--camera', 'cam_' + c,
                           '--out', 'closeup_' + c, '--samples', '8'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for c in ('rodent', 'canine')]
for p in procs: p.wait()
A, B = os.path.join(LIB, 'closeup_rodent', 'f_%05d.jpg'), os.path.join(LIB, 'closeup_canine', 'f_%05d.jpg')
out = os.path.join(LIB, 'motion_closeup.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '60', '-i', A, '-framerate', '60', '-i', B, '-filter_complex', '[0:v][1:v]vstack=inputs=2',
                '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
print('CLOSEUP', out, os.path.getsize(out))
