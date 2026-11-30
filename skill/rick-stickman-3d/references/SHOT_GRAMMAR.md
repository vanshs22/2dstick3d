# Shot grammar: how the camera thinks (the director's brain)

The camera answers one question every half second: **which noun is the narrator saying now?** It travels there and
arrives on that word. Everything below follows from that rule plus the measured numbers in `STYLE_BIBLE.md`.

## 1. Units
- **Setup** = one place and time. It ends at a place/time change. That boundary is a dissolve (3-6 f), or a hard cut
  only for a punchline or mood switch (max 1-3 per film).
- **Take** = one continuous camera inside a setup, 2-7 s long (median 2.6 s, longest 6-13 s).
- **Key** = a subject the take lands on: {word index, subject, size, angle}. One key per hero noun or verb, about every
  1-2 s. Keys must be ≥ 1.0 s apart (lint).

## 2. Sentence → setups (the planner's algorithm)
For each sentence of the script:
1. Mark the hero noun(s), the action verb, the place, the time of day, and any number. Numbers go on a prop.
2. New place or time? Start a new setup, joined with a dissolve. Same place? Continue the take or add a key.
3. Choose the setup type from the beat table (section 3).
4. Put a key on every hero noun. The camera **arrives** 0-3 frames before the word: start the move about 0.6-1.0 s before.
5. Choose the move into each key with the move table (section 4).
6. Check the budget (section 6) and the variety rules (section 7).

## 3. Beat → setup type (measured patterns, with examples)
| beat (STORY_FORMULA) | setup | size path | example |
|---|---|---|---|
| Hook (0-4 s) | the hero act at its strangest, already moving at frame 0 | MS → push onto the hero prop by the end of the sentence | Grave Bell: two men at a grave, push and tilt into the coffin with the man smirking, then up the string to the bell |
| "You see," context | **diagram or cutaway** or a wide of the world | wide → slow push | Grave Bell: cross-section of soil with coffin and bell; Instinct Crash: endless straight road |
| Mockery | authority **low-angle** MCU, rage colour FX, then pull back to show the hero small | MCU → pull+arc → MS | Railroads: boss CU turns purple, pull back to the small engineer |
| Escalation ×3 | the same framing with the variable changed (counter, gap, bell speed), joined with dissolves; or 3 quick keys | insert → insert → insert | Crash: "DAYS SINCE LAST CRASH" 7 → 0; Railroads: coin, then paper, in the gap |
| Crowd/social stakes | **crowd wide**, everyone small, then push to 2-3 faces arguing | WS → MS | Grave Bell: street of porches at night, "you go check" |
| Turn / mystery | a **mood light** change (night-blue), slow creep-in on the knowing character | MS → MCU creep | Grave Bell: the wife in the dark with a shovel, half-lit face |
| Mechanism | macro insert on the mechanism + a superimposition dissolve onto the reason | insert → dissolve → wide | Grave Bell: the certificate floats over the garden of creditors |
| Payoff | physical image on the final words, often in POV or a dramatic wide, with a 4-30° roll | push or pull reveal, hold 0.1-0.5 s | Roller Coaster: POV in the cart going upside down |

## 4. Move table (why each move)
| move | when | numbers |
|---|---|---|
| **push-in** (default, 65 % of shots) | arrive on the noun being said; build tension; reach a reaction | 20 %/s typical, up to 100 %/s on punch words; scale change +0.2 to +1.4 per take; soft start, long settle |
| **pull-back / reveal** (30 %) | show context or scale, show who reacts, "the whole street", end of a mockery line | often fast (whip-like) with tilt up; -0.3 to -0.9 per take |
| **arc / pan+push** | travel from subject A to B in the same place without a cut | the move is 0.6-1.2 s, peaking at 40 % |
| **tilt follow** | follow a falling or poured thing (oil stream, string, ball) to where it lands | lead the object by 10-20 % of frame height |
| **crane down/up** | from sky to ground (a new day) or ground to roof | combined with a dissolve at time jumps |
| **whip** (> 60 %/s, motion blur) | hide a staging change; comic snap to the reaction | 4-8 f |
| **creep** | every hold; never fully still for ≥ 4 frames | 0.15-0.35 %/frame push |
| **roll** | 3-4° drift on most takes; 10-30° dutch on impact, panic, falling, payoff | flip-shake 7 f decay on impacts |

## 5. Angles and sizes
- Eye level for talk. **Low angle** for power or danger (boss, tree, oncoming car). **High or top-down** for geography and
  diagrams. **Ground level** for debris and feet. **POV** for "you" scripts and payoffs.
- Size ladder (vertical 9:16 frame): EWS (figure < 5 % of height) / WS (figure 15-30 %) / MS (knees up) / MCU (chest up,
  head about 0.25 W) / CU (head ≥ 0.35 W) / INSERT (prop fills 40-80 % of frame).
- Neighbouring keys must differ in size or angle. Never two same-size, same-angle keys in a row.

## 6. Budget per 60 s film
- 15-22 setups, 8-20 dissolves, 0-3 hard cuts, 30-45 keys.
- At least 3 inserts on hero props, 2 readable-text props, 1 cutaway or diagram, 1 crowd wide, 1 POV, 2-4 light changes.
- Character head visible in only about 50 % of frames. Head > 0.3 W in ≤ 5 % of frames.
- DOF on about 70 % of frames. Sharp only on establishing wides and diagrams.

## 7. Variety and safety (lint rules; `tools/kit_scaffold.mjs` implements most)
1. A key never targets a prop that a motion is moving (it would frame the old spot). Target its end position or the holder.
2. Kicks, throws and falls need an MS-or-wider key, or the action is cropped.
3. Azimuth changes over 40° inside a take must be a whip or a dissolve, never a slow glide (the camera would swing
   through the character).
4. Scenery (trees, poles, lamps, walls) counts as an occluder. Fail any key where the subject is < 80 % visible, unless it
   is a deliberate foreground frame (blurred, ≤ 25 % of frame).
5. Camera never < 0.5 m from a head and never inside geometry. Foreground props < 2 m away only as recognisable blurred frames.
6. Captions zone (64-72 % height) must not cover a face or the readable prop text: frame the prop text in the upper 55 %.
7. Diegetic text must read correctly from the camera side (mirror check when the azimuth flips).

## 8. Shot-for-shot templating (the fastest way to "exact" pacing)
`templates/shot_templates.json` holds the 7 measured films as ordered lists `{pos (0-1 of film), dur, into
(cut/dissolve), move, zoom, roll, dof, lum, warm, words}`. To plan a new film, pick the template whose story shape
matches. Stretch it to the new voice length, map each template shot to the new sentence at the same position, then replace
the subject. Keep `into`, `move`, `zoom` sign and size, `dof` and the light (`lum` and `warm` give the day/night/warm/cool
of each beat). The lint then checks the result.
