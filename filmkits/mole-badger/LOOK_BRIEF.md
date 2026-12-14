# Mole vs badger: LOOK BOARD brief (gate 4, 14 Dec 2026)

Inputs in this folder: script_locked.md, vo/mb_vo_locked_words.json (114 s), refs/step1_refs_and_sfx.md (accuracy notes, beats, icon timings), refs/aadi_refs/aadi_ref_01..16.png (aadi's own refs; what each shows is listed at the end of step1_refs_and_sfx.md).

Store EVERYTHING under D:\renders\mole-badger\ (aadi's laptop) or C:\Users\Mohith Raj\Downloads\renders\mole-badger\ (Mohit's). Never write to aadi's C: drive. Run every command hidden (no console windows). Never kill a process you did not launch (verify blender.exe + your own PID). Don't run any glitch scan or checker.

## Look rules (must all pass)
1. Crisp beaver-film visuals (same look as the approved beaver film: clean 3D, bold outlines, warm saturated colours, soft daylight / blue moonlight). Not the Lockopia toon look.
2. Real animal colours and anatomy from aadi's refs:
   - Mother mole (Talpa europaea, ~15 cm): velvet black-grey/dark brown fur, big pale-pink spade front hands turned outward with 5 long pale claws, pink naked snout tip, eyes hidden, no visible ears, short thin tail (refs 01-03, 07, 09).
   - Pups at 4 growth stages: day 0 pink, wrinkled, hairless, blind, curled pile in dry grass (refs 04-05); 2 weeks soft grey-brown fur, pink hands/snout, chubby (06, 08); 3 weeks tiny eyes open; 5 weeks near adult, digging. Cute and readable at phone size.
   - Badger (Meles meles, adult male): grey grizzled body, black legs, white face with two black eye stripes, white-tipped small ears, long front claws (ref 16).
   - Earthworms pink-red, wet (13, 15); larder = side chamber beside the nest with worms packed in the walls (14).
3. Real rigged animals on real animation clips, not blob primitives. Models: see MODELS below.
4. One persistent side-view cutaway diorama: meadow surface + night sky / treeline in the top part, soil cutaway with tunnels, nest chamber (round, yellow dry grass, ref 11), worm larder beside it (14), and later the fortress mound with the nest raised inside above the waterlogged tunnel (12). Layout from ref 10. Surface always visible above the cutaway.
5. Rounded natural tunnels sized so the mole fills ~60-70%; plugs read as packed-soil doors, never square/triangle.
6. Nothing blocks the camera: no roots, grass or props between camera and the animals.
7. Meadow uses many shades (varied greens, wildflowers, molehills of fresh brown earth, a hedge/trees with mixed colours), never one flat green or a plain wall. UK/European meadow by a farm field edge.
8. Little Wild rabbit items (mandatory): a 0:01 SPLIT opening frame, badger walking on the moonlit meadow above, the pink day-0 pups asleep in the grass nest below, one frame; pop-up icons in a clean premium style: heart, red !, purple ?, green food bar.
9. Hero (mother mole) is the most readable thing on screen; first frame must equal the last frame's place/camera/grade (loop).
10. GPU-friendly build (one fixed outline material, no per-frame keyed props).

## Board contents (1080x1920 stills, Eevee, then one contact sheet)
- C01 cast line-up to scale: mother mole, pups at day 0 / 2 wk / 3 wk / 5 wk, badger, worm.
- C02 mother mole close-up (hands, snout) next to refs 01-03.
- C03 badger close-up (face stripes, claws) next to ref 16.
- C04 pups close-up in the grass nest, day 0 (+ small inset of 2 wk fur stage).
- L01 0:01 split frame (badger above, pups below) with a heart icon over the pups.
- L02 night: badger rips the tunnel open, mother plugging it from below (red ! icon).
- L03 nest + worm larder side cutaway, mother feeding (green food bar).
- L04 rain + fortress mound cutaway, nest raised above water; badger on top listening (purple ? icon).
- L05 wide meadow full of molehills at dawn (end/loop frame).
- board_vs_refs.jpg: each animal/set still beside the matching aadi ref.
Save to <root>\mole-badger\look_v1\ and also a phone-size contact sheet board_frames.jpg (<2 MB).

## MODELS
Paid picks (only if aadi buys and saves them to <root>\mole-badger\models\): Superhive "Mole Rigged and Animated" ($16) and RenderHub Nyilonelycompany "European Badger" ($24, .blend). Until they arrive, build the set, nest, larder, fortress, worms and pups first. If aadi declines, model the mole and badger in Blender from the refs with a proper armature and a walk/dig cycle.
