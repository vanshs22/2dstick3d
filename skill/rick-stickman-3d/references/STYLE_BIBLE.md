# Rick's Clips style bible: 2D stickman cards in a 3D world

Sources: 7 unique Rick's Clips shorts measured frame by frame with `tools/analyze_ref.py`, which gives the numbers in
`measured/RICK_MEASURED.md` and the shot lists in `templates/shot_templates.json`. The 7 are Ancient Jar, Perfect Railroads,
Storm Oil, Ref-5, Grave Bell, Instinct Crash and Roller Coaster. The scripts come from 20 transcripts (`STORY_FORMULA.md`).
Cross-checked against kit A's hand-verified camera study (`measured/kitA_camera_grammar.md`) and the pack's 4-ref
analysis (`measured/four-refs-analysis.md`). All videos are 720x1280 or 1080x1920 at 30 fps.

## 1. The look in one paragraph
Flat 2D **stickman cards** stand inside a **lit, detailed 3D world**. The card has a white ball head with a thick dark
outline, dot or oval eyes, brows and a line mouth, a hair or hat shape, a solid costume "torso" and thick black stick
limbs. The world varies by video, from cel-shaded toon with black ink lines and painted textures (Grave Bell) to
stylised near-photoreal (Instinct Crash's tree and road, the Jar's palace) to clean low-poly (Roller Coaster). It is always
lit with a clear time of day and a strong warm/cool contrast. Heavy depth of field puts most frames on a blurred background.
Bloom sits on lamps, moon and sun. Particles (snow, dust, sparks, confetti, leaves) are always in the air. The camera never
stops moving. Every noun in the narration is on screen when it is spoken. Numbers and key words appear as readable text
on props.

## 2. Format
- 1080x1920, 30 fps, 58-66 s (median 62 s). Voice starts at frame 0-4; the picture ends 0.1-0.5 s after the last word.
- **Captions ARE in the videos:** 1-2 words at a time, word-synced, bold white rounded sans with a black outline, centred
  at about 64-72 % of frame height, about 3 % of frame height tall. The swap is hard, with no animation. Make captions an
  on/off switch, ON by default for an exact copy.
- No logo, intro, outro, CTA or music sting at the start.

## 3. Editing (measured, 7 videos, 141 shots)
| metric | value |
|---|---|
| shots per video | 14-25 (median ~20) |
| shot length p10 / p50 / p90 | 0.5 / 2.6 / 6.7 s (max 5-13 s) |
| transitions | **dissolves** at 8-21 per video. Hard cuts: 0-3 in most videos (kit A eye-check: about 1 per video). Instinct Crash is the cut-heavy outlier |
| dissolve length | 3-6 frames for place/time changes. 10-30 frames when used as a **superimposition** (flashback, "meanwhile", time passing) |
| where edits fall | only at a place or time change, a flashback, or a punchline. Inside one place the camera TRAVELS instead of cutting |

## 4. Camera (measured)
| metric | value |
|---|---|
| frames with the camera moving | 92-99 % (median 95 %) |
| frames pushing in / pulling out | 61 % / 30 % |
| move per shot | push 91 shots, pull 43, pan or tilt-only 5 of 141. **Push-in is the default** |
| scale change per shot p10 / p50 / p90 | -0.73 / +0.23 / +1.41 (a push often doubles the image scale over one shot) |
| zoom speed p50 / p90 | 20 % / 100 % of image scale per second |
| ease | velocity peaks at about 40 % of the move, with a soft start and a long settle. First half / second half speed is about 1.2 |
| roll | median 3.6° per shot. Dutch tilts of 10-30° on impacts, falls and panic |
| holds | pure holds of about 0.4 s are rare. Even then the camera creeps (0.15-0.35 %/frame) |
| move combos | push+pan+tilt is the norm (the camera arcs onto the subject). Pure dolly is rare |
Why: the camera is the narrator's finger. It always travels **toward the noun being said** and lands on it on that word.
A pull-back is a **reveal** of context or scale (the whole street, the canyon, the crowd). Fast whips (> 60 %/s) carry
motion blur and hide staging changes.

