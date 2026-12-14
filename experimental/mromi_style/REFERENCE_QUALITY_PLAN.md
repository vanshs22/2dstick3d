# Plan: reference-like quality with the skill, Sculta and three.js

Status (14 Dec 2026): phases C, D and E are built and checked on CPU (`rounds/cpu1/`, 8 s of story 22 with voice). **Phase A passed**: a 5 s, 720x1280 clip with voice rendered on a rented RTX 3060 in 129 s with GL `angle-egl` (`rounds/gpu8/`, about $0.17 in total for the eight rounds it took to get the box script right). Phase B (reference distance numbers with `ricks-clips-check`) and the tuning half of phase E are still to do.

| Item | State | Note |
|---|---|---|
| C gates PACE, LONGTAKE, HEADFILL, PROPSCALE | DONE | `check/check_reference.ts`, hard, waivable. They fail story 22 today (PACE 2.84 w/s, LONGTAKE, HEADFILL x3): the story needs rewriting. HEADFILL is limited to MS and MW (a wide opener cannot have a 15 % head) |
| C `joins` default, 6-frame dissolve | DONE | `story.joins` (default dissolve4), `dissolve.py` DISSOLVE_FRAMES=6. Seen in the CPU clip. The outgoing shot is held, not running |
| C `setPieces[3]` + `sign`, `hero`, handheld removal | DONE | schemas + lint rules `setpieces` (WARN until a story opts in), `hero`, `handheld`; docs in SKILL.md and PLAN_FILES.md. fstop default 8 fixture fixed |
| C effects kit | DONE | `set/effects.tsx`: Glint, Burst (spark, puff, drop). Glint and sparks seen on CPU. Sweat stays the rig's own drop |
| D Sculta pipeline | DONE | `tools/build_sculta.py`, `assets/src/*.sculta`, `assets/models/*.glb`, loader reads .glb, catalog `src: sculta`. Coin pilot passes as a watertight GLB; "reads as metal under the stage light" is NOT yet judged in a rendered frame |
| D 16 missing props | DONE as shapes | egg, glass, jar, frisbee, chip, toaster, fridge, sink, keyboard, door, window, plate, tin, ticket, coin, pocket_watch. Flat PBR colours only, no ambientCG textures yet. Only the pocket watch and the magnifier are in a rendered frame |
| D hero scale + stylise on import | DONE | `hero` (longest side, in head heights), `stylise()` in `Mdl` (albedo saturation x1.22) |
| E sunlit saturated grade | PARTIAL | sunny_day: sun 1.5 to 1.9, fill 1.33 to 1.05, sat 0.95 to 1.14, contrast 1.05 to 1.14. Measured effect on CPU stills: +3 to +4 % saturation. Not compared with the reference sheet; needs the GPU loop |
| E faces brightest, two colour families | TODO | not started |

Not done: ambientCG textures for Sculta props; re-dressing stories 15 to 21 and 23, 24; one full 45 to 65 s story.

## 0. The main correction

`REALISM_PLAN.md` aimed at a photographic look: real-size props, shallow focus, grain, handheld, short shots.
Duet's measurement of the ten references (`REFERENCE_GAP.md` on branch `duet/ricks-quality`, 164 shots) says the
references are the opposite on most of those points. The target is therefore "stylised, saturated, deep focus,
big readable props, long travelling takes", not "photoreal". Real models, PBR and HDRI stay, but they serve that look.

| Dimension | Reference (measured) | What REALISM_PLAN did | Decision |
|---|---|---|---|
| Length | 39-67 s, 3.4-3.9 words/s | 28-30 s, 3.0 w/s | allow 45-65 s, raise pace |
| Shot length | median 1.8-5.5 s, long takes 5-12 s | cap 3 s | allow 1.2-8 s, one long take per story |
| Joins | 113 of 154 are ~6-frame dissolves | hard cuts | dissolve is default |
| Camera | never locked, forward travel, no shake | handheld offered | drop handheld, chain 2-4 eased keys |
| Focus | deep focus in 139 of 164 shots | f/2.8 everywhere | f/8 default, shallow only on a close-up |
| Post | no grain, no lens artefacts | grain 0.03, chroma aberration | both 0 |
| Props | held/table prop about 1 head tall | catalog real size (tiny) | hero scale 0.8-1.2 head tall |
| Heads | head about 1/5 frame width | small in wide shots | frame so head is 0.15-0.25 of width |
| Sets | detailed, story-specific, lettered signs | one generic facade | 3 defining set pieces plus one sign per scene |

Duet already changed the rules for these (R0-1 to R0-9). None is checked in a rendered frame.

## 1. Phase A: get one real GPU frame (blocker for everything else)

