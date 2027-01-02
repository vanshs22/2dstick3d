# Reference study: 13 Rick's Clips shorts, every frame (2027-01-02)

Source: the owner's Drive folder `2dstick3d` (13 MP4s, 720x1280 except storm_oil 480x854, 30 fps, 40-84 s).
Videos are in `refs/videos/drive/` (gitignored). Per video in `refs/deep/<id>/`:
- `gauge/`: every frame measured by `.claude/skills/ricks-clips-check/scripts/measure.py` (frames.csv, shots.csv, transitions.csv, summary.json, stills/). `strips/` are not committed (94 MB; rebuild with the same command).
- `shots/<id>.json`: `tools/analyze_ref.py` (camera move per shot, dissolves, colour).
- `sheets/s_NN.jpg`: one frame every 0.5 s, timestamped (all were opened and read).
- `transcript.txt`: sentence start times.
- `VISUAL_NOTES.md`: beat table, hook, camera, characters, world, captions, pacing, top 10 techniques.
Our delivered Dirty Dish measured the same way: `refs/deep/_ours/dirty_dish/report.md`.

## 1. Numbers (all 13, every frame)
| | median | range |
|---|---|---|
| length | 61.7 s | 40-84 |
| words per second | 3.7 | 3.5-4.05 |
| words | 220-246 for 60 s | |
| shots (detector) | 20 | 9-33 |
| median shot | 2.6 s | 1.35-6.5 |
| longest shot | 10.3 s | 2.7-15.2 |
| camera moving | 96 % of frames | 86-100 |
| push / pull share | 61 % / 28 % | |
| default move | push + pan right + tilt down; reveals are pull + pan left + tilt up | |
| joins | dissolves in 11 of 13 (median 0.25 s; 0.08-0.17 s inside a scene, 1.0-1.4 s for a time or scale jump); train_dropoff is 30 hard cuts | |
| frames identical to the previous | 32 % (new pictures 18.7-25.5 per s) | 14-45 % |
| mean luma / saturation | 111 / 121 (0-255) | 87-139 / 72-164 |
| loudness | -14.0 LUFS, true peak -2.0 dBTP | |
| caption band | 67-74 % of frame height | identical in all 13 |

## 2. What the eyes see (from 48 sheets and 78 full stills)
**Story.** Frame 1 is the strangest line shown literally, already moving (a man buried with a bell on his finger, a cannon at the lens, a hammer on a bent loop). Every sentence gets its own literal picture that lands on its noun within 0.0-0.5 s. Readable in-world text carries the plot (signs, labels, a clipboard, "DAYS SINCE LAST CRASH"). One calm hold of 5-8 s sits before the payoff. The end returns to the first picture or lands a reversal gag.

**Camera.** Always drifting, eased. Angles change all the time: top-down into a coffin, a cross-section of the ground under a grave, low angle up a loop, aerial over a road, in-car POV, prop extreme close-ups, huge wides with tiny people. Scale contrast is constant: a head filling half the frame, then a figure 3 % tall under a moon. Places change through dissolves, a pass-through (down a barrel, through a window), whip blur, a white flash at act breaks, or an iris.

**World.** Rich lit 3D, from painterly low-poly (grave_bell) to near-photoreal game renders (roller_coaster, instinct_crash). Always a deep space: sky with clouds and moon, horizon, fences, rows of things, crowds. Light is motivated and coloured: string lights, lanterns, candles, dash glow with bloom, god rays, window shafts. Each scene has its own palette and time of day (dusk pink, night blue, dawn peach, amber interior), so a place change reads at once. FX at turning points: snow, rain, splash, smoke puffs, sparks, dust, steam.

**Characters.** Cream-white circle head, near-black outline 3-7 % of head width, a soft shadow wedge tinted by the scene light (blue at night, warm rim at sunset). Bean torso, stick legs, mitt or dot hands, about 3-3.5 heads tall. Faces are a few stock decals swapped on the beat (half-lid deadpan, ring-eye panic, grid teeth, closed-arc joy, sweat drop, blush). People are told apart by hat and coat colour. Props are drawn at hero size and lit like the world.

**Captions.** White heavy rounded sans, thick black outline, 1-3 words per chunk, centred, in the 67-74 % band, timed to the voice.

## 3. Our Dirty Dish against them (same tools)
18 of 24 checks in range. Outside:
| check | ours | theirs |
|---|---|---|
| new pictures per second | 13.0 | 18.7-25.5 |
| light change inside a shot (luma IQR) | 2.2 | 6.1-13.5 |
| shots per minute | 25.0 | 10.7-21.6 |
| loudness | -13.6 LUFS | -15.6 to -14.0 |
| sharpness (Laplacian var) | 409 | 527-2499 |
| fine detail (edge density) | 7.4 % | 5.9-19.6 (median 12.0) |
| warm/cool (R-B) | 48.7 | median 14.8; ours has 13 % blues against a median 33 % |

What the eyes add (`docs/handoff_dirty_dish/images/storyboard.jpg` beside any sheet here):
1. Every shot is at eye height facing a wall. No top-down, cutaway, low angle, aerial or POV. No sky or horizon.
2. One green room is on screen for about 60 % of the film. The references change place or time of day every 8-15 s.
3. No scale contrast: the doctor is the same size in most shots.
4. The light is flat inside a shot and the same warm cast everywhere. No practicals that glow, no blue scene.
5. Heads are peach. Theirs are cream-white with a tinted shadow wedge.
6. Few readable signs or labels carry the plot.