## 5. Shot sizes and subject (head detector `tools/qa_head_ratio.py`)
| metric | Grave Bell | Instinct Crash | Roller Coaster | pack's 4 refs |
|---|---|---|---|---|
| frames with no character head visible | 50 % | 56 % | 46 % | 45-56 % |
| head > 30 % of frame width | 4 % | 2 % | 2 % | 2-4 % |
| median head width (when visible) | 0.10 W | 0.08 W | 0.12 W | 0.08-0.12 W |
**Half the film shows things, not people**: the hero prop, the place, a mechanism or a diagram. Characters are mostly small
to medium in a deep, detailed set. A face close-up (head ≥ 0.3 W) is punctuation for the reaction and the smug payoff.

## 6. Depth of field and light
- DOF index (edge/centre Laplacian sharpness) p25/p50/p75 = 0.10/0.19/0.39. **Most frames have a strongly blurred
  background or foreground.** Only establishing wides and diagrams are sharp.
- Foreground framing: blurred near objects (window frame, bed edge, fence, tree trunk, a character's shoulder) in about 1/3
  of shots. POV shots put the viewer inside the action (from a bed, a cart, a coffin, a car seat).
- Mean luma 104-131 /255 (median 109). Saturation is high (HSV S mean 72-163, median 123).
- **The warm/cool palette swaps per scene**: candle-warm interior (warm index up to +88), then blue snowy night (−112),
  pink dawn, green flashback day. One complementary pair per scene. Light marks time: day = normal, golden/pink = decline or
  dusk, night-blue = suspense and explanation, dawn = resolution.
- Bloom on emissives (lanterns, moon, sun disc, neon signs, bulbs). Characters take the scene light: a blue tint at night,
  warm by the candle.

## 7. Picture devices that recur (use them)
1. **Hero prop macro insert**: the mechanism shown big (dragon head with ball, track gap with a coin, bell on its string).
2. **Readable in-world text** carries numbers and labels: "CERTIFICATE OF DEATH / S. HOLT", "DAYS SINCE LAST CRASH 7 → 0",
   "OPENING TOMORROW", "GRAND OPENING", "HIT THIS TREE", banknotes, IOUs, newspaper headlines.
3. **Cross-section cutaway**: soil layers with the coffin below the bell, the inside of a jar, a pipe.
4. **Time-lapse by light**: the same framing while the light goes night to dawn, or a sign counter changes. Joined with
   dissolves.
5. **Superimposition dissolve** for a flashback or "he was never dead": the prop floats over the past scene.
6. **Crowd reaction wide** (everyone on their porch, the town lined up) for social stakes.
7. **POV** through the character's eyes, with their hat or shoulder as the foreground blur.
8. **Emote FX cards**: sweat drop, Zzz, steam, anger vein, green sick face, purple rage, sparkles, impact star, music note.
9. **Payoff = physical image** on the final words, held 0.1-0.5 s, then the end.

## 8. Sound (from the pack and kit refs)
-14 LUFS master. One male narrator at 3.7 words/s, compressed. The music bed is about 6-10 dB under the voice and never
stops, except a drop to silence right before the twist line, followed by a sting. SFX on every on-screen event (whoosh on
whips, bell ring, crash, coin clink), tucked under the voice.

## Round 5: rules learned from the Drive kits and prompt docs (checked against our refs)
- **Face depth from light, not modelling:** the face side toward the key light is clean white; the far side falls off
  softly (warm grey on warm scenes, cool lavender at night), strongest toward the chin. It follows the sun every frame
  (the camera moves), never a painted fixed crescent.
- **Line weight:** outlines thick at the bottom-right, thin at the top-left (34 of 38 reference heads), warm brown-black ink.
- **Brows are wedges** that taper to a point; the angle carries the expression.
- **Light per beat:** setup bright and warm, pivot deeper/bluer, payoff golden or night. Never one colour for the whole
  film. Each place has ONE dominant colour plus ONE accent.
- **Premium light numbers:** reference brightness ~62/100 with ~23 % of the frame in cast shadow; only real lights glow
  (no milky bloom); sunlit colours keep their hue (brick stays red); sunsets deep orange + dark violet, not pastel.
- **Atmosphere in every shot:** steam, dust in light, sea spray, leaves, embers. Something moves in ~90 % of frames.
- **Body rule (character design):** the outfit is the torso; arms, hands and legs stay ink sticks. Long garments
  (dresses, robes, coats) stop around the knees so the stick legs and feet always read.
- Text lives inside the world (signs, labels, a newspaper), never floating; captions are added in the edit only.
