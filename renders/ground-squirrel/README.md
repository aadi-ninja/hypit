# Ground squirrel vs rattlesnake (Lockopia style)

Look board v1 (gate 4), Blender 4.2.3, EEVEE Next.

- `src/squirrel.py` California ground squirrel from the Prairie Dog rig by sadcats (CC BY, FBX source). Coat zones are per-vertex masks painted on the 'base' pose.
- `src/snake.py` northern Pacific rattlesnake built on the Black Mamba rig by animalanimator (CC BY): procedural body tube + viper head skinned to the real bones, 8-segment rattle.
- `src/gsset.py` yard, mound, holes, oaks, and the soil cutaway with tunnel + nest.
- `src/toon2.py` 3-band toon + Line Art ink (screen-space thickness).
- `src/lookboard.py` run: `blender -b --factory-startup --python src/lookboard.py -- OUT res=1080 samples=16`

Assets (not in repo): assets/pd/source/prairie dog export.fbx, assets/black_mamba_animalanimator.glb (see /mnt/project-files/ground-squirrel/models/README.md).
