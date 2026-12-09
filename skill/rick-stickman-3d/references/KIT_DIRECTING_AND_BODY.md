# Engine A (Remotion kit): directing, body logic and sharpness rules

This page covers engine A, the Remotion + three.js kit in `experimental/mromi_style/kit/` (`K` below; `SK` = `skill/rick-stickman-3d`).
**Which parts are current.** Section 1 (the old hand-written pipeline) is STALE: the plan-file pipeline in the KIT-VIDEO QUICKSTART of `SKILL.md` replaces it. Sections 2 (body logic) and 3 (directing) are current.
Sections 4 to 6 were written for hand-built outdoor sets (grass, trees, `Building`, `SeaReal`); the rules about ink, blending and sharpness still hold, but the model names and sizes in them predate
`assets/catalog.json`: **only models in the catalog are allowed for story nouns and place dressing (Forma and any other source are not; REALISM RULES in `SKILL.md`)**, and a model is drawn at its real size
unless the plan gives `h` with a `why` (a hero size; lint `scale`). Section 7 names a hand-written example, not a plan-file one.
- **Setup:** `experimental/mromi_style/kit_setup.sh` rebuilds a working copy in a fresh container. It copies the kit, runs `npm install`, and fetches the CC0 textures and models.
- **Sync:** after you change the working copy, run `experimental/mromi_style/kit_sync.sh` so the change reaches the repo. A change made only in `/tmp` is lost when the container goes.

The rules below came from real failures. Each one is enforced by a gate where it can be. `K/tools/gate.sh <video>` runs every gate. `K/tools/stills.sh` and `K/tools/render.sh` refuse to run while any hard gate fails (`NOGATE=1` on stills/review is a look mode that renders anyway).

## 1. Pipeline order (STALE: use the quickstart in `SKILL.md`)

What replaced each old step:
1. **Story and voice** (old: `story.json` + `audio/make_voice.py` by hand) -> `bash SK/tools/new_video.sh K <video> script.txt`: piper at its natural tempo (never atempo, stretching or speed-up: the picture is timed to the voice), faster-whisper word times per sentence, `words.gen.ts`.
2. **One placement table** (old: hand-written `place.ts`, `set.tsx`, `solids.ts`) -> `plan/world.json` (places from `SK/tools/place_scaffold.mjs` recipes); `plan_build.mjs` generates `set.tsx`, `solids.ts`, `stage.ts`, `takes.ts`, `timeline.ts`, `look.ts`. Never hand-edit a generated file.
3. **Measure every model you sit on, stand on or put things on** (still valid): `python3 K/tools/model_probe.py K/public/models <name> <h>` prints the footprint and the seat top, found by downward raycasts.
   Bounds lie: the bench's top is 0.55 m, but its seat is 0.40 m. A guessed height means a floating or sunk sitter. The plan's `seat` is that measured height (lint `seat`: 0.40 to 0.50 m).
4. **Staging** (old: `stage.ts`) -> `plan/acting.json`. Staging is a pure function of the story frame, so continuity across cuts comes for free.
5. **Shot list** (old: `SHOTLIST.md` + `takes.ts`) -> `plan/shots.json`.
6. **Gates:** `node SK/tools/plan_build.mjs K <video> --check`, or `bash K/tools/gate.sh <video>`; every hard gate must be 0.
7. **Stills:** `bash K/tools/review.sh <video>` (one still per shot and noun). Look at them; do not claim "moves like a human" from three stills.
8. **Render:** `bash K/tools/render.sh <video> out.mp4` renders the `Video` composition (1080x1920) and muxes `audio/voice.wav`. `--draft` renders the 540x960 Preview: never ship a draft (at 540 px the characters are blurry).
9. **QA** with the rick-clips scripts (`cuts.py`, `activity.py`, `analyze_pacing.py`) and the ricks-clips-check compare (`K/tools/ship.sh`).

## 2. Body logic

### Sitting (`PersonP.sit = {y, k, id}`)

