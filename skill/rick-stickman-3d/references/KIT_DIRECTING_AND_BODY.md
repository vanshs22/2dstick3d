# Engine A (Remotion kit): directing, body logic and sharpness rules

This page covers engine A, the Remotion + three.js kit. Read it before every new video.

The kit lives in the repo at `experimental/mromi_style/kit/`.
- **Setup:** `experimental/mromi_style/kit_setup.sh` rebuilds a working copy in a fresh container. It copies the kit, runs `npm install`, and fetches the CC0 textures and models.
- **Sync:** after you change the working copy, run `experimental/mromi_style/kit_sync.sh` so the change reaches the repo. A change made only in `/tmp` is lost when the container goes.

The rules below came from real failures. Each one is enforced by a gate where it can be. `tools/gate.sh <video>` runs every gate. `tools/stills.sh` and `tools/render.sh` refuse to run while any hard gate fails.

## 1. Pipeline order (do not skip)

1. **Story and voice.**
   - Write a `story.json` with one sentence per entry. Start an entry with `|` to put a long beat pause before it.
   - Run `audio/make_voice.py story.json <video>/audio`. It runs piper at its **natural tempo**.
   - Never use atempo, stretching or speed-up. The picture is timed to the voice, not the other way round.
   - Run `audio/align_words.py voice.wav words.json sentences.json` to get faster-whisper word times. Generate `words.gen.ts` from them.
2. **One placement table.** Write `place.ts` with every prop: model, position, height, collision half sizes and seat top.
   - `set.tsx` renders from this table.
   - `solids.ts` builds `LOGIC_SOLIDS` and `SEATS` from this table.
   - Never type a collision box by hand in a second place. In 10_cove the props were not solids, so the gate could not see them.
3. **Measure every model you sit on, stand on or put things on.** Use `tools/model_probe.py public/models <name> <h>`.
   - It prints the footprint and the seat top, found by downward raycasts.
   - Bounds lie: the bench's top is 0.55 m, but its seat is 0.40 m. A stump at h 0.3 has a seat at 0.284 m. A guessed height means a floating or sunk sitter.
4. **Staging** (`stage.ts`): write it as a pure function of the **story frame**, not of per-shot positions. Continuity across cuts then comes for free.
5. **Shot list:** `SHOTLIST.md` in the shot-director table format, then `takes.ts`.
6. **`tools/gate.sh`:** every hard gate must be 0.
7. **`tools/stills.sh <video> <dir> frames…`:** render strips around **every action**: sit, grab, lift, turn, entrance, the cut points, and frame 0 (the poster).
   - Look at them. Do not claim "moves like a human" from three stills.
8. **`tools/render.sh <video> out.mp4`:**
   - It renders the `Video` composition (1080×1920) and muxes `audio/voice.wav`.
   - `--draft` renders the 540×960 Preview. **Never ship a draft**: at 540 px the characters are blurry.
9. **QA** with the rick-clips scripts (`cuts.py`, `activity.py`, `analyze_pacing.py`) and the ricks-clips-check compare.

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
- **Shot length:** 1–5 s.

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
- **Vary the stamps.** Mix tree models and heights (8–13 m, with some small trees) so the rows don't read as one stamped tree.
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

## 6. Worked example

`kit/src/videos/11_lantern/` ("The Lantern", 30 s) uses all of the above:
- `story.json`, `audio/`, `place.ts`, `stage.ts` (sit, reach, lift, a second sitter), `solids.ts` (SEATS, CONTACTS), `takes.ts` and `SHOTLIST.md`.
