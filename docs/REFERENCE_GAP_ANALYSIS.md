# Reference vs ours: what the motion strips show (this session)

Method: 8-10 fps consecutive-frame strips (3 s, 12 per row) of the reference clips (`refs/videos/rick/yt_CartArmy.mp4`, `Ref-1.mp4`) next to strips of our proofB.mp4. Caveat: I cannot play video; dense strips are the closest substitute and they were used instead of single-frame contact sheets.

| Observation in the reference | Ours (before this pass) | Consequence |
|---|---|---|
| A new picture every ~0.7-1.2 s. Narration word "twists" = macro insert of the string rake, "frog's open mouth" = macro of the bell. Most shots show an OBJECT or MECHANISM, not a person. | One 5 s wide shot of four people in a row. | Information per second was a fraction of the reference. |
| Characters are largely rigid bodies. Performance is carried by the face (brows, eyes, mouth), head turns, a few big pose changes and by the camera. | We spent effort on body cycles; faces were small in frame. | Body mechanics are NOT the main gap; framing faces large with a readable cause is. |
| Reveals are camera moves: pull-back from the emperor's face to the whole army; push from the rake to the farmer. | Static or slow drifts, no reveal. | Added reveal/pull shots in the director. |
| Environment is dense and layered (banners, arches, grass, crowd) with depth of field. | Empty brown deck and sky fill half the frame. | Director frames subject + cause tight; sky/empty deck are rejected by size rules. Set richness is still a gap (Calcutta set is flat). |
| Subjects 25-45 % of frame height, thirds placement, cause visible in the same frame. | 5-12 % (tiny) or cropped. | Framing solver (below). |

## What was built from it
`web/director.js`: narration -> beats (event kind, actors, object, emotion) -> shot plan (establish / insert / action / reaction / two-shot / reveal with variety rules) -> camera solved from subjects (scored search over bearing x pitch x size with safe-area, line-of-sight, free-space-ahead and no-character-in-front tests; unframeable shots fall back to another type or are dropped) -> per-actor performance tracks (staggered by rank and role).
`tools/animlint.mjs`: sliding, frozen active poses, abrupt pose jumps, yaw flips, group sync.
Cut-aware motion blur: the blur pass treated a hard cut as camera motion and smeared the first frame of every shot (seen as streaked frames in the A2 sheet); fixed.

## Honest limits (not done in this pass)
- Rig is still 2D bean cards on billboards. Crouch/hide/kneel/reach exist as poses in `char.js` but no new body-mechanics rig was built; the reference does not need one to look good, but a hide-behind-object behaviour is not implemented.
- The director is rule/lexicon based (no language model). Unknown verbs fall to a generic beat. It is not story-aware beyond event kinds.
- No transition director, no audio sync re-check.
