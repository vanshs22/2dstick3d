# Reference-quality audit (repo vanshs22/2dstick3d, branch claude/peaceful-maxwell-y030s6)

**Repository facts differ from the brief.** The brief names repo "Explainerp", branch `feature/explainer-director`, PR #1, commit 7db330d, `projects/unslop5/`, `docs/PLAN-V5.md`. None exist here: there is no PR, no 7db330d, no `projects/` folder. The repo is `2dstick3d`; I worked on the branch this session is bound to. Existing history: 17a5a70 (Tudor film), 6f4e6ba, e4304ec (Phase 2 + proof A/B). Everything below refers to what is really in the tree.

## Pipeline map (what exists)
| stage | where | reusable? |
|---|---|---|
| script/narration, storyboard | `films/tudor2/{shots.json,storyboard.md}`, `STORY_ENGINE.md` (method only; no code ingests narration) | method yes, code no: shots are hand authored |
| world | `sets/place.js` + `archetypes.js` (`bostonWharf`…), `scenes/props_harbour.js` | yes (archetype driven) |
| characters | `web/char.js` (Canvas2D bean cards, 24 emotions, ~60 actions), `motion.js` (`perform` tracks, overlap/overshoot) | yes |
| eyelines / staging / crowd / light | `main.js` lookAt block, `web/staging.js`, `crowd.js`, `lightrig.js` | yes |
| camera | `web/cinema.js` rigs (dolly/crane/orbit/track/over/pov), `choreo.js` presets, `composeCam` | yes, but presets were not used in the final B/A (raw rigs were faster to steer) |
| render | `main.js`: three.js, ink/depth prepass, GTAO, bloom, DOF, motion blur, grade; `render.mjs` (Playwright) | yes |
| assembly | `film.py` (xfade, captions, SFX, music) | yes, not exercised this round |
| QA | `shotlint.js`, `cinema.js lintShotRig`, `checkShot` (in main.js), card lint in `char.js`, NEW `web/qc.js` (pixel-bbox QC + overlay) | partly |

## Problems found, with root cause
| # | problem | root cause | affected | visible effect | correction | verification |
|---|---|---|---|---|---|---|
| 1 | ghosted translucent characters | 5-frame crossfade of two different VIEW canvases when a card's view/facing changed (`o.userData.xf`) | main.js | doubled hats/eyes, half-transparent faces | crossfade removed, hard switch | frames 0,15,30,45 sequence before/after; scene dump showed 5 opaque cards |
| 2 | ghost cards inside the ice | `MeshPhysicalMaterial.transmission` re-renders the opaque scene (cards included) into the block | props_harbour.heroIce | cards visible inside the ice, white streaks from my own crack planes | transmission removed; darker core, internal fracture sheets, bubbles, fresnel rim | A frames after change: solid blue block, no card imagery |
| 3 | camera blocked by pier furniture | archetype props (barrels, crates, bollards at x=±pier half width) lie on the camera path; pier only 3.4 m wide | archetypes.js, scenes | barrel/post fills frame | pier widened to 6 m, near props removed per scene; shots keep camera y above post height | A2/A3 frames |
| 4 | three.js camera looking +z mirrors x | staging done in world x; screen-right is -x | scene authoring | people cropped at the wrong edge | all B layouts re-authored in screen terms; QC overlay shows it | B sheets |
| 5 | collinear stacking | crew placed on the same camera bearing as Tudor | proofA | heads overlap 100 % | Tudor moved to the opposite side of the block; crew bearing 25–40° away | QC overlap numbers |
| 6 | group too small in portrait | 4 people in 2 m width at 5+ m camera distance | B shot design | heads 6–8 % of frame | establishing shot is now 2 people + ice with the others behind; performance beats in close shots (head 15–20 %) | QC head % labels |
| 7 | arms fold ("zig-zag") | hand targets given as [angle, px] relative to a shoulder that moves with torso lean | char.js actions laughBend/slapKnee/touch | folded elbows | laughBend/slapKnee changed to belly/hang landmarks; touch still folds in 1-2 frames (lint 24°) — NOT fully fixed | lint lines in the render logs |
| 8 | QA accepted bad frames | lints run on plans (rig data, spec), not on pixels; no overlap/crop metric | shotlint/cinema | passes with faces hidden | `web/qc.js` measures the card's opaque pixel bbox, head circle, crop, overlap, face behind mesh, eyeline vectors; overlay + `QC=1` | overlay sheets |
| 9 | crew pull = static pose | `pull` action is one pose; no cycle | proofA | held poses | per-frame staggered lean/drop/feet cycles, 0.15 s apart, load lags | A frames; still a 2D lean (no rope-tension deformation) |
| 10 | still weak: ice | no true refraction | heroIce | reads as blue block, not photoreal ice | accepted, documented | |
| 11 | no narration-to-visual director in code | visuals are authored by hand per shot; STORY_ENGINE is a method document | pipeline | quality depends on the person authoring | NOT built as code this round; see architecture doc for the honest status | |

## Not done (honest)
Test C (Calcutta) not started: A and B do not yet pass the gates. Full audio sync, transitions and film assembly were not re-run.
