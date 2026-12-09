# System audit: why the Tudor video falls short (evidence, root causes, fixes)

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Benchmark: `REFERENCE_FILM_ANALYSIS.md`. Evidence: our Tudor animatic and its code, measured with the same tools as the references.

## Measurements (Tudor vs the 13 distinct references)
| measure | references | Tudor | reading |
|---|---|---|---|
| independent motion, whole film (`indep_all`: share of tracked features the camera model cannot explain, median) | 0.12-0.41 (median 0.17) | **0.015** (one 2.7 s test clip 0.03) | about 10x flatter |
| independent motion during camera moves (`indep_moving`) | 0.17-0.45 | 0.045 whole film; 0.26-0.32 in the best 2.7 s clip | good only where the shot has depth variety |
| edge / detail density | 0.086-0.157 | 0.092 | **not the gap** |
| distinct locations in 24-64 s | about 8-15 | 3 sets used 4 times (wharf, hold, Calcutta pier) | gap |
| camera heights used | 0.3 m rail-level to 30 m aerial, top-down, POV | 1.05-2.0 m on every key, 8 of 10 between 1.4-1.8 m | gap |
| share of each zoom made by the lens (fov) | near zero (dolly, real parallax) | 21 % of total (fov changed up to 52->38 within a move) | partly a lens zoom, mostly distance |
| character actions | walk, run, fall, grab, throw, lift, crowd reactions | `stand` x3, `dig` x1; zero walks; the same laugh loop for 5 s | gap |
| captions | burned in, word by word | none (the engine can draw them; the film never turned them on) | gap |
| resolution / quality settings | n/a | the same measurements on full-quality and FAST frames agree (indep_moving 0.263 vs 0.315) | **not the cause** |

## What the measurements prove
The low independent motion is not the render mode and not the detail level. In most Tudor shots every object stands at about the same
distance from the camera, so a "dolly" looks like a zoom (no parallax); and in the holds nothing in the scene moves by itself. The references
put something near the lens, something in the middle and something far away in every shot, and keep boats, smoke, crowds and characters moving.

## Root causes by category
### A. Creative direction
| problem | root cause | solution |
|---|---|---|
| The film "reads as illustrations" | I wrote the narration first and only then looked for pictures; there was no visual direction (palette per beat, world design, camera language) and nothing that CAUSES visual spectacle | Story-to-spectacle step: for every claim write the physical event that proves it (see FILM_PRODUCTION_SYSTEM.md section 2); visual direction sheet before any shot |
| The story gives little to show | "He shipped ice and it survived" is one idea | Expand it into places and events the viewer can watch: harvest, loading, crossing the equator under a high sun, the hold, the heat vs sawdust cross-section, the dock, the counting house |

### B. Storyboard and shot design
| problem | root cause | solution |
|---|---|---|
| One camera move per sentence; the storyboard has a camera column but not the subject, layers or action | the template (time, line, goal, camera) was written for camera timing | New shot document with 15 fields plus a lint that rejects shots without subject action, background activity or foreground/middle/background layers |
| Zero inserts or cutaways | no shot type existed for "the object in macro" or "the mechanism" | Insert and diagram shot types with asset requirements |
| 14 rows but only 5 real shots | rows were lines, not shots | Shots are designed from what the viewer sees; a shot may span two lines |

### C. Assets and environments
| problem | root cause | solution |
|---|---|---|
| The same place repeated | Boston wharf appears twice and Calcutta is the same `pier` prop plus sand and palms | One distinct set per story location, each with its own architecture, palette, time of day |
| Worlds are static | water is a still plane, the ship never moves, no flags, smoke, birds, crowd loops | `world activity` registry: rocking ships, scrolling water, flapping flags, smoke, gulls, crowd idle loops, instanced crowds |
| Characters "pasted in" | standing on the ground with a blob shadow in rows facing the camera; nothing passes in front of them | Stage them in depth, add foreground occluders, grounding checks, characters walking through the set |
| Props look toy-like (sawdust as pale balls, plain pier planks) | one primitive per object, no detail passes | Prop quality pass per set (sheet check) |

### D. Character animation
| problem | root cause | solution |
|---|---|---|
| No walking, running, turning | the `walk` action exists in `char.js` and no scene ever used it; no path-following | Walker: path + speed -> planted-foot walk cycle, turn to face target, stop and blend to idle |
| Same pose and face for seconds | emotion switched by time thresholds; `perform()` tracks exist but Tudor never used them | Performance tracks per character per shot, staggered reactions for groups |
| Hands never touch things | few hold/work roles used | Interaction assets: pour, shovel, pack, lift, hand over, point, and checks |

### E. Cinematography
| problem | root cause | solution |
|---|---|---|
| Moves feel artificial | every move was a straight interpolation from pose A to pose B, with fov changing 20-30 % and `lookAt` interpolated, no foreground | Rig presets that move the camera through space at fixed fov: dolly, track, orbit, crane, pedestal, low-hero, over-shoulder, POV |
| Zoom disguised as dolly | `lintMoves` measured size only (distance x tan(fov/2)), so it could not tell a lens zoom from a dolly | New lint: fov may change at most 5 % in a move unless marked deliberate; parallax lint: at least one near object in dolly/track/orbit shots |
| No variety of height | the eye-height default | Height lint across a film (at least 3 height classes) |

### F. Rendering and technical
Not a cause of the flat look (see the table). Real technical gaps: no crowd instancing, no water animation, no per-set light rigs beyond sun +
fill (`TIMES` presets), a single DOF setting, and no per-shot rendering preset. Solution in FILM_PRODUCTION_SYSTEM.md section 5.

### G. Editing and post-production
| problem | root cause | solution |
|---|---|---|
| Edited like assembled | 4 takes only, every join a dissolve or a flash | Transition plan per join (whip, match, wipe by foreground object, dissolve for time), cut on action |
| Sound did not match events | a looped music bed, generic whooshes, one hit | SFX list generated from the shot's events (pour, hammer, splash, crowd laugh, wind, waves), ambience per place, a silence before the reveal |
| No captions | captions were built into the engine but the film never called them | Captions on by default from the word timings |

## Verdict on the question "is it the GPU / resolution?"
No. The measurements agree between full-quality and animatic frames. The film is weaker because of direction, storyboard, sets, character action
and camera design.
