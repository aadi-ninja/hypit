# Leopard v2 vs aadi's photo (turnaround on aadi's laptop)

Build: b7bebc3 with LOOK=1. I ran `build_gate3.py -- D:\renders\porcupine-leopard\gate3\leo_v2 turn`; it took 112.5 s. I rendered frames 109-112, 118-122, 125 and 127 with render_vp at 16 samples. That took 8.3 s per frame.

## Files
- `face_v2_vs_photo.jpg`: the photo, then front (f110), 3/4 (f121) and side (f125), then the eye from the photo above our eye.
- `body_v2_vs_photo.jpg`: the photo, then side (f109), 3/4 (f111), front (f110) and back (f112).
- `contact.jpg` and `frames/`: all 11 frames.

## Better than v1
- The body and head are smooth now. The facets are gone from the outline.
- The neck is longer, and the head is carried forward.
- The front legs are no longer fat tubes. The tail has a dark tip.
- The eyes are almond-shaped and pale green-gold, with pale fur round them.
- There are more whiskers, and they are white.

## Still wrong against the photo
1. **The head is still a rounded blob, not a leopard skull.**
   - It has no brow ridge, no stop between forehead and muzzle, and no cheekbones. The muzzle is a soft bump.
   - From the side, the muzzle is too short and too deep, and the whole head reads like a house cat or a plush toy.
   - In the photo, the face is a broad wedge: a flat forehead, a strong muzzle and a heavy chin.
2. **The face reads sad, not like a calm hunter.**
   - The black brow strokes slope down at the outer ends.
   - The eyes droop and carry a huge round white catchlight. The photo's eye is a narrow, level almond with a small highlight.
3. **There are no whisker pads, no mouth line and no chin.**
   - The photo has spotted whisker pads, a dark lip line and a pale chin. We have a plain face with a nose stuck on.
   - The nose is a flat pink triangle. The photo's nose is a broad, pink-brown nose leather with dark edges.
4. **The whiskers sprout from the wrong place.**
   - In the side and 3/4 views, they start at the cheek and neck, behind the eye. They should come out of the muzzle pads.
5. **The head spots are wrong.**
   - The photo has dense, tiny spots on the forehead and cheeks, getting smaller towards the nose. We have sparse, large, round dots.
   - The head is also paler than the body, so the head looks like a separate piece. The colour changes in a visible ring at the neck.
6. **The colour is posterised.**
   - The coat and face show hard-edged patches of light and dark tan, like a camouflage pattern, especially on the side face.
   - The photo's fur changes tone smoothly.
7. **The body is a long, even sausage.**
   - There is no shoulder blade, hip or deep chest, and the belly line is flat. In the photo, the shoulders are wider than the head and the chest is deep.
   - From the front, the head sits on a narrow tube.
8. **The pale chest is a hard-edged white rectangle under the chin** (front view). It should be a soft cream throat.
9. **The paws are still round blobs** with toe lines, and the hind legs are thin.
10. **The ears are better, but the black back of the ear covers too much.** It reads as a black cap from the side.

## Verdict
v2 fixes the faceting, so it no longer looks low poly in the sense of visible flat facets. It still does not look like the leopard in the photo. Fix the head shape first: skull, muzzle, whisker pads, mouth and chin. Then fix the eyes and brows, the dense small head spots, and the body's shoulder and chest. The face is the biggest gap.
