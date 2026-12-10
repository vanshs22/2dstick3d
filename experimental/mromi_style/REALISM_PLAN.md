# Realism upgrade plan

Goal: make the three.js cartoon shorts look close to real-world and cinematic. Renderer stays three.js at its best. Render time does not matter, because final renders will run on a GPU. Blender is out unless three.js hits a hard wall. Paths are relative to `experimental/mromi_style/kit/` unless noted. The plan was drafted by a read-only planner pass; Poly Haven asset names are search targets, not verified slugs.

## Repo facts the plan rests on

- The repo holds no assets. HDRIs, PBR textures and models come from outside the checkout.
- Missing assets fail silently. The HDRI loader (`render/Video.tsx:14`), `loadModels` (`set/kit.tsx:142`) and the PBR loader (`kit.tsx:19`) all resolve on error, so a missing file renders flat with no warning.
- Causes of the brown, murky look: REAL mode multiplies AO in brown `#2e2018` (`Video.tsx:163`); one lens blur is forced on every shot (`REAL_CINF = 7`); tone mapping is NEUTRAL unless `X('agx')` is set; fake contact-shadow and halo sprites in `FX` (`Video.tsx:125-145`); one shadow-casting sun plus flat fills.
- CPU limits: `tools/render.sh`, `tools/stills.sh` and `src/engine/tools/stills.mjs` hard-code `--gl=swangle`. The `v4` flag sets AO strength 0 and a 2048 shadow map.
- Camera: no handheld, focus equals subject distance, four fixed FOVs.
- Gates teach gaming: the VARIETY signature includes angle and amount, and DIRECTING.md section 6 advises changing them to pass. Nearly every `angle` in stories 15 to 18 is `"high"`.
- Lint gap: `bare_prop` only catches Bx, Cyl and Pl. Hand-built kits (Car, Monitor, Cam, CoffeePot, Stove, Tin) pass.
- A `both` contact reaches with the right hand only.

## 1. Renderer, lighting and post

Stay in the single pmndrs `postprocessing` EffectComposer.

1. `LOOK_TIER=final|preview` read in `look/look.ts`. Final replaces the `v4` path. Preview keeps swangle at 540x960 for gates, review stills and drafts.
2. GPU path: `render.sh`, `stills.sh` and `stills.mjs` take `GL=${GL:-swangle}`. On the GPU box, benchmark `GL=angle-egl`, `egl` and `vulkan` with `tools/render_bench.sh` and pick the fastest that matches a swangle still.
3. Renderer: soft shadows, sun map 4096 in final, every practical light casts a 1024 map, antialias off, tone mapping left to the post chain.
4. Image-based light through PMREM. Delete the canvas-gradient fallback environment. A missing HDRI throws.
5. AO: add `n8ao` (MIT), radius about 0.5 m, black. Keep the old AOPass as preview fallback for one release.
6. DOF: replace the custom LensBlur with `DepthOfFieldEffect` driven by a physical lens (section 4).
7. Bloom: mipmap blur, threshold 1.0 on HDR values, so only practicals and speculars glow.
8. Tone and grade: AgX or ACES (A/B on the pilot), a `.cube` LUT per scene kind built from reference frames, vignette 0.25, grain 0.03, chromatic aberration only on long lenses. Remove the brown AO tint and the lifted blue black.
9. Motion blur: 4 sub-frames per frame averaged in the shell, final tier only, deterministic.
10. Delete the FX contact and halo fakes once AO and soft shadows work.
11. Light rig per scene kind in `look/scene.ts`: key from the HDRI sun or a window RectAreaLight, fill from the environment only, rim light, practicals from world.json. No ambient or hemisphere light in final.
12. Interiors: bake a LightProbe from a CubeCamera once per place.

## 2. Assets

