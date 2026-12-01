# v3 film: camera passes after build_film_v3.py
Run in this order on the built film.blend (saved as film_patch.blend), then re-render the changed frames:
1. chase_cam_v3.py  OUT.blend save  - opening chase (0-5 s): hard cut to the leopard drop, wider meadow wide, over-the-shoulder, front camera picked clear of rock with both animals in frame
2. dew_cam_v3.py  save              - shot 16 (30.3-33.8 s): camera follows the dewclaws
3. frame_fix_v3.py  save            - shot 27 (56-58.6 s) pulled back so the wolf never hides the goat; shots 33-34 (71.3-74.6 s) whole leopard in frame
4. hoof_cam_v3.py  save             - shot 12 (19.85-23.7 s): hoof close-up follows the hoof, the leg no longer brushes the lens
Changed 60 fps frames: 1-305, 1191-1425, 1819-2029, 3361-3519, 4279-4477 (odd only for the 30 fps cut).
