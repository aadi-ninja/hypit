# Reference Shorts: camera and caption notes (measured on aadi's laptop)

| id | title | channel | length | size |
|---|---|---|---|---|
| 9k_UeVDf-0Y | Why Ducks Sleep With One Eye Open | Zack D. Films | 28.7 s | 608x1080, 30 fps |
| TZrML7oGRI4 | Never Skip this Rail in a Puppy Box | bru3D | 168.2 s | 608x1080, 30 fps |

The source mp4s are pushed as they are. A crf 28 re-encode came out larger than the source, because YouTube only offered 608x1080 without a JS challenge solver.

Files:
- contact_1s_*.jpg: one frame per second, 10 columns, 180x320 tiles, with the second shown top left.
- refs_*_4fps.zip: 360x640 frames at 4 fps (f_0001 = 0.125 s).
- caption_position_grid.png: one frame of each video with lines every 5 % of the height.

## Captions
- **bru3D captions**
  - One word at a time, sometimes two ("a cardboard", "its littermates").
  - Lower-case white text in a rounded sans (Poppins-like semibold), with a thin dark outline and no box.
  - Small: the x-height is about 3 % of the frame height, and a word is about 15-25 % of the frame width.
  - **The caption centre sits at about 68-69 % of the height** (between the 65 % and 70 % lines), centred horizontally. It is in the same place in every shot.
- **bru3D labels**
  - Labels that name a thing ("day 1", "whelping box", "week 1", "3 ft / 90 cm", "85 F", "scale", "guard rail", "playpen") are bold yellow, sometimes green or blue, with a dark outline.
  - They sit on the object in the scene, in the top half of the frame, and stay up for 1-3 s.
- **Zack D captions**
  - Two to four words per caption ("on the left does", "each duck's brain").
  - White bold sans with a soft drop shadow and no box.
  - **The caption centre sits at about 77 % of the height.**

## Camera
- **bru3D: no hard cuts in 168 s** (ffmpeg scdet, threshold 12).
  - It uses one camera that glides and turns between subjects. It always keeps them in view and rests while a sentence is spoken.
  - For each detail it explains, the camera pushes in close until that detail fills about 40-60 % of the frame. It holds there while the sentence is spoken, then pulls back to the wide set for the next idea. Examples:
    - the puppy on the floor (10-15 s)
    - the puppies in the box, labelled "week 1" (21-28 s)
    - the bowl (52-58 s)
    - the scale (66-74 s)
    - the gap under the rail (84-96 s)
    - the puppy's face (100-102 s)
  - A wide "where are we" view (the whole laundry room and box) comes back about every 15-30 s.
  - The camera stays high, looking down at about 35-50 degrees, so the floor is always the background.
  - Moves are slow and smooth (ease in and out), with no shake.
- **Zack D: almost no hard cuts either** (1 detected, at 11.0 s). Instead it uses fast whips and push-ins with motion blur (2 s, 10-11 s).
  - It opens on a wide establishing shot (0-2 s), moves to a mid shot (3-4 s), then a macro close-up where the eye fills the frame (5-9 s, on "outer eye / open / inner eye / closed").
  - Next comes a see-through brain cutaway while it explains the brain halves (12-20 s). Then it returns to the eye macro (21 s) and pulls back out wide for the payoff (23-28 s).
  - The zoom lands on the word: the camera arrives on the detail just as the narrator names it.
  - The camera sits low and close to the ground, with a shallow depth of field.

## For the porcupine film (my reading, for the coordinator)
- Move the caption centre to about 68 % of the height, as bru3D does, with 1-2 words per caption. The v004 captions sit at about 79-80 %.
- aadi (07:44Z): zoom-ins "only in places needed". Do not push in on every line, only where the narration explains a specific part.
- Explain with push-ins on the part being named, held through the sentence, for example:
  - the quills on "QUILLS"
  - the crest on "THE CREST"
  - the paw on "A PAW"
  - the face on "ITS FACE"
- Pull back to a wide shot between ideas. Keep one continuous glide with no hard cuts.
