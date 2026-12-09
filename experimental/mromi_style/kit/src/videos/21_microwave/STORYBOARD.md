# 21_microwave: STORYBOARD

Slug `21_microwave`. A storyboard only: no video was rendered. Review sheet: `src/videos/21_microwave/review/sheet.jpg` (stills in `review/stills/`, notes in `review/review.json`, skill problems in `SKILL_ISSUES.md`).

## Results
- `bash tools/gate.sh 21_microwave`: GATES: PASS (hard=0, waived=0, warnings=7)
- `node tools/plan_lint.mjs` (skill): PLAN LINT: PASS
- `node tools/plan_build.mjs ... --check` (skill): PLAN BUILD: PASS
- Eyes step (`review.sh`, real stills): 6 of 17 shots PASS, 11 FAIL (see below). `review.py ok` refuses the review, as it should.
- Waivers: 2 lint waivers in story.json (setting "kitchen", keywords "metal"), each with a reason. No gate waivers.

## The true story
In 1945 Percy Spencer, an engineer at Raytheon who worked on radar magnetrons, stood next to an active radar set and found that a candy bar in his pocket had melted. He tried popcorn kernels next to the magnetron, and they popped. He then tried an egg in a kettle; the egg burst. Raytheon filed a patent for microwave cooking on 8 October 1945 (granted 24 January 1950). The first commercial microwave oven, the Radarange (1947), was about 6 ft tall and weighed about 750 lb.
- Status: the melted candy bar, the popcorn, the patent date and the 1947 Radarange are documented (true). The brand of the bar is disputed, so it is not named. The egg exploding in a co-worker's face is told in popular retellings (Wikipedia, which itself says "according to legend" for the candy bar) and is legend-level: label it `disputed`.
- Source 1: Library of Congress, "Ride the (electromagnetic) Wave with Percy Spencer!", https://blogs.loc.gov/inside_adams/2021/01/microwaves/ (candy bar melted by radar sets, patent filed 8 Oct 1945 / granted 24 Jan 1950, Radarange about 6 ft and 750 lb from 1947).
- Source 2: MIT Lemelson Center, Percy Spencer, https://lemelson.mit.edu/resources/percy-spencer (magnetron, melted chocolate bar, popcorn kernels popped, patent 8 Oct 1945, Radarange 1947).
- Egg-in-the-face detail: https://en.wikipedia.org/wiki/Percy_Spencer (egg in a tea kettle, burst in a co-worker's face); the Science source IOP Spark (https://spark.iop.org/melting-bar-exploding-egg) reports the egg tremoring, I could not open it (403).
- Beats: HOOK "He popped popcorn with a radar machine." Turn: "They popped." Joke: egg in a kettle (s9) then "The egg burst in his face." (s12). Button: "Today, nearly every kitchen has one, mostly for popcorn." Invented: lab layout, the co-worker's look, which radar set.

## Script (voice 29.9 s, piper natural tempo)
1. He popped popcorn with a radar machine.
2. You see, in nineteen forty five, Percy Spencer worked on radar gear.
3. One day, a candy bar in his pocket melted.
4. So he sent for popcorn kernels, and held them near the machine.
5. They popped.
6. Next morning, he put an egg in a kettle, and aimed the machine at it.
7. A co-worker leaned in to look.
8. The egg burst in his face.
9. Spencer built a metal box around the machine, and filed a patent.
10. Today, nearly every kitchen has one, mostly for popcorn.

## Shots (17, scene `lab_day`; the lab is a recipe-based interior 18 x 38 x 2.6 kit units)
| shot | seconds (length) | in frame | camera |
|---|---|---|---|
| s1 | 0.00-1.70 (1.7) | Spencer + popcorn bowl + kettle on bench | FS, 35 mm, push |
| s2 | 1.70-3.08 (1.4) | radar set (radio cabinet) on bench, ECU | ECU, 18 mm, macro_slide, insert |
| s3 | 3.08-5.08 (2.0) | whole lab, bench with set in the middle (WS) | WS, 24 mm, push |
| s4 | 5.08-7.38 (2.3) | Spencer + radar set | MS, 50 mm, swing, side 25 |
| s5 | 7.38-10.35 (3.0) | Spencer + kettle | MS, 50 mm, push, side -15 |
| s6 | 10.35-12.30 (2.0) | popcorn bowl ECU | ECU, 18 mm, macro_slide, insert |
| s7 | 12.30-13.96 (1.7) | Spencer + radar set + bowl | MS, 35 mm, push, side -20 |
| s8 | 13.96-15.20 (1.2) | popcorn bowl ECU | ECU, 18 mm, macro_slide, insert |
| s9 | 15.20-16.45 (1.2) | kettle ECU | ECU, 18 mm, macro_slide, insert |
| s10 | 16.45-18.20 (1.8) | Spencer + radar set + kettle | MS, 35 mm, push, side 20 |
| s11 | 18.20-20.24 (2.0) | Spencer + co-worker (two-shot) | FS, 35 mm, swing, side -25 |
| s12 | 20.24-22.01 (1.8) | co-worker face | MCU, 50 mm, pull, side 20 |
| s13 | 22.01-23.70 (1.7) | Spencer + steel cabinet (the box) | MS, 35 mm, push, side 25 |
| s14 | 23.70-25.10 (1.4) | radar set ECU | ECU, 18 mm, macro_slide, insert |
| s15 | 25.10-26.32 (1.2) | notebook ECU | ECU, 18 mm, macro_slide, insert |
| s16 | 26.32-28.50 (2.2) | Spencer + radar set, FS | FS, 35 mm, push |
| s17 | 28.50-30.00 (1.5) | popcorn bowl ECU | ECU, 18 mm, macro_slide, insert |

