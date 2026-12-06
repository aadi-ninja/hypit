# Wombat v6 test frames (60 fps output numbers k), scaled to 540x960

Rendered on aadi's laptop from film.blend built on 33a5de4, then patched with patch_v6a (a281e23). Used render60.py with --samples 12 --pct 100 at 1080x1920.

- 36 frames at 3.32 s/frame, one instance, including scene load.
- In-between check (grey mean abs diff): f2-f3 0.15, f3-f4 0.24, f2-f4 0.30, and f3 is 0.15 from the f2/f4 average. f13-f14 0.62, f14-f15 0.62, f13-f15 1.11. The in-betweens are real (not copies) and sit between their neighbours.
- No black or blank frames.
- RAM per instance at full res: peak working set 2.92 GB, peak private (commit) 5.11 GB.
