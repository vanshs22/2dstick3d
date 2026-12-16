# Reference analysis, first pass (3 new videos)

Method: one frame every 2 s (contact sheets), scene-change count from ffmpeg (threshold 0.3), file probe.
Not done yet: full-motion viewing, audio, per-shot timestamps, lens and camera-height estimates.
Everything below is observed in those frames unless marked ASSUMPTION.

| Video | Length | Size | Hard cuts (ffmpeg) | Watermark |
|---|---|---|---|---|
| 1 The Scientists' Insane Time Test | 40.0 s | 720x1280, 30 fps | 2 (most joins are dissolves or moving pictures) | none seen |
| 2 Car Stuck on Train Tracks | 83.9 s | 720x1280, 30 fps | 19 | @Celyxi |
| 3 How Did Trains Drop Off Passengers | 54.1 s | 720x1280, 30 fps | 30 | Segment Zero |

## Shared visual language (observed)
- Characters: white bean heads, big round eyes with black pupils, thick black outlines, thin limbs, small bodies. Close-ups
  enlarge the head to fill the frame (v1, v3). Rosy cheeks and moustaches on some characters (v3).
- Costume and prop identity per character: orange hard hat, purple hat with rose, porter cap, green jacket. Same look across shots.
- Hybrid construction: the characters read as flat graphic cards or very thin 3D; the worlds are dimensional with depth,
  rim light and shallow focus. Blueprint board, newspaper, "DAD'S RULES" poster are flat 2D inserts.
- Colour: saturated, one dominant family per film. v1 primary (orange tower, blue sky), v2 cool blue/white and green,
  v3 warm autumn red/gold/teal. No muddy greens.
- Sets: every scene has lettered signs (LONE STAR, WILLOW END, FOUR SUMMERS LATER, TWO YEARS LATER), a story-specific
  prop set and 3 depth layers (foreground rails or plants, midground actors, background hills or buildings).
- Effects: smoke, steam, sparks, rain, water surface, ice cracks, motion blur on fast subjects, dust.
- Captions: word by word, white bold with black outline, bottom centre, about 3/4 down the frame.
- Camera: almost never static. Extreme angles in v1 (top-down tower, falling, face close-up), low trackside angles and
  interior POV in v2 and v3. Wide, medium, close-up mix inside one beat.
- Edit: title-card time jumps in v2. Many joins are dissolves or whip moves, not hard cuts (v1 has only 2 hard cuts).

## Against our Final A and B (from frames I looked at)
- A: set dressing and colour are close. Characters are small in wide frames; heads rarely fill the frame; props are plain.
- B: light and shadow are better, but the palette is green-heavy and the character look changes per shot.
- Neither has the reference's lettered signs everywhere, the dissolve-heavy joins, or the effects density.

## ASSUMPTIONS (not checked)
- Reference worlds are 3D renders (Blender or Unreal style). The frames suggest it, the files do not prove it.
- Characters are camera-facing cards or thin 3D. Needs a frame-by-frame look at turning shots.
- Lens, camera height and exact speeds are not measured.

## Next steps
1. Per-shot timestamps and a 6-frame strip for every shot (needs full decode, cheap, no GPU).
2. Run `ricks-clips-check` on these three; add their numbers to the 10-video reference set.
3. Pick what to implement from the blueprint (see chat): it is much larger than one GPU credit or one session.
