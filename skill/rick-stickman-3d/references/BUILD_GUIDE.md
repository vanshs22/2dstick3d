# Build guide: from shot plan to frames on engine A (animated-shorts-kit v2)

> Current rules (seats, grabs, directing gates, sharpness, setup from the repo copy): `KIT_DIRECTING_AND_BODY.md`. They win over anything older below.

Engine = Remotion + three.js (@react-three/fiber) + postprocessing. `tools/setup.sh` installs it and patches it.
Kit docs land in `<project>/kit_references/` (WORKFLOW, CAMERA, SHAPES, CHECKS, LIGHT). `measured/KIT-ENGINE.md` explains internals.

## 1. Files per video (`src/videos/<id>/`, copied from `01_example` or written by `tools/kit_scaffold.mjs`)
| file | holds |
|---|---|
| `timeline.ts` | words with frames (from `words.json`), shots/beats |
| `stage.ts` | who stands where, paths, acts (walk, point, kick, crank, coinInsert…), gaze, expressions per beat |
| `takes.ts` | camera takes: keys {f, subject, size, az, el, fov, roll}, glides, whips, kicks, DOF |
| `solids.ts` | props: hero prop states, readable text props, FX cards |
| `set.tsx` | which kit set (downtown street, grocery) plus new set pieces |
| `look.ts` | light per beat: day / golden / dusk / night / dawn, palette pair, fog, bloom |

## 2. Characters (match these, measured from the refs and verified against kit A's render)
- White ball head (#fdf9f6), slightly egg-shaped. Thick dark warm outline (#241726), heavier on the lower edge. Sphere
  shading on the head comes from `kit_patch_look` and the Full light tier.
- Face: dot or oval eyes with tiny pupils that shift, a separate brow stroke (the main acting tool), a line mouth. No nose.
  Expressions: neutral, smug half-lid, shock (white eyes, o-mouth), rage (purple face + steam), sick (green), toothy grin,
  sleepy (Zzz), sweat drop, crying, determined squint.
- Identity = hair or hat shape + costume colour block (vest, robe, suit, dress) on a pill torso. Thick black stick limbs,
  ball hands. Moustache, glasses and bun as overlays.
- About 2-2.5 heads tall. Head width ≈ torso width. Feet are small dark stubs.
- Cards turn on yaw only. They take scene light (night = blue, candle = warm), cast a contact shadow, and are never inked
  by the world pass.
- Acting: anticipation → overshoot → settle; breathing bob and blinks always on; head turn leads the body.

## 3. World (the biggest remaining gap vs the refs, so put most effort here)
The refs use detailed, lit 3D sets. Kit A ships two sets (1930s downtown street, grocery). For new places:
1. Prefer **CC0 glTF kits** over primitives: Kenney (kenney.nl), Quaternius (quaternius.com), Poly Pizza (poly.pizza),
   Poly Haven models and HDRIs (polyhaven.com). Load with `useGLTF` / `GLTFLoader`. Recolour materials into the scene's
   complementary pair and replace their materials with the kit's toon/premium material so the ink pass and grade apply.
2. Painted procedural textures (`look/draw.ts`): brick, planks, plaster, roof tiles, wallpaper, carpet, signs. Flat colour
   with dark seams.
3. Set dressing density: the refs never show an empty floor or wall. Add 3-6 small props per frame
   (lanterns, barrels, plants, posters, fences, crates).
4. Background: hills, mountains, tree lines, distant houses, painted sky with clouds, sun or moon disc with bloom.
5. Particles always on: snow, dust motes, leaves, sparks, confetti, rain (instanced sprites, 30-200 per frame).
6. Readable text props: canvas-textured planes using an unlit material so the text stays readable. Check that they aren't
   mirrored.
7. Cutaways and diagrams: a section box with soil or water layers, a transparent pipe or jar wall, or an animated
   arrow/line card.

## 4. Light presets (look.ts) and post
- day: high warm sun, cool blue shade, saturated sky. golden/pink dusk: low backlight, peach horizon, violet shadow.
  night: moon key (blue), warm practicals (lanterns, windows, candles) with bloom. dawn: pink/orange sky, long shadows.
- Post order (kit Video.tsx): AO → bloom → ink → lens (DOF) → tone → colour → grade → grain (keep grain OFF).
- DOF: CU 12-16 px, MS 8-12, insert 14-18, wide 0. Focus on the eyes or the hero prop. Rack in about 14 f on a noun
  change.
- Two tiers: Lite (fast) and Full (sun-following face shading + brush line). Use Full for finals.

## 5. Camera implementation (takes.ts)
- Keys every 1-2 s on hero nouns. The camera arrives 0-3 f before the word.
- Glide ease: velocity peak at 40 %, ramp 0.3 s, settle longer. Never linear, never a hard stop.
- Creep on holds: +0.15-0.35 % scale per frame. Roll drift 3-4°. Dutch 10-30° on impacts.
- Whip: 4-8 f with motion blur (shutter blur or a frame blend) to hide staging changes.
- Dissolves between setups: render each setup's boundary frames and blend 3-6 f in Remotion (`<Series>` with overlapping
  `<Sequence>` + opacity), or use @remotion/transitions `fade()`. Superimposition dissolves run 10-30 f.

## 6. Captions (on by default for an exact copy)
Word-synced, 1-2 words. Archivo Black (already a dependency) or a similar bold rounded sans, white, black stroke about
12 % of font size, centred at 68 % height, font size about 3 % of frame height (58 px at 1920). Hard swap on each word.

## 7. Render
- Stills first: `npx remotion still src/index.ts <Comp> out/x.png --frame=N --gl=swangle`
  (in the cloud add `--browser-executable=/opt/pw-browsers/chromium`).
- CPU WebGL is slow (several s/frame). For full renders use a GPU: your own machine (`render.command`) or Kaggle T4
  (`tools/kaggle_run.mjs`, see `measured/KIT-ENGINE.md` and the pack README).
- Final: `npx remotion render src/index.ts <Comp> out/video.mp4 --codec h264 --crf 17`, then mux the mixed audio
  with `-map 0:v:0 -map 1:a:0`.
