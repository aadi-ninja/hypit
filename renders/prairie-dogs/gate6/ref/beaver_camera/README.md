# Beaver camera study (aadi fix 10)

The data comes from the beaver round 6 film file `film_r6d.blend` (copied to `D:\renders\prairie-dogs\ref`, opened read-only in Blender 4.2 headless).
The prairie numbers come from the full-film `D:/renders/prairie-dogs/full/film.blend` (v3).
I sampled every 2nd frame at 60 fps. Both films use one animated camera, a 30 mm lens and 1080x1920, so the difference is all in how the camera moves.

| | beaver r6 | prairie v3 |
|---|---|---|
| camera holding still (moving < 0.05 m/s and turning < 2 deg/s) | **4 %** of the time | **42 %** of the time |
| move speed, median / p90 | 0.33 / **3.30 m/s** | 0.03 / 1.17 m/s |
| turn speed p90 | 68 deg/s | 68 deg/s |
| tilt range (down -, up +) | **-78 to +25 deg** (straight down to looking up) | -24 to -7 deg (always a shallow look-down) |
| camera height range | **-0.74 to 3.48 m** (inside the burrow up to high overhead) | -1.71 to 1.45 m |
| yaw range (which side it looks from) | **172 deg** (orbits the set) | **18 deg** (always the same front side) |
| hero height on screen, median / p90 | 0.106 / **0.306** of frame | 0.077 / 0.191 of frame |

## What the beaver camera does that the prairie camera doesn't

1. **It never stops.** It's always drifting, pushing or orbiting. The prairie camera holds dead still 42 % of the time.
2. **It orbits.** It looks at the set from many sides (172 deg of yaw). The prairie camera stays on one side-on view (18 deg), which is why it reads as a flat cross-section.
3. **It changes height a lot.** It goes from about 3.5 m overhead (tilt down to -78 deg, near top-down) down into the burrow at animal eye level, and even looks up (+25 deg). The prairie camera stays in a narrow look-down band.
4. **It's fast on the beats.** It moves at up to 3.3 m/s on transitions, then settles. The prairie camera tops out around 1.2 m/s.
5. **It gets closer at the peaks.** The hero fills about 30 % of the frame height in its close moments (p90), against 19 % for the prairie.

The framing is close on average (median subject distance 2.4 m beaver vs 2.6 m prairie). The gap is in movement, angles and height.

Files: `beaver_cam_frames.json` / `prairie_cam_frames.json` hold every sample (t, lens, loc, fwd, tilt, hero distance/screen x,y,h). `camera_compare.json` has the stats.
