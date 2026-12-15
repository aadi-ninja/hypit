# Mother rabbit vs red fox: LOOK BOARD brief (gate 4, 15 Dec 2026)

Template: the mole vs badger look board that aadi APPROVED (style_ref/mole_look_v1_board.jpg), same approach, with its weak spots fixed (see "Fix vs mole v1").
Inputs here: script_locked.md (120 s), vo/rf_vo_locked_words.json, refs/step1_refs_and_sfx.md (species facts, beats, icon times, what each aadi ref shows), refs/aadi_refs/aadi_ref_01..15, style_ref/beaver_contact_sheet.jpg (the beaver film look = the target look).

## Machine rules (Mohit's laptop LAPTOP-7HTFPR7R)
- Store EVERYTHING under C:\Users\Mohith Raj\Downloads\renders\rabbit-fox\ only.
- Every command runs hidden (Start-Process -WindowStyle Hidden, no console windows). Turn Windows power throttling off for your Blender processes (hidden processes get EcoQoS-throttled), normal priority.
- Never kill a process you did not launch (keep the PID from launch AND verify image name blender.exe). The honeybee render (if any) on this laptop keeps priority; check RAM/GPU first.
- No glitch scan, no checker session.

## Look rules (all must pass)
0. aadi 15 Dec 7:40 PM IST: "dont change the colour of rabbit make it brown rabbit in all frames". The mother is the SAME warm brown (wild agouti brown, refs 01/02/13) in every still and every light: no grey, no colour shift between frames; night/rain grades must keep her reading brown. Furred kits (day 10, day 18) are brown too, not grey. Only the hairless day-0 kits are pink.
1. Crisp beaver-film visuals: clean 3D, bold dark outlines + inner crease lines, warm saturated colours, soft daylight / blue moonlight, rich detail. NOT "AI slop" (RULEBOOK L35): no blocky bodies, no wedge tails, no placeholder blobs, no flat colour fills. Before building, look for the beaver film's .blend on this laptop (search the renders root for beaver*/prairie* .blend); if found, match its camera lenses, lighting rig and environment density. If not on this laptop, match style_ref/beaver_contact_sheet.jpg.
2. Real colours/anatomy from aadi's refs (step1 file lists each):
   - Mother: EUROPEAN rabbit (Oryctolagus cuniculus): grey-brown agouti, pale belly/chin, rusty nape patch, big dark eyes with a catchlight, pink-lined ears (~7 cm, NO black tips), long whiskers, white tail underside, strong back legs. Colour from refs 01, 02, 13, 14 only; refs 03/04 are domestic grey = pose/nest only.
   - Kits (5), 4 stages: day 0 deep pink, hairless, eyes shut, ears folded, curled pile in white belly-fur + dry grass (ref 12); few days paler pink pile (11); day 10 short brown fur, eyes just opening (10); day 18 fluffy mini rabbits, juvenile face (14). Cute: big round heads, short snout, readable at phone size.
   - Fox: red fox (Vulpes vulpes) adult: russet-orange, white chin/chest/cheeks, dark tear lines eye-to-nose, amber eyes, black-backed ears, black "stockings" legs, bushy tail with white tip (refs 07, 08, 15; dig pose 05, sniff pose 09). Reads SCARY on strikes (L25): brow down, hot amber iris, open jaws with fangs.
3. Real anatomy sculpted in-house (aadi declined buying models): smooth subdivided bodies, one continuous surface, tapered legs with separate toes, proper armature posed per still (not T-pose-ish), fur shown with crease-line fur tufts / a fixed fur-card or hair layer that stays GPU-friendly. Faces readable at 270 px.
4. One persistent side-view cutaway diorama: European meadow at a farm-field edge (hedge, a few trees in mixed colours, wildflowers) on top; soil cutaway below with the breeding stop (short dead-end tunnel sloping down to a round fur-lined nest chamber, ref 04/06/12) and, off to one side, the warren under a bramble bush (ref 03/06) with several sloping tunnels and holes. Surface always visible above the cutaway.
5. Tunnels rounded and natural, sized so the mother fills ~60-70% (L15); the fox's head fits but his shoulders jam. Sealed door = packed-soil plug with grass on top, never a square (L12). Holes irregular with a swollen rim and worn grass (L26).
6. Nothing between camera and the animals (no roots, grass, props in front).
7. Many shades (L31): varied greens, clover, buttercups/daisies, darker tufts, fresh brown spoil at holes, hedge and trees in mixed greens/yellows. Never one flat green or a plain wall.
8. Little Wild rabbit items (L34, mandatory): 0:01 SPLIT opening frame (fox trotting on the moonlit meadow above, five pink kits asleep in the fur nest below, one frame); pop-up icons in a clean premium style: heart, red !, purple ?, green milk bar.
9. The mother is the most readable/saturated hero when she's in frame; first frame and last frame share place/camera/grade (loop).
10. GPU-friendly build: one fixed outline material, no per-frame keyed props; check GPU load on the first test render.

## Fix vs mole v1 (aadi's known weak spots there)
- Bodies must not be blocky; tails real shapes (fox brush, rabbit scut).
- Soil is crafted, not flat brown: layered loam bands, pebbles, small stones, damp darker patches near the nest, subtle texture/speckle, chamber walls with a soft rim shadow.
- Babies BIG ENOUGH in the wides: in the split frame each kit must be clearly visible (frame the nest so the kit pile is >= 20% of the frame width; bring the cutaway camera closer rather than showing the whole meadow).
- Water/rain must look like rain (streaks + wet darkening soil), not a blob.

## Board (1080x1920 stills, Eevee, label in the top-left like the mole board)
- C01 cast line-up to scale on the meadow: mother, kits day 0 / day 10 / day 18, fox (labels with real sizes: rabbit ~40 cm, fox ~70 cm body, day-0 kit ~40 g).
- C02 mother close-up (face, ears, whiskers, agouti fur) with aadi refs 01/02/13 in a strip below.
- C03 fox close-up (face markings, amber eyes) with refs 07/08 below.
- C04 kits close-up: day 0 pink pile in white fur + dry grass, inset of the day 10 eyes-open stage; refs 12/10 below.
- L01 0:01 SPLIT frame: night, fox trotting on the meadow above, five pink kits asleep in the fur nest below, heart icon over the kits.
- L02 night: fox head forced down the stop, jaws a few cm from the kits, shoulders jammed at the tunnel mouth, red ! over the kits.
- L03 dawn cutaway: mother nursing in the stop, kits' bellies round, green milk bar icon.
- L04 hidden door: mother on the surface pressing the soil plug with her nose, grass on top; cutaway shows the sealed tunnel and kits below.
- L05 rainy night: rain on the meadow, soil darkening; kits in one cuddle pile with dry grass; fox on top frozen, head cocked, listening; purple ? icon.
- L06 morning wide (end/loop place): mother leading the fluffy day-18 kits across the meadow to the warren under the bramble, kits clearly readable, heart icon.
Then: board_frames.jpg (3x4 contact sheet, < 2 MB) and board_vs_refs.jpg (each animal still beside its aadi ref).

## Output
Save to C:\Users\Mohith Raj\Downloads\renders\rabbit-fox\look_v1\ (sources in ...\rabbit-fox\look_src\, with the build script, e.g. run_board.py, so later gates reuse the same models/set).
Push the JPG stills (each < 1.5 MB) + board_frames.jpg + board_vs_refs.jpg to this repo branch claude/project-thread-mdk143 under filmkits/rabbit-fox/look_v1/. Do not push .blend files.
