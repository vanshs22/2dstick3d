# What the reference shorts do (3 videos re-measured: grave bell 59 s, roller-coaster loop 63 s, crash instinct 59 s)

## Story planning
- One visual idea per line. The picture shows the line's key noun (bell, string, tree sign, speed sign) and it is readable (signs carry words: SHERIFF'S OFFICE, YOUR SPEED 15, HIT THIS TREE).
- Cause-effect chain, escalating: setup (normal world) -> rule/oddity (bell on a string, tree that gets hit) -> consequence -> bigger set piece -> ironic twist -> calm last image.
- Lines are 3-8 words; every 1-2 words the subtitle changes; the camera never waits for the line to end.
- Scale ladder per idea: wide establishing (tiny character in a big set) -> mid -> close on the face -> macro on the object. The coaster film starts with a tiny man in a landscape, then a giant smiling face, then a blueprint.
- Cutaways show invisible things: cross-section of the ground (coffin under the grass, bell string running down), blueprint, speed sign, tornado.

## Camera planning (measured)
- About 2.7 cuts per 10 s in the crash short, 0.5-0.6 in the two long-take shorts (continuous camera through scenes with dissolve/morph); median setup 2.7 s.
- The camera moves 52-70 % of the screen time; mean speed 12-27 % of frame width per second; velocity peak early to middle of a move (0.2-0.7).
- Move vocabulary seen: slow vertical tilt following an object (bell -> rope -> coffin), push in on the face while the character grows, chase behind a moving car then cut to the driver's side, low angle on the hero, POV through the windshield, orbit around a prop, whip pan between set pieces.
- Camera follows the STORY OBJECT, not only the person: moves land on the key word.
- Angles change every shot: eye level, low, high, top-down on the coffin, dutch tilt on impacts; no two neighbours share angle and size.

## Look
- Thick ink outline, sphere-shaded heads, clothes with fold shadows and rim light, held props, one strong expression per beat (smug, furious red eyes, shock).
- Every frame has a foreground element, a subject plane and a rich backdrop, plus particles, light shafts or weather. Colour mood changes per scene (warm interior, blue night, golden dusk).

## Our numbers on the same metrics (The Meter v3 render)
cuts 3.3 per 10 s (ref 2.7), moving 0.49 (ref 0.52-0.70), speed 12.7 (ref 12-27); but the opening 2 s insert and the last 10 s were nearly static (moving 0.0 and 0.29): fixed by deriving the push of every key from its duration (creep of at least 0.15 % per frame).

## Round log (same camera_logic metrics on our GPU renders of The Meter)
| render | moving | speed %w/s | note |
|---|---|---|---|
| refs (3 shorts) | 0.52-0.70 | 12-27 | |
| v3 | 0.49 | 12.7 | zoom-only pushes, 2 s static insert |
| v5 | 0.41 | 8.9 | creep push derived from duration (zoom still not read as motion) |
| v6 | 0.55 | 11.1 | orbit drift on every key: in the reference range; last 10 s still slow (6 %w/s), cta is a single key |

## Four-reference frame analysis (added)
Measured: cuts per 10 s 1.8-4.7, median setup 1.6-3.5 s, camera moving 89-99 % of time (push 50-73 %, pull 18-39 %), mean zoom per setup 26-46 %, pan 4-7 % width/s. Full write-up and the integration list: `docs/styles/learn/four-refs-analysis.md`.