- `y` is the **measured** seat top. `k` is the stand-to-sit blend; ramp it over about 15 frames. `id` is the seat's key in `SEATS`.
- The rig lowers the hips onto `y + SEAT_CUSHION` and bends the knees so the feet stay on the floor. The front view foreshortens the thighs; the side view sends the thighs forward with the shins down. The torso leans forward during the move.
- **Sit on the seat's camera-facing front edge, never its centre.**
  - A character is a flat card at its hip point. A card at the stump's centre has the stump's front half nearer the camera, which hides the legs: a torso growing out of a stump.
  - Put the hip point `SEAT_EDGE` (about 0.8 × the seat radius) toward the main camera.
- **Walking to a seat:** stop in front of the seat, outside its collision box, then move the hip point onto the front edge while `k` ramps up.
- **SEAT gate (hard).** It fails when:
  - a seated person has no seat in `SEATS`;
  - `sit.y` differs from the seat top by more than 3 cm;
  - the hips are off the seat's footprint;
  - the hip height is off the seat top + cushion by more than 3 cm;
  - the feet are more than 3 cm off or into the floor at any point of the sit;
  - an in-frame sitter is less than 0.15 m toward the camera from the seat centre.
- `sit: true` is the old fixed 0.5 m chair. Use it only for the old street chairs.

### Grab, hold and carry (`PersonP.reach = {p, k, hand, grip}`)

- The hand goes to world point `p` by 2-bone IK. The target is projected onto the card plane along the camera ray, so the hand and the prop meet on screen from any angle.
- Ramp `k` 0→1 over about 12 frames to reach. At `k = 1` the hand is on the grab point.
- **After the grab, the prop is placed from the hand every frame:** `charPts(person, f, cam, vel).handL/handR`, plus the hang offset, nudged 6 cm toward the camera. Never animate the prop separately: separate curves drift apart.
- For a lift, lerp `reach.p` from the grab point to a hold point near the body: the lap, or the chest for a lit lamp.
- **Pick-ups:** pick up from waist height (a crate or a table). There is no crouch or floor pick-up in the rig: don't write one into a story.
- **Use the near hand.** If the prop is on the character's screen-left, use `hand: 'L'`.
- **CONTACT gate (hard):** `solids.ts` exports `CONTACTS = [{f, who, hand, p}]`. On frame `f` the hand must be within 4 cm of `p`, measured on the card plane.

### Collisions

The LOGIC gate (PP, PS, …) checks every person against every solid, every frame. A seated person is exempt only from the box of the seat named in `sit.id`.

Stopping points must clear each box by the person's radius (0.2 × scale).

### Faces and gaze

- `gaze` takes a world point: the prop, the partner, or where the sound comes from. Change it on story beats.
- Expressions follow the beat.
  - The neutral brows read as grumpy at a 3/4 gaze. For wonder or tenderness, use `happy`, `surprised` or `grin`.

### Cast

Use only stick-armed looks: `woman`, `goldman`, `grandma`, `youngman`, `youngwoman`, `kid`, `magee`, `preacher`, `rancher`, `cop`.

Never use `man`: it has `bigArms`, thick arms that don't match the stick legs.

## 3. Directing (shot-director + Rick's Clips)

The shot list uses the shot-director table: # | In | Beat | Size·angle·lens | Subject action | Move | Start→end frame | Holds | Sound/cut cue | Dur.

**DIRECT gate (hard, `check_direction.ts`).** It checks:
- **Sealed takes, one main move:** every take has a start key and an end key, and at most one key carries a `move`.
- **Geography first:** the first shot is EWS, WS or FS, so the viewer learns where things are before anything happens.
- **A held beat:** at least one shot of 1.5 s or more where the camera travels less than 10 % of its subject distance and turns less than 6°. Put it right before the reveal.
  - Rick's Clips never fully stops the camera, so a slow creep counts as held.
- **Shot length:** 1.2 to 3.0 s (gate LENGTH, `check_direction.ts`; warning SHOTLEN below 1.5 s or above 2.5 s).

**Warnings:**
- **SCREENDIR:** a walker's screen direction flips across a cut.
- **RHYTHM:** the second-half shots are longer than the first-half shots. Shots should get shorter into the climax; the ending shot may be held.

