# Rick Clips Shorts starter (templates)

A self-contained Remotion starter for vertical (1080×1920) toon-shaded 3D Shorts. It gives you:
- ink lines, a color grade, bloom and depth of field;
- painted toon materials;
- act moods with colored shadows, and per-character light;
- a beat camera rig with shot presets;
- props held in the hand with IK;
- all-white captions;
- thick glossy liquids;
- motion blur.

It ships **one character family** with three example characters (an adult, a kid, an elder). Every design number of the family lives in `src/rc/char/family.ts`: change it to design your own family, or change the per-character overrides (build, skin, outfit, colors, hair, hat, glasses, face style) to design characters inside it. Keep every character of one film inside one family.

## Use

```bash
npm ci
npx remotion still src/index.ts Story out/story.jpg --frame=30 --scale=0.5 --gl=angle --timeout=240000
npx remotion still src/index.ts Demo out/demo.jpg --scale=0.5 --gl=angle --timeout=240000
```

- `Story` / `StorySub`: the example story Short (the skill's `examples/school-bus`): the clean look, FlatChar cast,
  6 shots joined by glides, camera beats and acting on words, a painted tag, captions, motion blur.
- `DemoHero`, `DemoWide` and `Demo-<mood>` (day, dusk, night, cold, lamp, golden): the painted-toon look.
- `DemoCast` (1920×1080) shows the three example 3D characters in a row under one light: the family sheet.
- Always render with `--gl=angle`, one render at a time (the skill's `scripts/gpu_lock.py`).

## A new Short in this project
1. `shorts/<slug>/story.json` (shots, beats, accent, tags anchored on words) + `shorts/<slug>/vo/timings.json`
   (the skill's `scripts/align_words.py`).
2. `python plan/plan_src.py shorts/<slug>/story.json shorts/<slug>/vo/timings.json src/shorts/<slug>/plan.gen.ts`
3. Copy `src/story/StoryDemo.tsx` + `BusStop.tsx` to `src/shorts/<slug>/Story.tsx` + `Set.tsx`, import the plan from
   `./plan.gen`, give every shot id a base camera in `BASES`, build the set and cast.
4. Register `<Slug>` and `<Slug>Sub` in `src/Root.tsx` like `Story` / `StorySub`. `npx tsc --noEmit`.

## Files

| Path | What it is |
|---|---|
| `src/rc/char/family.ts` | the character family: proportions (fractions of the height), head shape, torso profiles, limb radii and lengths, face layout, skin / hair / cloth palettes, ink and light numbers; the `Build` overrides with kid and elder presets |
| `src/rc/char/Character3D.tsx` | the character: an egg head with a drawn face and ears, a neck, a shaped torso with a painted outfit, two-tone limbs, skin hands, shoes, hair and hats that cast shadows, heavier ink hulls, a 3/4 head turn (`faceCamera`), auto blinks and breathing (`t`), walk, lean, stoop, a prop in the hand; `headOf`, `bodyYawOf` |
| `src/rc/char/cast.ts` | three example characters (`CAST.adult`, `CAST.kid`, `CAST.elder`) to spread into `<Character3D>` |
| `src/rc/char/skeleton.ts` | the layout of a build and the arm chain shared with IK |
| `src/rc/char/geometry.ts` | head, ears, hair shells, hats, torso lathe, tapered limbs, hands, shoes, glasses |
| `src/rc/char/face.ts` | the face decal: eyes, brows, nose, mouths, blush, lines, mustache, beard, sweat |
| `src/rc/char/clothes.ts` | painted outfits (shirt, vest, jacket, sweater, apron, overalls), hair and hat textures |
| `src/rc/char/material.ts`, `Inked.tsx` | the character material (wrap light, warm skin shade, rim, face decal, flush) and the inverted-hull ink |
| `src/rc/char/handProps.tsx` | props for the hand: mug, key, book, phone |
| `src/rc/mat/` | painted toon materials (plaster, brick, planks, roof tiles, stone, wood, metal, fabric, paper), sky, glow |
| `src/rc/post/` | the post chain: normal / depth / id pass → edges → grade + ink → depth of field → bloom → final |
| `src/rc/lookdev/` | look presets, `blendLook`, `withShot` (depth of field per shot size) |
| `src/rc/core/shadows.ts` | the PCF dither patch, texel-snapped shadow boxes and the shot light |
| `src/rc/core/moods.ts` | act moods (key, rim, hemi, lifted blacks, grade) |
| `src/rc/core/castLight.tsx` | a per-character key and rim, so faces always read |
| `src/rc/core/View.tsx` | `<View mood cam t focus blur>`: canvas, lights, sky, shadows and post |
| `src/rc/core/shots.ts` | shot presets: `heroLow` (a low lens, the hero ~40% of the frame, 3/4 view, foreground spots), `medium`, `closeUp`, `wide` |
| `src/rc/core/rig.ts` | the beat rig: `aim`, `poseAt` (PUSH / PULL / PUNCH / WHIP / MACRO on words), drift plus arc, shake |
| `src/rc/core/ik.ts` | `handWorld`, `solveArm` and `holdInFront`: props sit IN the hand, below the face |
| `src/rc/core/liquid.tsx` | thick dark liquids: `thickLiquidMaterial` (a dark floor exempt from the mood lift, a banded gloss, a wet rim, flowing streaks), `LiquidWave`, `LiquidPour`, `LiquidPool` |
| `src/rc/core/kit.tsx` | mesh helpers (`M`, `boxG`, …), `Label` (painted tags), `Flame`, `Smoke` |
| `src/rc/core/captions.tsx` | 1–2 word chunks, 92 px Poppins 800, centered at 70%, all white (optional accent color) |
| `src/rc/core/frame.tsx` | font loading and motion-blur sub-frames |
| `src/rc/core/plan.ts` | `wordTime` (when a word is spoken), `shotIndex`, `cameraAt` (base lens per shot + beats + glides) |
| `src/rc/flat/FlatChar.tsx`, `cleanLook.ts` | flat cut-out characters and the clean look (`cleanMood`) for story Shorts |
| `src/story/` | the example story Short: `StoryDemo.tsx` (compositions `Story`, `StorySub`) and its set `BusStop.tsx` |
| `src/plan.gen.ts` | the example's generated plan (words, shots, beats, tags); made by `plan/plan_src.py` |
| `src/demo/` | `Street` (a dressed set: the density reference), `Demo` / `DemoHero`, `DemoCast` (the family sheet), `DemoMove` / `DemoMoveSub` |
| `plan/plan_src.py` | the planner: a story plan (`story.json`) + word timings → `plan.gen.ts`, with the shot-rate stats |

## Motion blur

Render a `*Sub` composition (4 sub-frames per frame), then let the skill's `scripts/finish.py --sub` average every 4
sub-frames (ffmpeg `tmix`), add the voice, music and SFX, and master to -14 LUFS:

```bash
npx remotion render src/index.ts StorySub out/sub.mp4 --gl=angle --timeout=240000 --concurrency=2
python <skill>/scripts/finish.py --sub out/sub.mp4 --out "out/final.mp4" [--voice vo/voice.wav]
```

## Rules the code does not enforce for you

- **Characters:** one family, written down (`family.ts`). Heads turned 3/4. Held props at chest height (`holdInFront`, with the character's `build` and `height`), never over the face.
- **Light:** a mood per act. No single-color washes: keep a warm/cool complement and colored shadows. Night is blue with a warm practical, not black.
- **Sets:** dressing in three depth layers, with ≥ 12 props in view. Every surface painted. Foreground props are small and sit at the frame edge.
- **Captions:** all white; if you add an accent color, at most one key word per sentence.
- **Tags:** only the story's key facts, about one per 15 s.
- **Liquids:** glossy and moving, with a rim light; scale them against the set.

## Fonts and licenses

| Asset | License |
|---|---|
| `public/fonts/Poppins-ExtraBold.ttf`, `Poppins-Bold.ttf` | SIL Open Font License 1.1 (`public/fonts/OFL-Poppins.txt`). Poppins is by Indian Type Foundry. |

Everything else (code, procedural textures, geometry) is generated in code. There are no image, model or audio assets.

Remotion is not MIT: it is free for individuals and companies of up to 3 people; larger companies need a Remotion Company License (remotion.dev/license). This MIT license covers only this skill's own files. Fonts in templates/public/fonts/ are under the SIL OFL 1.1. Third-party code: see THIRD_PARTY_NOTICES.md.