1. `assets/catalog.json` committed, binaries fetched by `tools/fetch_assets.py`. Entry fields: id, nouns, src, url, sha256, licence, file, scale_to_m, h_m, era, and a probe (top_y, grip, seat_y).
2. The fetcher verifies sha256, converts FBX to GLB, writes `public/LICENCES.md`, and refuses anything not CC0 (or CC-BY with an attribution line).
3. `loadModels` loads GLB by catalog file with Draco and KTX2 support and throws on error. `Mdl` scales by `h_m`. `tools/glb_dims.py` and `tools/model_probe.py` fill the probe.
4. Lint in `skill/rick-stickman-3d/tools/plan_lint.mjs`: `primitive_noun` fails a story noun or landmark that is a hand-built kit instead of a catalog model; `licence` fails any model missing from the catalog.
5. Sourcing targets: desk and table (Poly Haven, Kenney Furniture); chair (Poly Haven); CRT monitor and video camera (Poly Haven, else Quaternius); coffee pot (Poly Haven or in-house lathe GLB); cars (Quaternius, Kenney); coin, ticket, frisbee and chip (in-house lathe or extrude with ambientCG PBR, committed as GLB); pot, pan, plate, stove, potatoes (Poly Haven kitchen sets and scans); street dressing (Poly Haven, Kenney City Kit). Every pick is verified by eye on a probe sheet first.

6. **In-house props with Sculta (final decision).** Where no real asset exists (coin, ticket, frisbee, potato chip, coffee pot, plate, pie tin, and similar small story props), build the shape with Sculta (`github.com/wrong-nebula/sculta`, a pure-Rust headless modeling engine: lathe, loft, bevel, boolean, text, exports GLB).
   - Sculta is an external tool, used only to generate models. Its licence is GPL-3.0-or-later, so it is never bundled or linked into the kit or skill. Only the output GLBs are committed, listed in the catalog with `src:"sculta"` and the Sculta script kept beside them as `assets/src/<id>.pipe`.
   - Sculta GLBs carry only flat PBR factors, no textures. Each one therefore needs a texture step: UV unwrap (box or cylindrical projection in a small script) and an ambientCG PBR set (metal, paper, plastic, ceramic, wood) bound in three.js. The catalog entry names the texture set.
   - Sculta does not replace the renderer. All lighting, shadows, AO, depth of field, bloom and grading stay in three.js (section 1).
   - First check: build one prop (coin), load it in three.js beside a Poly Haven prop under the same HDRI, and confirm it does not look plainer or cleaner than the scans. Only then build the rest.

## 3. Backgrounds and sets

1. Each place declares fg, mid and bg layers. Foreground objects sit within 1.5 m of the camera path in at least half the shots.
2. New HARD gate `check/check_dress.ts` on a low-res object-id buffer per shot: at least 6 distinct catalog objects visible, at most 35 percent of the frame in one flat material, and a foreground object covering at least 3 percent of the frame in at least 40 percent of shots.
3. HDRI per time of day in `SCENE_KINDS` (hdri, rot, exposure): day, golden, overcast, night (a real dark sky, not the sunset glow), interior (reflections only plus window rect lights).
4. Set kits `src/engine/kits/{office,kitchen,lab,street,park,diner}/kit.json` as prefab lists, referenced from world.json. Walls get plaster, baseboard, door, window with backplate, and ceiling fixtures.

### 3b. Whole-scene realism: everything real, everything blended (added after review)

Rule: no part of a frame may be a flat colour or a hand-built primitive. Sky, ground, walls, plants, rocks, props and vehicles all come from real assets (Poly Haven, ambientCG, Kenney, Quaternius, all CC0) and are lit by one shared light so they read as one place.

1. **Sky.** The HDRI is the sky and the only distant background. No painted gradient, no flat horizon band. The HDRI sun direction drives the key light, so shadows match the sky. A missing HDRI throws.
2. **Ground and terrain.**
   - Ground uses ambientCG or Poly Haven PBR texture sets (grass, sand, dirt, gravel, asphalt, pavement, rock), with colour, normal, roughness and displacement maps. Never a flat colour.
   - Triplanar or macro-variation blending breaks visible tiling, and a large-scale noise map varies colour across the ground.
   - Terrain is a displaced mesh with gentle height variation, so it is not a flat plane.
   - Surface zones blend into each other (grass into path, sand into rock) with a splat-mask shader, so no hard edges.
   - A far-ground ring continues to the horizon and fades into HDRI-matched haze, so the ground never ends at a visible seam.
