# Camera director (web/camdir.js)

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

`plan(beats)` turns a beat list into `cinema.js` shots; `qcShot()` checks framing. Test: `node stickworld/tools/camdir_test.mjs`.

## Rules (measured from the reference video and the shot-director / cinematic-skills packs)
- Take length 3.4-5 s. Camera moving ~77 % of the time. Mix: push-in 53 %, pull-back 22 %, tilt/crane 13 %, lateral/arc 12 %.
- A move every ~2.2 s, each 0.6-1.3 s, speed peak ~40 % into the move (`E.ref`). Holds never freeze: lens creep (`camAt`).
- One main move per shot. Move lands on the narration word it names. About one hard cut per video; place or time change = 3-6 frame dissolve (`shot.dissolve`).
- Kinds: hook and payoff low (1.2 m), talk and react eye level (1.55 m). Hook/talk/react push in, reveal/payoff pull back, travel tracks.
- Alternate azimuth so no two takes share a setup (180-degree rule is the author's job: pass `side`).

## 9:16 coverage
Horizontal fov = 0.5625 x vertical. Two actors 1.3 m apart need ~2.8 m at fov 55. `fitDistance()` sizes the group at the CLOSEST point of the move, so a push-in never crops a face. Camera stays >= 1.5 m from any subject.

## Gates (hard: no render while failing)
`qcShot` samples 3 moments per shot: subject in front of lens, >= 1.5 m, inside the central 90 % of the frame. Still to add: raycast occlusion (subject hidden >= 5 frames), camera inside geometry, face cut by frame edge.

## Not done
Moves are not yet synced to word timings (`motion.js beat()` does that by hand). No whip-pan, no crane kind. Occlusion needs the scene BVH.
