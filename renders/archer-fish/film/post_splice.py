# Re-post only a frame range of the 60 fps film and splice it into the already-posted master (audio reused as is).
#   python post_splice.py <post.py> <src dir with film_60fps.mp4 + anchors/meta/sfx> <old master.mp4> <out.mp4> <A> <B> --vo .. --words ..
# A..B are 1-based video frame numbers (video frame k = 60 fps render frame k+1). Grade smoothing warms up from A-40.
import sys, os, subprocess, time
POST, SRCD, OLD, OUT, A, B = sys.argv[1:7]; A, B = int(A), int(B); rest = sys.argv[7:]
code = open(POST, encoding='utf-8').read().split('# ---- video pass')[0]
sys.argv = [POST, SRCD, OUT, '--fps', '60'] + rest
g = {'__file__': POST, '__name__': 'post_splice'}
exec(compile(code, POST, 'exec'), g)
W, H, SRC, TMP, frame = g['W'], g['H'], g['SRC'], g['TMP'], g['frame']
# grade() from the video pass section, copied verbatim
vp = open(POST, encoding='utf-8').read().split('# ---- video pass')[1]
gsrc = vp[vp.index('import numpy as np'):vp.index('f = 0; N = W * H * 3')]
exec(compile(gsrc, POST, 'exec'), g); grade = g['grade']
t0 = time.time(); W0 = max(1, A - 40); N = W * H * 3
seg = os.path.join(TMP, 'splice_seg.mp4')
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-vf', 'select=between(n\\,%d\\,%d)' % (W0 - 1, B - 1), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '60', '-i', '-',
                        '-vf', 'eq=saturation=1.18:contrast=1.04:gamma_r=1.02:gamma_b=0.98', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', seg], stdin=subprocess.PIPE)
f = W0 - 1; n = 0
while True:
    buf = dec.stdout.read(N)
    if len(buf) < N: break
    f += 1; im = grade(buf)
    if f >= A: enc.stdin.write(frame(im, f).tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.wait()
assert n == B - A + 1, 'segment frames %d != %d' % (n, B - A + 1)
print('segment %d-%d posted (%d frames) in %.0f s' % (A, B, n, time.time() - t0), flush=True)
fc = ('[0:v]trim=end_frame=%d,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[s];[0:v]trim=start_frame=%d,setpts=PTS-STARTPTS[c];'
      '[a][s][c]concat=n=3:v=1:a=0[v]') % (A - 1, B)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', OLD, '-i', seg, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264',
                '-preset', 'medium', '-crf', '16', '-threads', '0', '-pix_fmt', 'yuv420p', '-r', '60', '-c:a', 'copy', '-movflags', '+faststart', OUT], check=True)
print('SPLICE DONE', OUT, 'in %.0f s' % (time.time() - t0))