3. **Scatter.** `tools/scatter.mjs` fills areas with real GLB instances from the catalog: grass tufts, flowers, pebbles, rocks, bushes, fallen leaves, trees. It uses seeded random placement with density, scale and rotation variation, never repeating the same instance twice in a row, and it keeps clear of the walk paths and the camera line. Instanced meshes keep it cheap on the GPU.
4. **Blending rules (so nothing looks pasted).**
   - Every object casts and receives shadows from the same sun, plus ambient occlusion in contact areas.
   - Contact blending: a ground-object contact gets an AO contact shadow, and big objects get a soft dirt or grass skirt decal at the base.
   - One colour pipeline: all textures in the correct colour space, one exposure, one LUT per scene. A `check_match` gate compares each object's average luminance and saturation against the HDRI, and flags any object more than a set distance from the scene's range.
   - Atmospheric depth: distance haze tinted from the HDRI, applied to everything, so far objects fade into the sky.
   - Scale check: every catalog model carries a real height (`h_m`). Lint fails any object more than 20 percent off real size unless the plan declares a stylised scale.
   - Foreground, middle and background layers hold real assets at each depth (section 3.1), so parallax and depth of field have something to work on.
5. **Place recipes.** `kits/<place>/kit.json` lists what a place must contain. Example `park`: terrain with grass and a gravel path; 6 to 12 trees in three size classes; a swing set, benches, railing or fence, a bin, a lamp post; scatter of grass, flowers and rocks; parked cars at the edge from the car catalog; a sky HDRI for the time of day. A matching recipe exists for beach, street, kitchen, lab, diner and office. Each recipe has a minimum object count per layer, enforced by the DRESS gate.
6. **Catalog coverage first.** Before a story is built, a script lists every noun in its plan and reports which have a catalog GLB. Missing nouns are sourced from Poly Haven first, then Kenney and Quaternius, then built in-house as a textured GLB. A noun with no real asset blocks the story, so nothing silently falls back to a box.
7. **Acceptance test.** A park pilot frame (sky, ground, trees, swings, railing, a car, grass and rocks) rendered at 1080 and compared side by side with a real park photo. Reviewed for: seams at ground and sky, floating or sunken objects, shadow direction mismatch, tiling, and colour outliers.
8. **Honest limit.** Poly Haven has few vehicles and no swing sets that I verified. Some of these assets will come from Kenney or Quaternius, and a few must be built in-house.

## 4. Camera

1. Physical lens: `focal_mm` (18, 24, 35, 50, 85, 100 macro) on a Super35 sensor plus `fstop`; DOF from the thin-lens formula. New shot fields `focal`, `fstop`, `focus`, and `pull` for focus pulls. Remove the global `REAL_CINF`.
2. Handheld: `camera/handheld.ts`, seeded layered-sine noise, 0.4 to 1.2 degrees and 1 to 3 cm, a pure function of the frame so chunked renders match. Shots opt in with `rig:"handheld"`.
3. Shot types `ots | two | single | insert | pov | wide` solved in `direct.ts`. OTS puts the foreground shoulder in the near 25 percent of the frame, out of focus. Inserts are macro f/2.8 on a prop's probe.
4. Hard composition gates in `check/check_framing.ts`: THIRDS (eyes within 0.06 of a third line unless the shot declares symmetry), HEADROOM (5 to 12 percent in MCU and MS), LEADROOM (1.5x space on the facing side).
5. Replace ONEMOVE with MOTIVATED: a move starts or stops within 3 frames of a subject motion, word or reveal. Keep LANDING. Replace the VARIETY signature with a per-scene coverage plan: one wide, one OTS or two-shot, one single, one insert.
6. Anti-gaming: VARIETY compares measured outcomes (subject screen size, frame centre, camera azimuth), so an angle change under 15 degrees or a size change under one grade counts as the same shot. `tools/gate.sh` flags a plan edit whose only diff after a gate fail is `angle` or `amount`. Remove the gaming advice from DIRECTING.md section 6.

