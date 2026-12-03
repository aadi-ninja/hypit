# Leopard v2b vs v2 vs aadi's photo (turnaround on aadi's laptop)

- **Build:** 6831609 with LOOK=1, built into the new folder gate3\leo_v2b in 67.6 s. The SDF cache hit: build_v2b.log has no "baked" and no skimage or python3 errors.
- **Render:** frames 109-112, 118-122, 125 and 127 with render_vp at 16 samples, 0.98 s per frame (v2 took 8.3 s per frame).
- **Sheets:** the photo on the left; the v2 row on top, the v2b row below.

## Verdict: v2b is a step back. Do not use it.
The wedge head idea is visible in the side view (a flat cranium, a longer, boxier muzzle). But the build has new breakages that make it read worse than v2.

1. **Big unspotted white areas.**
   - The top of the head and a saddle running along the spine from shoulders to rump are plain cream-white, with no coat and no spots. The muzzle is white too.
   - The coat only covers the flanks and legs. Probably the new SDF mesh gets the "plain" material, or its coat mapping misses the top. The build log says "coat on leopard_body", but the top is not coated.
2. **The head looks assembled from separate lumps.**
   - The cranium block, the muzzle block and the cheek or eye bulges show as separate rounded pieces with creases between them.
   - There is a dark "L"-shaped mark on the cheek in the side view.
3. **The mouth is a thick black bar**, like a grin, in the front, 3/4 and side views. The photo has a thin dark lip line.
4. **The eyes are worse than v2.**
   - They are now huge, bulging pale-green spheres with a black lid band straight across the top, and they read as googly. Seen from the front, the head looks like a frog or an owl.
   - The catchlight is small now (good). The photo's eyes are narrow, level, sunk under the brow, with amber-green irises.
5. **The ears are small upright discs** on top of the head, not low, wide and round. From the back they read as two pegs.
6. **Whiskers:** they now come from the muzzle (fixed), but in the 3/4 view they still fan out from far back along the cheek too.
7. **Body:** the outline is less sausage-like and has a dip behind the shoulders, but the white saddle hides it. The legs and paws are unchanged: thin legs and blob paws with lighter, unspotted feet.
8. **Dense tiny head spots:** not visible. The head top is white with no spots at all.

## What to fix first
- The coat material and mapping on the whole SDF body and head (no white areas).
- Blend the head parts into one surface.
- A thin lip line instead of the bar.
- Smaller, set-in, narrower eyes.
- Ears low and wide.
- Then check the dense small head spots again.
