# Beaver pilot v2: GPU render kit

Run on the render PC (Blender at D:\renders\blender\blender.exe).

1. Render frames (EEVEE, soft shadows, 30 fps, 841 frames):
   `D:\renders\blender\blender.exe -b beaver.blend -P render_gpu.py -- D:\renders\beaver-v2\frames`
2. Composite captions and labels: `pip install pillow numpy imageio-ffmpeg`, then
   `set FRAMES=D:\renders\beaver-v2\frames` and `python overlay.py 1 841` (writes D:\renders\beaver-v2\comp).
3. Mix audio and encode: `python mux.py D:\renders\beaver-v2 D:\renders\beaver-v2\beaver_v2.mp4`