## 5. Characters (stick arms stay)

1. Body and head variety in `chars/charparts.ts`: height, torso width, head size, nose, ears, 12 hair styles, skin.
2. Era wardrobe files `wardrobe/<era>.json` (1890s, 1950s, 1970s, 1990s, today) with garment layers. acting.json `who` takes era and outfit; lint checks the era against the story year.
3. Visemes: CMUdict phonemes on `words.gen.ts` mapped to 8 mouth shapes with 2-frame minimum hold and blending. Optional Rhubarb Lip Sync on `voice.wav`. Verify the CMUdict licence first.
4. Anticipation and overshoot in `seq()` (`chars/rig.tsx`): per-act anticip 4 frames, overshoot 0.12, settle 6 frames, closed-form spring. Stagger group reactions by 2 to 4 frames.
5. Both-hand IK (`reach2`) with grip targets from the catalog probe; the prop follows the hand. The CONTACT gate checks both hands.
6. Secondary motion for hair, tie and coat tails: an analytic spring from root velocity, a pure function of the frame.
7. Sit poses `sit_desk`, `sit_lean_back`, `sit_side` with probe seat heights.

## 6. Story and hook

1. Hook lint: the first 1.5 s shows a contradiction or question in picture (a moving subject plus an unexpected object or state); the first sentence is 12 words or fewer with no date or name in the first 3 words.
2. Every story has a TURN that reverses the expectation the hook set, and one JOKE beat with setup and payoff at least 4 s apart.
3. Non-literal shots: every noun is framed, implied, or told by an insert. At most 40 percent of shots may simply show the noun being spoken; a `slideshow` lint fails 3 consecutive such shots.
4. Each scene declares want, obstacle and change; lint requires a non-empty change.

## 7. Process and QA

1. `tools/ship.sh <v>`: draft render, `ricks-clips-check` measure and compare, fail if fewer than 18 of 24 checks are in range or any is more than 2 range-widths out, require a `judged.md`.
2. A real full-length draft with voice before any final. `review.py ok` requires the draft MP4 hash, not stills only.
3. `tools/sbs.py` pairs each shot's mid-frame with the closest reference shot, output at full 1080 width, never thumbnails.
4. Real viewer test: at least 3 humans who have not seen the plan answer what happened, what was funny, and where they looked away, logged in `review/viewers.json`. A simulated panel is not accepted.

## 8. Order of work

| Step | Work | Acceptance test | Effort |
|---|---|---|---|
| M0 | Asset fetcher and catalog, loaders throw, `GL` env var, `LOOK_TIER` | fetch on a clean checkout then `gate.sh 18_coffee` passes; deleting an HDRI fails the render loudly | 2 d |
| M1 pilot | One shot from 18_coffee with GLBs, interior HDRI, window light, N8AO, soft shadows, AgX and LUT, focus pull, handheld, `reach2` on the pot | 1080 still beside a reference frame; 3 s clip inside reference ranges in `look_check.py` and `measure.py`; user eye sign-off | 5 d |
| M2 | Renderer stack for all scene kinds, delete FX fakes, motion blur | 4 stills per scene kind in range; swangle and GPU luma differ under 3 percent | 3 d |
| M3 | Catalog for every noun in stories 15 to 18 (Poly Haven, Kenney, Quaternius, plus Sculta-built props with the texture step), terrain, scatter and blending rules from section 3b, new lint rules, prefab kits, DRESS gate, park pilot frame | lint fails today's plans, then passes after the swap | 5 d |
| M4 | Camera system and gates | angle-only tweak still fails VARIETY; OTS fixture passes; 15_chip re-plan passes with no waivers | 4 d |
| M5 | Characters | viseme strip matches the waveform; both-hand CONTACT fixture; anticipation visible on `point` | 6 d |
| M6 | Story lint, `ship.sh`, viewer file | re-cut 18_coffee passes `ship.sh` with 3 real viewers logged | 3 d |
| M7 | Scale to stories 15 to 17 | each ships through `ship.sh` | 1 to 2 d each |

