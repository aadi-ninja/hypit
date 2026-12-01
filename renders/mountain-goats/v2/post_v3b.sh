# all post-build passes, in order, on v3b/film.blend -> v3b/film_p.blend
cd "/c/Users/Mohith Raj/Downloads/renders/mountain-goats/v3b"
B=../../blender/blender.exe; V=../../hypit/renders/mountain-goats/v2; P="$PWD/film_p.blend"
$B -b film.blend --python $V/chase_cam_v3.py -- "$P" save 2>&1 | grep -E "SAVED|Error|Trace"
for s in dew_cam_v3 frame_fix_v3; do echo "== $s"; $B -b "$P" --python $V/$s.py -- save 2>&1 | grep -E "SAVED|PICK|Error|Trace"; done
echo "== pad_cam"; $B -b "$P" --python $V/pad_cam_v3.py -- save 2>&1 | grep -E "PAD|SAVED|Error|Trace"
echo "== chase2"; $B -b "$P" --python $V/chase_cam2_v3.py -- 1.5 save 2>&1 | grep -E "SAVED|Error|Trace"
echo "== kid"; $B -b "$P" --python $V/kid_cam_v3.py -- 0.24 save 2>&1 | grep -E "HEAD|SAVED|Error|Trace"
echo "== nursery"; $B -b "$P" --python $V/nursery_cam_v3.py -- save 2>&1 | grep -E "NUR|SAVED|Error|Trace"
echo "== holds"; $B -b "$P" --python $V/holds_v3.py -- save 2>&1 | grep -E "HOLDS|GAP mum|SAVED|Error|Trace"
echo "== brake"; $B -b "$P" --python $V/brake_v3.py -- save 2>&1 | grep -E "BRAKE|SAVED|Error|Trace"
echo POST DONE
