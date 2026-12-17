# Master audit (round 1 evidence)

Evidence: `experimental/mromi_style/CONTACT_SHEET_round1.jpg` (kit `25_toaster` on top, Blender part 1 below), real GPU render, frames viewed. Reference analysis already exists in `experimental/mromi_style/reference_analysis/` (FRAME_BY_FRAME.md, FIRST_PASS.md, CHECKER_AND_REPOS.md) and `experimental/mromi_style/FILM_SPEC.md`. Not yet moved to `docs/reference_analysis/`; do that as a copy step, not a rewrite.

## Problem sort

| # | Problem | Evidence | Class | Root cause | Files | Fix | Test | Visible result |
|---|---|---|---|---|---|---|---|---|
| 1 | Blender hero has the right parts (hat, glasses, apron, tie; `sbl.py` class at line 333) but proportions differ from the kit man: small head, thin black limbs, no kit-style hands/shoes; I first wrote this as "generic stickman", which was too strong | bl6p1 strip vs gpu21 sheet | Asset | Head radii (0.185,0.165,0.2) and limb thickness are Blender-only numbers, not read from a shared character spec | `skill/rick-stickman-blender/tools/sbl.py`, `scenes/toaster_clip.py` | Build character from a shared spec (head, face, apron, hat, glasses) | Turnaround + expression sheet render | Same man in both renderers |
| 2 | Blender scene empty: tall grass, one table, flat sky | bl6p1 strip | Asset + look | No world kit, no plan reading; `toaster_clip.py` is a hand copy of the story | same | Read plan JSON (spec_export), reuse kit set data; sky gradient + haze; capped grass | Foreground grass share < 25 % of frame | Depth, readable place |
| 3 | Blender framing static, one side-on angle, figure small | bl6p1 strip | Cinematography | Cameras hard-coded, no shot-size cycle | `toaster_clip.py` | Take cameras from `shots.json` | Shot-size histogram gate | WS/MS/CU mix |
| 4 | No captions in Blender output | bl6p1 strip | Editing | Captions only exist in the kit | n/a | Composite captions with ffmpeg from word timings | Caption presence check | Captions at ~70 % height |
| 5 | Kit: many shots have no person (s3, s7, s9 inserts only) | gpu21 sheet | Story/shots | Beats mapped to props, not to a person doing the action | `25_toaster/plan/{beats,shots}.json` | Put the actor in each insert or cut to an over-shoulder | COVER gate | Reads as acting, not a slideshow |
| 6 | Kit: s1 grass fills top half, face small | gpu21 sheet | Cinematography | Wide framing with low horizon | `plan/shots.json` s1 | Tilt down, move closer, head fill >= 12 % | HEADFILL gate (warns only today) | Face readable |
| 7 | Kit: shot lengths off (s10 6.7 s, s9 4.0 s, s1 3.3 s) | checks.txt SHOTLEN | Pacing | Narration chunks not split | `plan/shots.json` | Split long shots at word starts | SHOTLEN gate to hard | 1.5 to 2.7 s shots |
| 8 | Kit: s7 to s8 dissolve ghosts two compositions | checks.txt LINT WARN | Editing | Dissolve used inside one place | `plan/shots.json` | Use cut | Lint (already warns) | No ghost frame |
| 9 | Kit expressions mostly neutral | gpu21 sheet | Animation | `acting.json` sparse | `plan/acting.json` | Per-beat expression + eye target | New expression-coverage check | Visible emotion |
| 10 | Remote render outputs were lost | gpu20 | Infra | HTTP blocked, dump limited | `vast_box*.sh` | Fixed this round: log dump verified on gpu21 and bl6p1 | Files retrieved | Done, verified |

## Not verified
No full video review yet; only still sheets. Kit audio not inspected. A/B fairness test not started. Story-engine audit and Phase 2 items (narrative validation) not started; the kit plan lint partly covers continuity.

## Order
1. Blender: character from shared spec, then world kit, then cameras from `shots.json`, then captions. Render 90-frame part, check strip.
2. Kit: items 5 to 9 in the 25_toaster plan, re-run gate, render, check sheet.
3. Identical A/B on the same 15 to 20 s, same shots, 720x1280 then 1080x1920.
4. Contact sheet for the user; "ready to gen" only after both pass.

Budget: Vast ~$5.1 left, ~$0.05 per kit round, ~$0.06 per Blender part.