Goal: one 5 s demo mp4 rendered on a GPU with a GL flag that really uses the card.

- Test `632de52` once on the cheapest reliable box. Budget stays inside the user's $0.15 total Vast spend.
- Pass condition: probe log shows an NVIDIA renderer string (not SwiftShader), the 150-frame demo finishes, an mp4 is fetched.
- If chromium cannot reach the GPU in the container: try a base image that ships the NVIDIA GL/EGL libs, or run the
  three.js renders through a headless-GL path other than Chrome. Decide from the probe log, not from guesses.
- Exit rule stays: destroy on every exit path, verify the instance list is empty.

## 2. Phase B: measure before fixing

One demo frame set per reference-style story (22 first), then run `ricks-clips-check` on it. This gives the first real
distance numbers (shot length, pace, camera motion, saturation, head size) instead of a critic's opinion.

- Add a side-by-side sheet: our frame next to a reference still of the same shot type.
- Make `ricks-clips-check` a gate in `review.sh`. A story is "done" only when every measured metric falls inside the
  reference range, plus a human look at the sheet.
- Re-analyse the reference videos only for what the checker does not measure: prop hero scale, set-piece density, effect
  frequency (~3 of 4 shots), light direction. Everything else is already measured.

## 3. Phase C: skill rules (cheap, no GPU)

Fold the table in section 0 into the skill and gates, so any new story starts right:

- Plan schema: `length` 45-65 s allowed, `joins` default `dissolve4`, per-scene `setPieces[3]` plus `sign`.
- Gates: LENGTH 1.2-8 s, new PACE (3.4-3.8 w/s), new LONGTAKE (one 5 s+ travelling take), HEADFILL (0.15-0.25),
  PROPSCALE (hand props 0.8-1.2 head). Remove the handheld rig from the tool list; defaults fstop 8, grain 0, CA 0.
- Effects kit (open): glints, sweat drops, sparks, dust as cheap sprites/particles. Needed for the "effects in 3 of 4 shots" metric.

## 4. Phase D: assets, with Sculta as the gap filler

Order of preference, one rule per object: Poly Haven CC0 model, then Kenney or Quaternius CC0, then Sculta.

- Missing today: egg, fridge, sink, jar, keyboard, toaster, door, window, glass, coin, ticket, frisbee, chip, pot, plate, tin.
- Sculta is GPL-3.0, so it is an external tool only. Commit the output GLBs, never its code.
- Pilot first: one coin from Sculta (lathe), GLB export, then an ambientCG texture and PBR in three.js. Pass if the coin
  reads as metal under the stage light in a rendered frame. Only then do the rest in one batch.
- Stylise on import, not after: saturate, thicken silhouettes, scale to hero size (section 0), so real models do not
  clash with the stick-armed characters.
- Sky, terrain, scatter and blending (`REALISM_PLAN` 3b) stay, but run after the props, and only for exteriors.

## 5. Phase E: look in three.js (needs the GPU to tune)

- Keep: HDRI image-based light, AgX, n8ao, LUTs, soft shadows, bloom.
- Change: sunlit saturated grade as default (40 % of references), faces brightest surface, two colour families per shot.
- Tune on 3 to 4 stills per round, not full videos. Cheapest way to iterate on GPU time.

## 6. Phase F: roll out

1. Re-dress 22 (pilot), then 19, 20, 21, then 15 to 18 (they fail 112, 224, 82 and 29 hard gates today).
2. Per story: plan, gates, a 5 s demo, `ricks-clips-check`, sheet, then one full render.
3. Up to 5 GPU rounds in total (Duet's loop), each with a stated budget and a stated question.

## 7. Budget and rules

- GPU only for Phase A, B and E rounds, after the plan and fixes are done, destroyed right after.
- So far about $0.30 spent across probes, rounds and demos, no video produced. About $4.7 of credit remains (estimate).
- Phase A is the gate: until it passes, extra rented time buys nothing.

## 8. Not verified

- (14 Dec) The CPU round proves the pipeline and the new effects draw. It does not prove the look matches the references.

- Whether the 3060 is usable from chromium in the rented container.
- Whether Duet's rule changes make frames better. Nothing was rendered after them.
- Sculta has never been run, its GLB quality and texture path are untested.
- Reference stats come from Duet's `REFERENCE_GAP.md`, which I read but did not re-measure.

## Decisions for the user

1. Accept the correction in section 0: stylised, saturated, deep focus over photoreal. This reverses part of `REALISM_PLAN.md`.
2. Approve Phase A (one GPU test of `632de52`, a few cents) as the next paid step.
3. Approve the Sculta coin pilot.
