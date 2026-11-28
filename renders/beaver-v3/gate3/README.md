# Beaver v3, Gate 3 kit (look A: soft bru3D style)
Run on the PC GPU from this folder:
    D:\renders\blender\blender.exe -b -P render_gate3.py
Outputs go to out\: turn_*.png, environment.png, env_0001..0090.png, walk_0001..0090.png, times.json.
Then encode with ffmpeg (30 fps): env_%04d.png -> environment_flow.mp4, walk_%04d.png -> walk.mp4, and push out\ (PNGs of the turnaround + environment still, both mp4s, times.json).