## Stills and verdicts (what I see; sizes are 360 x 640)
| still file | verdict |
|---|
| review/stills/f26.png | s1 FS: Spencer small (straw hat, readable sceptical face) behind a light-blue bench; hands hidden; popcorn is an unrecognisable bowl with clutter; bottom 45 % is empty salmon floor; ceiling beams and shelves give a hall, not clearly a lab. Not dressed enough at the front. |
| review/stills/f23.png | s1 noun popcorn: same frame as s1 (bowl is about 4 % of height, no kernels): noun NOT readable. |
| review/stills/f72.png | s2 ECU: olive radio cabinet with dials and antenna is readable as equipment (a radio standing in for a radar set), camera head and lamp beside it; a big orange rock fills the right 25 % of the frame. |
| review/stills/f56.png | s2 noun radar: radio cabinet clearly in frame, recognisable as a radio, not as radar. |
| review/stills/f61.png | s2 noun machine: same frame, readable as a machine; the rock still covers the right edge. |
| review/stills/f122.png | s3 WS: whole lab (beams, planks, shelves, stool, plant, bench) but Spencer is about 6 % of the frame height, face unreadable, radar set not readable; looks like a long cafe counter. |
| review/stills/f187.png | s4 MS: Spencer's face readable (sceptical), radar cabinet and kettle on the bench at right, shelves behind; hands hidden by the bench front; floor fills the bottom 40 %. |
| review/stills/f191.png | s4 noun radar#2: radar cabinet visible but small at the right of the bench. |
| review/stills/f266.png | s5 MCU-ish: Spencer's face readable looking right at the kettle, bench with bowls and plants, wood cabinet behind; candy bar and pocket are not drawn; nobody cut. |
| review/stills/f340.png | s6 ECU: an orange wooden wedge over a beige blur; no kernels, no recognisable bowl. |
| review/stills/f335.png | s6 noun popcorn#2: same, not readable as popcorn. |
| review/stills/f394.png | s7 MS: Spencer small at left, the radar cabinet is a tiny shape at the far right edge, half the frame is floor, hands and bowl hidden by the bench. |
| review/stills/f397.png | s7 noun machine#2: radar set barely visible at the edge: not readable. |
| review/stills/f437.png | s8 ECU: the same bowl wedge; nothing shows popping. |
| review/stills/f475.png | s9 ECU: copper kettle reads clearly with a green shrub in front; Spencer's face is cut in half by the left frame edge. |
| review/stills/f491.png | s9 noun kettle: kettle fully readable. |
| review/stills/f520.png | s10 MS: Spencer small, radar cabinet and kettle tiny in the background, floor 40 %. |
| review/stills/f519.png | s10 noun machine#3: radar set not clearly recognisable at this size. |
| review/stills/f577.png | s11 FS two-shot: both faces readable (Spencer left, co-worker in hat and blue jacket right looking at the kettle), bench with objects and cabinets behind: the best-dressed frame; hands hidden by the bench; no egg. |
| review/stills/f634.png | s12 MCU: co-worker's face large and readable (annoyed, hands on head), bench with rocks, camera, shrub, barrels, cabinet behind; no egg or splatter is drawn. |
| review/stills/f686.png | s13 MS: Spencer a tiny figure behind the bench far away, the metal box is a small blue cabinet at left, stool and floor fill the frame. |
| review/stills/f697.png | s13 noun box: small blue cabinet visible at left, not recognisable as a box Spencer built. |
| review/stills/f732.png | s14 ECU: radio set with antenna at left, camera head beside it, orange rock foreground at right; machine readable, no box around it. |
| review/stills/f724.png | s14 noun machine#4: same radio set, readable. |
| review/stills/f771.png | s15 ECU: grey tube, a plant and an orange lamp arm; the notebook is not recognisable; nothing says 'patent'. |
| review/stills/f822.png | s16 FS: completely BLACK frame (caption only): render fault that passed every gate. |
| review/stills/f879.png | s17 ECU: bowl wedge, no kernels, unreadable. |
| review/stills/f878.png | s17 noun popcorn#3: same, not readable. |

## Honest summary
- The place is dressed (about 90 world objects, 25 different models, beams, brick and timber bands, rugs) and the real models read well when they are large in the frame (kettle, radio set, camera head, cabinets). It reads as a workshop or a cafe counter hall more than a 1940s lab: the bench is a light blue steel counter, the floor and rugs come out salmon pink, and the characters are 6-12 % of the frame in most wide shots.
- The three nouns that matter most to the story have no picture: popcorn (a bowl with no kernels), the egg and the candy bar (not drawn). The joke payoff is carried only by the co-worker's face.
- The hands of both actors are hidden behind the bench in every shot, so no contact can be checked by eye.
- s16 is a black frame. s9 cuts Spencer's face at the frame edge.
