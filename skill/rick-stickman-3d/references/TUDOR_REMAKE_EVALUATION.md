# Tudor remake: final evaluation against the references (phase 6)

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Deliverable state: an **animatic** (360x640 rendered, upscaled to 1080x1920, no depth of field / ambient occlusion / bloom / motion blur) with synthesized
sound, TTS voice and burned-in captions. A full-quality render of the same frames was started separately (`films/tudor2hq`); see the status line at the end.
Story facts used: 1833; about 180 tons shipped Boston -> Calcutta; packed in sawdust; about 100 tons arrived; Calcutta became one of his most lucrative markets.
The merchants laughing, the crowd gasping and the counting-house scene are dramatisation, not quotations.

## Measured: old Tudor vs remake vs the 13 references (same tools on all)
| measure | references | old Tudor | remake | verdict |
|---|---|---|---|---|
| independent motion, whole film (`indep_all`) | 0.12-0.41, median 0.17 | 0.015 | **0.225** | now inside the range |
| independent motion during moves (`indep_moving`) | 0.17-0.45 | 0.045 | **0.368** | inside |
| distinct locations (24 s) | about 8-15 per 60 s | 3 sets, 4 uses | **8** (pond, wharf, open sea, hull cutaway diagram, ship's hold, Calcutta harbour/dock, counting house, bazaar) | matches density |
| camera height classes | low, eye, high, aerial/top-down | eye only | aerial (9 m pond, 8 m harbour), high (4 m crane), eye, low (1.1 m) | matches |
| lens change inside a move | none (dolly) | up to 38 % (21 % of zoom from the lens) | **0 % (all rigs at a fixed lens; the linter rejects > 5 %)** | fixed |
| spatial rigs in the film | dolly / orbit / crane / track | straight A->B interpolation | 5 dolly, 3 orbit, 3 crane, 1 track (+ statics) | built |
| character actions | walk, run, fall, grab, crowd reactions | 3 stand, 1 dig | walks (pond sledge puller, pier carrier, bazaar shoppers), digging, staggered laughs (0.25 s apart), staggered gasps, laugh -> neutral -> shocked faces, waves, claps | improved, not at reference richness |
| captions | burned in | none | burned in | fixed |
| world activity | water, ships, smoke, flags, crowds | none | water scrolls, ships rock, smoke rises, snow falls, gulls circle, motes, derrick lifts blocks | built |
| moves per second | one per 1.9-2.6 s | n/a | one per 1.4 s | **too busy** |
| shot length | median 2.6 s | 3.6 s | median 1.5 s | **too short** (13 shots in 24 s) |
| burst moves (>= 400 %/s, <= 1.2 s) | about 1 per 11 s, mostly in the hook | 3 | **0** | **missing: no explosive hook** |
| velocity peak position | 0.36-0.45 | 0.31 | 0.39 | matches |
| detail (edge density) | 0.086-0.157 | 0.092 | 0.082 | slightly below the low end |
| brightness / saturation | 111 / 123 | 124 / 109 | 99 / 143 | dark diagrams and saturated skies pull the averages |

## What improved (and why, in terms of the new system)
1. **It reads as a story told in places, not a slideshow.** Every line has its own place and a physical event (the cutting, the lift, the laugh, the sinking
   prediction cutaway, the shovelling, the hatch opening, the heat arrows stopping at the sawdust, the ledger).
2. **The camera is in the world.** Foreground objects pass the lens (spruce, barrels, parasols, crates) and moves are dolly/orbit/crane at a fixed lens:
   independent motion rose from 0.015 to 0.368 during moves.
3. **Things move on their own** (derrick, ships, smoke, snow, gulls, crowds), so holds are alive.
4. **Production documents and gates exist** (`shots.json` + `shotlint.js`, `CAMERA ISSUE`, `MOTION ISSUE`, `LOOK` gates) and caught real mistakes during the work
   (label text clipped on its plate, a lens zoom disguised as a dolly, objects outside the frame).

## Remaining weaknesses (not declared solved)
- **Environment richness:** buildings, props and sawdust are still simple geometry; the references have 30+ props per set and architectural detail (mortar, carvings,
  signage). Edge density is below the low end of the references. The diagram hull is a flat purple/brown extrusion.
- **No explosive hook:** zero burst moves; the first second does not hit like the references' dragon dive.
- **Pace:** 13 shots in 24 s is faster than the references (shot median 1.5 s vs 2.6 s); several shots are too short to read their action (S02, S05).
- **Character acting:** one bean-head design with 2-3 expressions per person; no run, fall, throw or lift; the hands rarely touch the props; background crowd members
  repeat; characters are still billboards with a blob shadow (no contact in the animatic).
- **Composition:** some framings crop faces (the close shots in the hold, the crowd close-up), diagram labels are small, and the two-person staging is sometimes in rows.
- **Light and colour:** the animatic has no ambient occlusion, depth of field or bloom (that is the biggest visible difference from the references); averages are
  99 / 143 against 111 / 123.
- **Sound:** synthesized ambience and effects (not recorded), computer voice.
- **Not verified by playback:** I judge the video from sampled frames and measurements, not by watching it with sound.

## What is built and tested vs only planned
| item | state |
|---|---|
| `tools/ref_study.py`, `decode_moves.py`, `sheet_video.py`, reference analysis, audit | built, run on all references |
| `web/cinema.js` rigs (dolly, track, orbit, crane, over, pov, static) | built; dolly/orbit/track/crane tested (`cine_test`), over/pov built but untested |
| lens, parallax, height, distance lint | built, caught real errors |
| `web/walker.js` + corrected walk cycle | built, planted-foot slide measured 0.5 mm/frame vs 36.7 mm/frame body speed |
| `web/activity.js` | built; every function used in the film except `flag` |
| `web/shotlint.js` + `shots.json` (15 fields) | built, used |
| captions, new sound events, music gaps in `film.py` | built, used |
| 8 distinct sets, new props | built, moderate quality |
| run / fall / throw / lift animations, instanced crowds, contact shadows in animatic, per-shot render presets | **planned, not built** |
| full-quality render | started (`films/tudor2hq`); see status |
