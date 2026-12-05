# Creative audit v2: why Tudor 2 still fails (and what the first audit got wrong)

Method: I re-read the four previous documents, looked at the Tudor 2 animatic as 0.5 s sheets and as full-size key frames (3.6 s, 14.9 s, 16.8 s, 21.8 s), and
at the final-quality frames of the full render that had reached 321 of 770 frames (pond, wharf, hold, diagram, Calcutta). Judgement below is from those frames, not from the metrics.

## What the first audit got right and wrong
- **Right:** static worlds, repeated sets, eye-level cameras, no captions, no walking. These were real and are now fixed in the machinery.
- **Wrong, or only half right:** it treated *quantifiable proxies* as the goal: independent motion, number of locations, camera-height classes, foreground objects,
  lint results. Tudor 2 hit those numbers (independent motion 0.225, 8 locations) and still does not look directed. A frame can have parallax and still be a weak picture.
  "Independent motion" also counts a barrel sliding past the lens as film quality. That is not the same as the references' staged action.
- It also blamed "no foreground / no activity" for the pasted-on look. The more important cause, visible in every key frame, is **staging and eyelines**: people stand
  and look at the camera, not at the story.

## Technical improvements that did NOT improve perceived quality
| change | effect on the picture |
|---|---|
| independent motion 0.015 -> 0.225 | barrels and trees slide by; the subject is no more interesting |
| 3 -> 8 locations | places differ in colour but are each a few simple blocks; none feels lived in |
| rigs at a fixed lens | moves are honest dollies, but they start and end on arbitrary framings |
| auto-placed foreground objects | a barrel at the bottom corner is clutter, not composition |
| shot lint passes | the document is complete; the shots it describes are not good |

## What is creatively unsuccessful (seen in the frames)
1. **Opening hook (0-1.6 s).** A high aerial of tiny figures on a flat blue pond and one pine. No question, no object that makes you ask "why?", no scale. The references open by diving into the
   thing the story is about (a dragon's mouth with a rod entering it).
2. **Merchants (3.0-4.9 s).** Three same-height cards in a row, each making the same laughing face from the same animation. They do not look at each other, at Tudor or at the ice.
   Nothing physical happens (no slap on a shoulder, no wiped tear, no turn away). The orbit adds no information. Tudor is not even in frame.
3. **Voyage (4.9-6.0 s).** One shot of a ship model sliding past. There is no heat, no weather change, no sense of the crossing, no scale reference. "Across the equator" is not shown.
4. **Prediction (6.0-8.2 s).** A purple U-shape with blocks that scale down and a blue box that rises. It is a UI graphic. The audience is not scared for the ship because there is no ship.
5. **Sawdust (8.2-10.5 s).** A huge close-up of one head, cropped at the hat; the work is out of frame. The sawdust is pale balls. 180 tons (10.5-12.0 s) is two small figures and a few stacks.
6. **Calcutta (12-17.4 s).** The dock crowd faces the camera (eyelines wrong: they are "staring" at the lens). The key frame at 16.8 s ("had survived") shows a street corner and the corner of a floating block cut off by the
   top of the frame. The payoff has no build-up, no light change, no hush, no reveal of the ice's condition.
7. **Reason (17.4-21.2 s).** Arrows and labels on a dark grid for four seconds. This is exactly the static diagram the brief forbade.
8. **Ending (21.2-24.4 s).** The merchants' faces go blank in a row (three heads, counting-house wall behind), then a bazaar where nothing is the point of the shot. No memorable last image.
9. **Editing.** 13 shots in 24 s: every shot is a half-formed idea. Complex actions (packing, lifting) are given 1.5 s; nothing gets a beat to land. Pace is uniform.
10. **Lighting.** Animatic has none. In the final-quality frames the pond has a blown white specular blob, depth of field smears foreground cargo and does not separate the subject, the hold is lit by one flat
    ambient, Calcutta noon is flat blue. There is no per-scene mood: no rim light on characters, no shafts, no colour contrast between key and shadow.
11. **Character acting.** Same bean-head with two or three face variants. Hands never touch objects. No weight shifts, no turns toward events, no run/lift/throw. Group = clones.
12. **Assets.** Barrels are banded octagons, ships are one scan, stalls are boxes, sawdust is spheres. Poly Haven scans (barrels, crates, lanterns, cannon, Dutch ships) were available and unused.
13. **Continuity.** Characters change place between shots with no motivation; no object is carried from one shot to the next.

## Root causes (creative, not technical)
| # | root cause | consequence |
|---|---|---|
| 1 | Shots are designed from the camera outward (rig + fg + layers) instead of from the dramatic event inward | a camera with a purpose but nothing to see |
| 2 | No eyeline or attention system: characters do not look at, turn to or touch the story object | the frames feel pasted and the story does not read |
| 3 | No sequence structure: each shot is an independent illustration of a sentence | no build, no surprise, no consequence |
| 4 | Staging is by coordinates, not by composition (thirds, size contrast, overlap, silhouettes) | rows of heads, empty skies, cropped hats |
| 5 | Performance is a state (emotion = laugh) not an action with onset, peak, recovery per person | clones |
| 6 | Procedural primitives where scans exist; no per-scene light | low richness |
| 7 | Timing compressed to fit 24 s of narration | no beats |

## What changes in this phase (and how it will be judged)
Judged by looking at final-quality frames of three proof sequences, not by metrics. Details in `VISUAL_BIBLE.md` and `STORY_ENGINE.md`.
