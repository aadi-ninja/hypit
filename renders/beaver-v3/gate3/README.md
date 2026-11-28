# Beaver v3, Gate 3 kit (look A: soft bru3D style)
All renders and check frames run on the PC GPU, never in the cloud.
    D:\renders\blender\blender.exe -b -P render_gate3.py -- [--only env,turn,walk] [--still]
- Check round: `--only <changed part> --still` (one frame per part), push the PNG.
- Full round, once the still looks right: `--only <changed part>`, then encode env_%04d.png -> environment_flow.mp4, walk_%04d.png -> walk.mp4 (30 fps, h264, yuv420p, crf 18).
Push out\ without frame PNGs.
