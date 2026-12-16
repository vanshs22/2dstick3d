# Status, 2026-12-16 (branch `claude/peaceful-maxwell-y030s6`)

## Outputs
| File | What |
|---|---|
| `experimental/mromi_style/final/final_A_remotion_threejs_toaster.mp4` | Final A: Remotion + three.js, full 30.3 s toaster story, gpu19 plus finishing pass |
| `experimental/mromi_style/final/final_B_blender_toaster_12s.mp4` | Final B: Blender (bpy 4.2, Cycles), 12 s, v3 cameras, graded |
| `experimental/mromi_style/rounds/gpu15..gpu19/` | kit GPU rounds (video, checks, box logs) |
| `experimental/mromi_style/rounds/bl2*, bl3*, bl4*/` | Blender parts (v1, v2, v3) |
| `experimental/mromi_style/rounds/blender_compare/` | Blender v1 and v3 clips |
| `skill/rick-stickman-3d`, `skill/rick-stickman-blender` | the two skills; zips in `dist/skills/` |

## Done
- Read the Drive master skill and guide, compared with ours (`skill/rick-stickman-3d/references/MASTER_SKILL_COMPARE.md`); adopted recorded-voice path, voice lint, story types.
- Camera grammar: HOLD gate, Dutch roll, shift, idle, line boil, first-frame guard, sparse sound bed.
- Kit rounds gpu15 to gpu19 (analyse, fix, render). Checker 21 -> 22 of 24 with the finishing pass.
- Blender skill written; bpy 4.2 locally; GPU box script; clip v1, v2, v3. v3 fixes the man too small or hidden, duplicate table shots, cropped shovel shot.
- Read the two new references (WinkLore/cartoon-shorts-kit, Sen Yapardin zip): `skill/rick-stickman-blender/references/NEW_REFERENCES.md`.

## Measured
| Clip | Checker | Notes |
|---|---|---|
| Kit gpu19 + finish, 30 s | 22 of 24 | misses: shots per minute 21.8 (10.7-21.6), camera moving 100 % (92-100 %) |
| Kit, first 12 s | 16 of 24 | new pictures per s 29.5 vs 18.7-25.5, dissolves 0.12 s vs 0.21-0.38 |
| Blender v3, 12 s | 14 of 23 | green hues 55 % vs 0-23 % (largest), new pictures per s 28.6, shots per minute 25.0 |

Kit is the closer match. Blender has deeper light and shadow; two earlier blind viewers split on which they preferred. No new panel was run on v3.

## Needs doing
1. Blender palette: re-render with olive grass, teal tree crowns, desaturated foliage (about 0.15 USD). Re-grade, re-check.
2. Blender character look varies between shots (hat and glasses read differently per lens).
3. Blender is 12 s; a full 30 s version needs about 10 parts (about 0.4 USD).
4. Second story: not started. Proposed topic: Venice wooden piles ("Inside the System"). Needs the topic confirmed. Then script, `new_video.sh`, beats, catalog coverage, any missing props with Sculta, plan, gates, stills, render, checker, panel.
5. Master-skill gaps not built: foreground wipe, shape-match dissolve, screen dive. Not linted: turn at 50-70 %, a time cue before the turn.
6. Kit shot count: 11 shots in 30 s (21.8/min) is above the references; merge two shots or lengthen two.
7. Rotate the Vast API key (it was pasted in chat).

## Vast
Instances I created were destroyed (last: 66189182). Instances 65963923, 66186430, 66188116 and 66192663 appeared on the account and are not mine; I did not touch them. Credit at last check 0.348 USD.