Prove first in M1 before scaling: GPU flag parity with swangle; AO and DOF stable across chunk boundaries; flat cards reading against PBR and HDRI without looking pasted on (may need card normal maps and a shadow-receiving card material); one GLB prop held correctly by IK.

Risks: flat cards may clash with photoreal sets; n8ao and DOF may be too slow in swangle (preview falls back to the old AOPass); Poly Haven has few small props, so in-house CC0 GLBs are needed; CMUdict misses proper nouns; the headless GPU flag is unknown until benchmarked on the target box.

## 9. Status (9 Dec 2026, branch `claude/peaceful-maxwell-y030s6`)

Legend: DONE = built and tested here. PARTIAL = built, with a gap named. TODO = not started. All renders so far ran on CPU (swangle) at 720x1280; nothing was run on a GPU.

### Section 1 Renderer, lighting, post
| Item | State | Note |
|---|---|---|
| 1 LOOK_TIER, `GL`, `RES` env | DONE | `tools/env.sh`. Preview = 2048 shadow map and low-quality AO. GPU flag benchmark (`render_bench.sh`) not run: no GPU |
| 2 HDRI / texture / model missing throws | DONE | `cancelRender` in all three loaders |
| 3 soft shadows, 1024 maps for practicals | DONE | sun map 4096 final; every `Practical` casts a 1024 map in final, none in preview (`set/props.tsx`) |
| 4 IBL via PMREM, delete gradient fallback | DONE | fallback environment deleted; missing HDRI throws |
| 5 n8ao | DONE | `N8AO` from `@react-three/postprocessing` (no new dependency), black, radius 0.3. `halfRes` crashes with three 0.187, so it is off. Old AOPass kept behind `X('oldao')` |
| 6 DOF from the lens | PARTIAL | physical lens drives the existing custom `LensBlur`, not pmndrs `DepthOfFieldEffect` |
| 7 bloom on HDR values | DONE | half-float composer (`@react-three/postprocessing` default), bloom before tone mapping, threshold 1.0, mipmap blur 8 levels (`LOOK_REAL.bloom`, scene-kind stories only). Window / glass glints glow, sky and white clothes do not |
| 8 tone and grade | DONE | AgX, then a 33^3 `.cube` per LUT family (`assets/lut`, `tools/make_lut.py`, `look/lut.ts`, blended across cuts), vignette 0.25, frame-seeded grain 0.03, CA only >= 85 mm, true black. Known: LUTs are fitted from few of our frames (see make_lut.py); golden lifts exposure |
| 9 motion blur, 4 sub-frames | DONE | composition prop `subframe` 0..3; `MB=1 tools/render.sh` (final tier) renders 4 passes, `tools/motion_blur.py` averages in linear light. Proven on stills only; props that read `useCurrentFrame` directly (set/props.tsx) do not shift |
| 10 delete FX fakes | PARTIAL | halo, lamp glow, light shafts off in the real look; contact blob kept |
| 11 light rig per scene kind, no ambient/hemi in final | DONE | key from the HDRI sun direction (exteriors) or window `RectAreaLight` (interiors), fill from the environment only, rim opposite. Preview tier and `exp=oldrig` keep the old rig. All 12 kinds within +-15 % of the old mean luma. `references/LIGHT_RIG.md` |
| 12 baked LightProbe for interiors | DONE | `look/probe.ts`: 64 px cube baked once per (place, kind) from a fixed pose, intensity 0.6. Effect is a subtle lift in shadowed areas (+3 to +5 levels). Determinism argued from the fixed pose, not logged |