**By hand, from the review list:**
- **Subject and camera must not fight.** Don't pan against a walker. In a walking shot, frame a fixed prop box (`prop:camp`) and let the walker cross it.
- **No subject boxes that put the cast in the foreground.** If a person is in the shot, make them a subject. FGBLOCK catches the rest.
- **Every shot changes something:** a new action, a new piece of information, or a new feeling.
- **The 9:16 frame:** move it with tilts, pedestals and cranes (s3 tilts trunk to canopy; s10 cranes up), and with depth.
- **Frame 0 is the poster.** It must show the place and the character.

## 4. Sharpness: why the old videos looked blurry and the fix

**Measured cause: the old videos were rendered at 540×960.** That is the Preview composition, run with `--scale=1`. The phone then upscales the frame 2×, which blurs every ink line.

The final render is now the `Video` composition at 1080×1920, run by `tools/render.sh`. `--draft` still renders 540×960 for quick looks; never ship it.

The card textures are drawn at `ppm × PPM_K` with `PPM_K = 1.8`, up from 900 px/m. A/B it with `--props='{"ppmk":1}'`.
- At 1080, in an MS of 11_lantern f350, the face crop measured Laplacian variance 122.8 at the old density and 123.5 at the new one. Both are crisp.
- So texture density was **not** the cause at MS. The higher density is only a margin for ECU and CU.

Before shipping:
- Look at one CU/MS still at full size. The face outline must be a crisp 2–4 px ink line.
- Whip blur (`blur` on `whip` moves) and DOF must never sit on the subject at rest. Set `dof: 0` on inserts to keep a prop sharp.

## 5. Blending: nothing may look pasted on

A flat card on a clean 3D set reads as a sticker. These rules come from the 11_lantern stills, where each one fixed a visible fault. The engine pieces live in `engine/chars/rig.tsx` and `engine/set/kit.tsx`.

### Ground

- **Grass is a carpet, not a texture.** On any grass ground, use `Scatter kind="grass"`: real-size blades, where `size` is the blade height in metres (0.12–0.15).
  - Put a dense patch over the acting area and everything between it and the cameras: about 700 blades per m².
  - Add a sparse field around it, out to the tree line.
  - The old `kind="blade"` blades are 1–2 cm tall and invisible; don't use them for grass.
- **Grass is not inked.** The grass meshes sit on the `NOINK` layer. Inked blades read as a field of black hairs.
- **Feet stand in the grass.** `FootGrass` puts a tuft around each character's feet, with the camera-side half in front of the card. For a seated character it uses the slid card position (`cardScreenSlide`). Give it the same colours as the carpet.
- **The ground reaches the haze.** The ground plane must be far larger than the set (600 m). A 70 m plane showed its edge as a hard horizon line.
- **Pebbles are few and small** (about 200). A thousand dark pebbles on grass read as dirt specks.

### Trees and horizon

- **Know which way the camera looks.** `az 0` puts the camera at +z looking toward −z, so the background is at −z.
- **Close the horizon with a forest wall.** A 9:16 frame is narrow: at 20 m it spans only about 10 m. One sparse row of trees leaves an open gap where a flat plain meets the sky.
  - Use three staggered rows behind the set, about 3.7 m apart in x and 4.5 m apart in z.
- **Sink models that carry their own ground plate.** The `island_tree` models have a pale root plate. Place them at y −0.2 so the plate is under the ground and the trunk comes out of the grass.
- **Pure-sky HDRIs only** for outdoor scenes (`dusksky`). An HDRI with a city or people in it shows behind the cast.

### Light and shadow

- **Characters cast real shadows.** Each character has an invisible proxy body (capsule legs and torso, a sphere head; `ShadowProxy` in rig.tsx). It writes no colour or depth, but it casts a shadow on the ground, the stump and the grass. This is the technique HD-2D games use for 2D sprites.
- **Practical lights light the cards.** Register every lit practical (a lantern, a fire) with `setLocalLights([{p, c, i, r}])` each frame. Characters within radius `r` take its colour (`localLightAt`). The lit lantern warms Mira's card as well as the ground.

### Trees and props: shading and depth

Trees that are lit evenly from top to bottom, at the same contrast in every row, look like stickers on the sky. Four fixes, all in the engine:

- **Key light over fill.** Outdoor scene kinds are key-dominant. `forest_dusk` was key 0.55 with ambient 0.55 and sky fill 0.8, which flattened every form; it is now key 1.0, ambient 0.28 and fill 0.5. Ambient above about 0.35 or fill above about 0.6 erases shading.
- **Aerial perspective.** A scene kind sets its own haze with `fog`, `fogNear` and `fogFar`.
  - Use the sky colour at the horizon as the fog colour, starting at about 12 m and ending at 75–80 m.
  - The look's default fog starts at 22–30 m, which is behind most tree lines, so every row stays at full contrast.
  - The ink pass follows the scene fog by itself.
- **Baked occlusion on models.** Use `Mdl shade` at 0.85 on trees and 0.5 on stumps, crates, rocks and shrubs. It darkens:
  - the base, where the model meets the ground;
  - the inside of a crown, compared with its rim;
  - everything below the top of a crown.
- **Shade pools on the grass.** `Scatter shade={[[x, z, r], …]}` darkens the grass under each crown, with r about 0.42 × the tree height. Each tree then stands in its own shadow instead of on an evenly lit lawn.
- **Vary the stamps.** Mix tree models and placements so the rows don't read as one stamped tree. In a REAL scene (§6), never vary a model's size away from its real size; vary the model instead.
- **Undergrowth at the forest edge.** Put shrubs and saplings between the lawn and the trunks, so the tree line grows out of the ground.
- **Watch prop colour under a warm key.** Some models turn odd colours under it. `rock_moss_set_01` reads as orange bricks under the dusk key, so check every prop in a still.

### Check

Look at a full-size still of every shot type: a wide shot (horizon and tree line), an FS of the cast (feet in grass, cast shadows) and a lit-practical shot. Check:
- the horizon is closed;
- no feet show clean, flat soles on the ground;
- no black hairs in the foreground;
- no pale plates under trees;
- each row of trees is lighter and cooler than the row in front of it;
- trunks are darker at the base than at mid-height.

Research behind these rules:
- HD-2D game write-ups (80.lv and a DX12 HD-2D breakdown): sprites get invisible 3D shadow casters and screen-space contact shadows.
- Compositing guides on light wrap (Nuke, ProVideo Coalition): the plate's light spills onto the edges of what is placed in front of it.
- A Princeton paper on shadows for cel animation: contact and cast shadow mattes ground flat characters.
- three.js `customDepthMaterial` with `alphaTest`: shadows for cut-out cards.

## 6. Real look: every object reads as the real thing

The cards stay drawn. Everything else in the frame (ground, grass, buildings, water, sky, trees, rocks) must read as photographed. The first lookbook (`videos/12_lookbook`) failed this: "the building is not a building, the water is not water". These are the causes and the fixes.

### Why things read fake

- **Toon devices on the world.** World ink outlines, flattened textures (`STR` < 1), painted macro variation, sun-cookie blobs, a violet AO tint and a light pool that follows the subject. Each is a cartoon signal.
- **Kit models placed as one object.** Some Poly Haven assets are KITS: every module laid out in a row.
  - `modular_urban_apartments_facade` and `modular_factory_facade` placed whole read as loose window panels with sky between them.
  - `modular_wooden_pier` is a set of sections.
  - Read a model's node names before using it (a glTF node dump). A name list of `wall_*`, `window_*` and `cornice_*` means it is a kit.
- **Wrong size.** A model stretched to a guessed height: a 0.25 m pebble set (`namaqualand_boulders_01`) blown up into a "mountain", or 5 m trees set to 13 m. A wrong scale reads as fake even when the texture is real.
- **Surfaces nothing covers.** A bare colour plane where the grass ends, the sea plane showing as a band in front of a 26 m beach, the HDRI's own ground showing below the horizon because the ground plane ends at 200 m.
- **A plastic sea.** A clearcoat plane with full-width white stripes.

### The switch: `real: true` on the scene kind

Set `real: true` on the story's first scene kind (`sunny_day` has it). `engine/look/real.ts` reads it once, so it can never change between shots. It switches the whole video:

- World ink off. The cards already draw their own outlines.
- Photo textures as shot (no `flatImg`).
- No cookie, no macro and no subject pool. AO is neutral dark (`#14120f`), not violet.
- One lens-blur strength for every shot (`REAL_CINF`).

### Building blocks (`engine/set/kit.tsx`)

