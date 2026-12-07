# Engine improvements: what the found skills and the reference comparison say

Sources: skills found with `npx skills find` (three.js lighting, post-processing and materials-lighting skills,
sound-design-foley, scripting-and-storyboarding, short-form-video) read against `match_ref_v2.jpg`
(reference / v1 / v2 rows) and the engine code in `engine/render/Video.tsx` and `engine/look/ink.ts`.
Nothing below is implemented or tested yet. Each item says where the evidence comes from.

The generic skills only back up a few items. Most of the gap shows when v2 is put next to the reference.

## A. Lighting is flat (evidence: reference frames; three.js lighting skill: key/fill/rim, colour contrast)
- Reference shots carry one strong coloured light per shot: a yellow patch on a green wall, a warm window glow at
  dusk, a rim on the character. v2 is lit evenly: ambient + hemisphere + sun everywhere, so every shot reads as the same bright blue room.
- Change: lower ambient and hemisphere, give each shot one key colour and one opposing rim colour, and let the light
  pool and gradient fall off across the wall. Set this per shot in `look.ts`, not globally.
- The skill's unit note applies to our accent lights. Point and spot intensity is in candela with inverse-square decay,
  and ours are small (4, 5, 14, 22 with decay 1.4 to 2). Check whether they contribute at all before tuning.

## B. No image-based light (evidence: engine grep finds no `scene.environment`; materials-lighting skill gotcha "flat or too dark")
- Surfaces get light only from direct lights, so shaded sides go dead flat.
- Change: add a small procedural sky-gradient environment (generated once, tinted per mood) and drive it with
  `scene.environmentIntensity`. One-time cost, no per-frame cost.

## C. Surfaces are too clean (evidence: reference vs v2; no skill covers this)
- Reference props and walls look painted and inked: texture, hatching, uneven line weight. v2 surfaces are flat
  procedural colour with a checker floor, and ink lines show only on strong depth jumps and creases (`ink.ts`).
- Change: a paper or brush texture multiplied onto albedo, a little line wobble in `InkPass`, heavier lines on
  props close to the camera, and a floor that is not a bright checker.

## D. Characters too small in wide shots, heads too plain (evidence: reference vs v2)
- Reference characters fill about half the frame height even in wides, with a thick outline.
- Change: add a lint that fails a medium-shot-or-wider take if the character is under about 40% of frame height,
  and raise outline width on cards.

## E. Audio (evidence: sound-design-foley skill)
- Add one continuous room-tone bed under the whole mix. We only have discrete cues and a clock tick.
- Footsteps: use two or three anchor steps per walk, not every step.
- Keep the loudness check at the end of the chain.

## F. Structure (evidence: short-form-video skill)
- The first caption lands at 0 s and the hook word at about 1 s, which already fits.
- Make the last frame match the first frame (the same room, the seated old man) so the video loops.

## Not worth changing
- Tone mapping order (tone map, colour, grade) is fine for our own `postprocessing` chain. The skills' `OutputPass`
  advice is about the three.js addons composer, which we do not use.
- Shadows: sun frustum is fitted and the contact blob exists.

## Order
Do B and A first (cheap, large visual change), then C, then D. Render a 4-frame still set after each and compare to the reference before keeping it.