### Section 2 Assets
| Item | State | Note |
|---|---|---|
| 1 `assets/catalog.json` | DONE | about 105 CC0 Poly Haven models with nouns, `h_m`, sha256 |
| 2 `tools/fetch_assets.py` | PARTIAL | sha256 and licence checks, `LICENCES.md`. No FBX to GLB conversion |
| 3 loaders throw; Draco/KTX2 | PARTIAL | throw: DONE. Draco/KTX2: TODO |
| 4 lint `primitive_noun`, `licence` | DONE | fixtures included |
| 5 sourcing targets | PARTIAL | desk, chair, lamp, camera, kettle, plate, cup, CRT/TV, microwave added. Still no model: egg, popcorn, candy, fridge, sink, jar, keyboard, typewriter, toaster, newspaper, telescope, fork, door, window |
| 6 in-house props with Sculta + texture step | TODO | coin pilot not started. This is the main fix for the missing nouns above |

### Section 3 Backgrounds and sets
| Item | State | Note |
|---|---|---|
| 3.1 fg/mid/bg layers | PARTIAL | optional `layer` field in `world.json`; the gate uses geometry, not the field |
| 3.2 DRESS hard gate | PARTIAL | CPU ray-id buffer (36x64) against loose boxes, not a rendered object-id buffer. Foreground rule redesigned after round 1 (nearest third of subject distance, 2 %, 30 % of non-insert shots). Prop-only inserts are skipped |
| 3.3 HDRI per time of day, real night sky | TODO | |
| 3.4 set kits | DONE | `src/engine/kits/recipes/{office,lab,kitchen,diner,street,park}.json`, gate-clean on a 5-shot probe. No `beach` recipe. Scaffold: `tools/place_scaffold.mjs` |
| 3b.2 terrain, splat blending, far-ground ring | TODO | |
| 3b.3 `scatter.mjs` | TODO | existing `Scatter` kit only |
| 3b.4 blending rules, `check_match` gate, haze, 20 % scale lint | TODO | |
| 3b.6 catalog coverage script | DONE | `tools/catalog_coverage.mjs` |
| 3b.7 park pilot frame vs a real photo | TODO | |

### Section 4 Camera
| Item | State | Note |
|---|---|---|
| 1 physical lens (`focal`, `fstop`, `focus`, `pull`) | DONE | `references/LENS.md` |
| 2 handheld | DONE | deterministic, bounds tested; motion gates read the steady camera |
| 3 shot types | PARTIAL | `ots` and `insert` have solvers (insert camera no longer lands inside a neighbouring prop). `two`, `single`, `pov`, `wide` are aliases |
| 4 THIRDS, HEADROOM, LEADROOM | DONE | hard gates |
| 5 MOTIVATED, per-scene coverage plan | DONE | |
| 6 anti-gaming VARIETY, `gate.sh` GAMING check, DIRECTING.md | DONE | |

### Section 5 Characters: DONE (with gaps named)
| Item | State | Note |
|---|---|---|
| 1 body and head variety | DONE | seeded height, torso, head, nose, ears, skin, 12 hair styles, 6 new hats (`chars/castparts.ts`). Stories use `chars/`; `chars_full/` got the same hooks but was not rendered |
| 2 era wardrobe | DONE | `chars/wardrobe/{1890s,1950s,1970s,1990s,today}.json` (22 outfits); `acting.json` `who` takes `era`, `outfit`, `body`; lint `era` against `story.year`. `references/CHARACTERS.md`, `tools/cast_test.sh` |
| 3 visemes | DONE | CMUdict phonemes to 8 mouth shapes, 2-frame minimum hold, generated at voice time (`tools/visemes.py`). Waveform correlation r = 0.56 on a real voice (0.25 without audio refinement). Existing stories need `visemes.py` + `plan_build` re-run to get the track. Rhubarb not used |
| 4 anticipation, overshoot, settle | DONE | closed-form spring (overshoot 0.12), 4-frame wind-up on 7 gestures, group reactions staggered 2 to 4 frames. `references/ANIMATION.md` |
| 5 two-hand IK `reach2` | DONE | grips from the catalog `probe`, hands within 0.03 cm of the grip in the test, elbows >= 35 deg, CONTACT gate checks both hands. Gaps: no crouch for floor objects; the 2D arm can flip elbow side for a few frames on an oblique moving shot |
| 6 secondary motion | DONE | analytic follow-through springs for hair, tie, coat tails, driven from root velocity at f-1, f, f+1. Root translation only (not torso or head); plain strokes, not painted ribbon ink |
| 7 sit poses | DONE | `sit_desk`, `sit_lean_back`, `sit_side` with probe seat heights (hips within 1 cm in the test). `sit_side` is a profile pose, not a torso turned to the camera. `references/BODY_IK.md` |

