# python mux.py WORKDIR OUT.mp4   (WORKDIR has comp/c_####.jpg)  needs: pip install imageio-ffmpeg
import sys, os, subprocess, imageio_ffmpeg
B = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; out = sys.argv[2]
ff = imageio_ffmpeg.get_ffmpeg_exe()
fc = '[1:a]volume=1.0[v];[2:a]volume=0.32[m];[3:a]volume=0.75[s];[v][m][s]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]'
subprocess.run([ff, '-y', '-framerate', '30', '-i', os.path.join(W, 'comp', 'c_%04d.jpg'), '-i', os.path.join(B, 'vo.wav'), '-i', os.path.join(B, 'music.wav'),
                '-i', os.path.join(B, 'sfx.wav'), '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
print('wrote', out)
