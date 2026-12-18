# Production QA, round 4 (wrong_way)

Branch `claude/peaceful-maxwell-y030s6`. Diagnostic renders only: 270x480, 8 samples, CPU. No GPU, no full-film high-quality render.

## Counts reconciled
24 shots (64.24 s, 9:16) are the film. The 33 "frames" in the render log are the 24 main shot frames plus 9 extra keyframes of the action shots. The shot list was not changed. `output/storyboard/frames/shot_###.png` has the 24 mains.

## Fixed this round
| Shot | Before | Now |
|---|---|---|
| 004 wheel insert | dark, unreadable | per-shot soft fill light (`FILL_E` in storyboard.py), wheel, rim, wing and ground separate. Still low in saturation and flat: not a pass for contrast |
| 006 lamps | flat pink discs | hooded black housing, recessed domed red lens, rim ring, one point light per lamp that follows `ra.lamps(on)`. Core is still a little hot |
| 009-011 interior | cream band above heads, white ceiling | cabin light moved from under the headliner (car z 1.70) to z 1.30 and set to 70; headliner runs to the windscreen; windscreen header rail and side header rails added; window glass alpha 0.22 to 0.5, darker. Lenses widened, cameras tilted down. 011 re-rendered after the final rail change |
| 017 geography | red and green slabs | slabs deleted. Orange cones along the corridor the train sweeps, a path of white chevrons leading off the line. Reads from the aerial |
| 018-019 steam | already volume puffs (`ha.steam_plume`) | unchanged; judged by eye: grey plume with direction, no stacked spheres |
| 022 sign | text cropped by the camera | panel 1.1x0.86 with border, 5 text lines, camera pulled back 0.7 m. Text from the story claim (Emergency Notification System). The phone number is a fictional 555 placeholder; the crossing ID is invented too. Replace both before release |
| 024 ending | flat wide | low camera (0.85 m), longer lens, barrier up and mountain behind, happy faces: reads as closure of shot 001 |
| Sun / sky balance | sun about 1:1 with sky, shadows faint | warm_autumn sun 4.6 to 8.0, sky 0.7 to 0.5, exposure 0.40 to 0.30. Sun layer change rose from 0.7-6 to 5-21 |

## Layer ladder on five shot types
`output/layers/layer_contact_sheet.jpg`, `layer_report.json`, one `*_layers.json` per shot. Each layer's mean change and share of changed pixels are recorded.
| shot | type | low layers | verdict |
|---|---|---|---|
| 001 | wide | none | all layers contribute |
| 012 | medium | Air | expected: haze grows with distance, subject near |
| 010 | close-up, interior | Sun, Air | expected: roof blocks the sun, no haze depth |
| 007 | vehicle | Air | expected, same reason |
| 017 | environment | none | all layers contribute |
Sun diagnosis: the sun lamp was working (warm light on the road, shadows in the difference image) but was about the same strength as the sky, so it read as small. This was a balance problem, not broken lighting. Fixed by the balance change above.

## Reference vs ours
`output/comparisons/reference_vs_ours.jpg` (+ `.json`, `human_assessment.json`). 24 pairs, each with ref, ours, shot, size, metrics and a human note. Metrics: saturation, brightness, warmth, palette (hue histogram), detail, sky share, horizon, fore/mid/back balance, subject size and position.
- Pairs come from the `ref` field of each shot. Several references show other scenes (kitchen, ice, newspaper, bridge in rain): those pairs are style comparisons only and are marked so in the human notes.
- Across all 24: ours is more saturated (0.57 vs 0.31), much warmer (0.60 vs 0.25), darker (0.44 vs 0.56), with less detail (0.40 vs 0.54) and less sky (0.03 vs 0.06). Across the 7 train pairs, which are the fair ones: saturation 0.59 vs 0.42, warmth 0.59 vs 0.50, brightness 0.49 vs 0.52, detail 0.37 vs 0.54, sky 0.06 vs 0.12.
- Mean metric match is 39 %. By eye, shots 003, 008, 014, 016, 017, 022, 024 are good; 004, 009-011, 021 are weak.
- Next grade work: cut saturation and orange, lift detail (texture / small objects), more sky.

## Blender vs Remotion
`output/ab/blender_vs_remotion.jpg`, `output/ab/REPORT.md`. Three shots, same GLBs, same cast, same positions. Cameras and world differ (see the report), so no overall winner is claimed.

## Shot status (270x480 diagnostic)
Pass: 001, 003, 005, 007, 008, 012, 013, 014, 015, 016, 017, 018, 019, 020, 022, 023, 024.
Weak: 004 (flat), 006 (hot lens core), 009, 010 (face too large vs the reference), 011 (faces in shade, Maya cut at the edge), 021 (sign small, dad faces the camera instead of the sign), 002.
Interior must-see gates for 009-011 still fail on `visible` because the faces fill the frame by design.

## Not done
- Remotion scene has no matching world and no explicit cameras.
- No higher-resolution preview yet: not every shot passes.
- AO-cavity materials, Air volume layer, per-layer .blend saves and per-layer qa_check from the layer-ladder source repo.
- `qa_check` z-fight warnings remain on all four exported assets.
- Blender 5.3.1: only 4.2 and 5.0.1 were run. See docs/BLENDER_VERSION_COMPATIBILITY.md.

## Next
1. Grade pass against the train references (saturation, warmth, detail, sky) and re-run `ref_side.py`.
2. Fix 004, 011, 021, then render a 540x960 preview of the full set.
3. Give the kit scene explicit cameras and a matching world, then redo the A/B.