### Section 6 Story and hook: DONE
`tools/story_lint.mjs` (run by `plan_lint`): hook, TURN, JOKE, slideshow, want/obstacle/change.

### Section 7 Process and QA
| Item | State | Note |
|---|---|---|
| 7.1 `ship.sh` | PARTIAL | the pass path has never run on a real draft; needs reference data and pandas |
| 7.2 draft MP4 hash in `review.py ok --final` | DONE | |
| 7.3 `sbs.py` | DONE | tested with a stubbed `review.py` |
| 7.4 real viewers | PARTIAL | file format done. By your decision agent viewers (critic + scout) are accepted for now; no human viewers yet |
| added | DONE | look mode (`NOGATE=1`), crashed-still detection, pixel QA (`still_qa.py`), `cams.sh`, full gate output |

### Section 8 Milestones
| Milestone | State |
|---|---|
| M0 loaders, `GL`, `LOOK_TIER` | DONE except the GPU benchmark |
| M1 pilot shot of 18_coffee | PARTIAL: renderer verified on 18_coffee (neutral light, AO, real lamp glow). The story itself was not re-dressed or re-planned; no reference-frame comparison |
| M2 renderer stack for all scene kinds | PARTIAL: bloom, grade/LUT, motion blur, light rig, probe, practical shadows done. Still open: swangle vs GPU luma check (needs a GPU), motion blur only proven on stills, the golden LUT lifts luma by about 0.08 (expose in the rig), overcast/dusk/night LUTs fitted on pooled frames |
| M3 catalog, terrain, scatter, DRESS, kits | PARTIAL (see section 3) |
| M4 camera system and gates | DONE |
| M5 characters | DONE (see section 5) |
| M6 story lint, `ship.sh`, viewers | DONE except the `ship.sh` pass path |
| M7 scale to stories 15 to 17 | TODO. 15_chip to 18_coffee fail the new gates (112, 224, 82 and 29 hard fails) |

### The test loop (4 storyboards, critic, video, viewers)
| Step | State |
|---|---|
| Round 1: four authors (19 to 22) built storyboards from the skill alone | DONE. Gates: 19, 20, 22 pass, 21 has one DRESS fail. By eye (critic): almost every shot fails (empty floors, missing props, tiny actors) |
| Skill fixes from round 1 | DONE (committed) |
| Round 2: authors revise storyboards with the new tools; critic review | TODO |
| Render drafts at 720p, viewers (critic + scout) watch | TODO. Estimate about 45 min per video alone on CPU |
| Fix skill, repeat until the video passes | TODO |
| `PASSING EXAMPLE` in `SKILL.md` | none yet |

### Known limits
- Round 2 additions are verified by unit fixtures and a few stills only; nothing has been through a full story render yet. `MB=1 render.sh` was never run end to end.
- `tools/looktest.sh` and `tools/lighttest.sh` have no `--help` and fail when run without their arguments.
- No GPU: the 1080 finals, GPU flag parity and the swangle vs GPU luma check (M2) wait for a GPU box.
- Missing assets (item 2.5 list) are the main reason frames look empty; Sculta props (2.6) are the plan for them.
- One black frame in round 1 (21_microwave s16) could not be reproduced. A guard now stops a render on a black frame or lost WebGL context, with the shot name.