- **`Mdl` with no `h`** places a Poly Haven model at its real size. `tools/ph_dims.py` writes `engine/set/ph_dims.ts` from the Poly Haven API (mm, z-up) at `RS` = 0.6 units per metre. Run it after every `fetch_models.py`.
- **`Building`** assembles a closed block from a facade kit:
  - bays 3 m wide, storeys 3 m, facing +z;
  - each bay is a wall module, its window or door object and a plinth;
  - a cornice over the ground floor, a crown on the roof line and corner piers;
  - side walls, and a dark core box so no gap or glass shows sky.
  - `ground` and `upper` take module suffixes per bay (`door_centered_large`, `window_centered_double`, `door_garage_door`).
  - Place blocks edge to edge: bay count × 3 m × 0.6 is the width in units. A gap shows sky.
- **`SeaReal`** is three's reflective `Water`: sky and scene reflection, sun glint, moving normals. Put a darker wet-sand strip at the shoreline.
- **Ground PBR** (`fetch_pbr.py`):
  - `meadow` (leafy_grass) under the grass blades;
  - `forest` (forest floor) for a camp patch;
  - `karoo` (dry_ground_rocks) for semi-desert, tinted down with the third `pbr` value: raw, it grades orange;
  - `beach` (coast_sand_01), `road`, `curb` (pavement), `planks`.
- **Asset size limit.** `pine_tree_01` (0.95 GB) and `fir_tree_01` (0.48 GB) are too heavy to load per still. Use the island trees, saplings and shrubs.

### Rules

- **Every visible pixel belongs to a real object.** Size the ground plane to 2000 m so it meets the fog, not the HDRI's ground. Size near grass, beach and shore from the camera positions of every take, not by guess.
- **Real size by default.** Drop `h` unless the plan needs a hero size: `h` more than 10 % off the real height needs a `why` on the object (lint `scale`). If a place needs something bigger, use a bigger real model (`namaqualand_cliff_02` is 7 m, `coastal_cliff_01` is 10 m tall and 90 m long).
- **Know what the place contains.** Build each place from its inventory:
  - **Street:** joined buildings with doors and windows on the ground floor, a pavement with a kerb step, road markings, a manhole, lamps, a hydrant, a bin, a bench, a parked car.
  - **Beach or harbour:** dry sand, a wet strip, a reflective sea, a pier on piles, a ship at its real size, a headland or cliff, rocks at the shore, barrels and crates.
  - **Semi-desert:** dry rocky ground, sparse dry grass, quiver trees at 1.5–2.7 m, boulders, a kopje or cliff behind, succulents, low bush, flowers.
  - **Camp or grove:** meadow ground with grass blades and clumps (`grass_medium_01`), a worn earth patch at the fire, trees in three rows to the horizon, shrubs and ferns, stumps, a crate.
- **Angles change the view, not the world.** A wide and a medium of the same place must show the same objects in the same colours:
  - Keep the medium on the wide's axis (azimuth within about 3°), so its background is a crop of the wide.
  - No per-shot look settings (the REAL switch removes ink fade, pool and per-size lens blur).
  - The same grass density covers the ground in both shots.
- **Check blocking in every shot.** In the first lookbook a sapling covered the brother's face in the camp medium.

### Check (`tools/look_check.py <stills dir> wide,medium ...`)

- **FLAT:** the share of smooth 16×16 blocks in the bottom 40 % of the frame. Real ground is never smooth, so over 0.05 fails.
- **MATCH:** CIE Lab dE of the sky pixels and of the near-ground strip, wide against medium. Over 10 fails: the light, grade or material changed between angles.
- **Results:** the first lookbook (lb1) fails all four pairs. The real-look build passes all four.
- After the script, look at the stills at full size. The script cannot tell a building from loose panels.

## 7. Worked example (hand-written, pre-plan-files)

`K/src/videos/11_lantern/` ("The Lantern", 30 s) uses all of the above, written by hand (not from plan files; it is not a gate-passing example of the current pipeline):
- `story.json`, `audio/`, `place.ts`, `stage.ts` (sit, reach, lift, a second sitter), `solids.ts` (SEATS, CONTACTS), `takes.ts` and `SHOTLIST.md`.
