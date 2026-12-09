# STORYBOARD: 19_dishwasher ("The Dishwasher")

Vertical story short, 30 s (voice 0.35-29.1 s), kitchen + diner interiors. Storyboard only, no video render.
Status: `bash tools/gate.sh 19_dishwasher` = GATES: PASS (hard=0, **1 waived**), `plan_lint.mjs` = PASS, `plan_build.mjs . 19_dishwasher --check` = PLAN BUILD: PASS.
**The storyboard itself is weak:** 10 of 16 shots are FAIL in `review/review.json` after looking at the stills. The gates pass; the pictures do not tell the story well (details below).

## The true story and two sources
Josephine Cochrane (Shelbyville, Illinois, a socialite) built the first commercially successful dishwasher: wire compartments measured to the plates, cups and saucers, in a wheel laid inside a copper boiler, with soapy water squirted up over the dishes. She patented it in 1886 and, after her husband died and left her in debt, ran the business. Homes mostly lacked the hot water for it, so restaurants and hotels were the first big buyers. Her famous reason, that servants kept chipping her china, is her own press account; a historian found little support for it in the census.
- Claim status: invention, 1886 patent, wire racks in a copper boiler, hotels/restaurants first, hot-water problem: **true** (both sources). "Servants chipped the china": **disputed** (her own 1912 interview; the History.com source checked the census). Husband's death and debt: Lemelson-MIT only, plus Wikipedia-level general knowledge (**single source**, mild).
- Source 1: Lemelson-MIT, "Josephine Cochrane": https://lemelson.mit.edu/resources/josephine-cochrane
- Source 2: HISTORY.com, "Who Invented the Dishwasher?": https://www.history.com/articles/dishwasher-inventor-josephine-garis-cochran (also used: Chicago Tribune on patent No. 355,139: https://www.chicagotribune.com/2013/10/21/the-mechanical-dishwasher-1886/)
- Invented: the kitchen, who stands where, the servant standing by. Joke: she blamed "servants" and the 1880 census (HISTORY.com) found one servant. I scripted "The census shows one", which is a simplification: Herold's finding is one servant plus a boarder in 1880, none in 1870.

## Script (script.txt, 82 words, voice ends 29.11 s)
```
A rich woman in Illinois washed her own china.
Josephine Cochrane said her servants kept chipping her plates.
So she scrubbed them herself, and hated it.
Then her husband died and left her in debt.
She measured every plate and cup, then built wire racks to fit.
The racks sat in a copper boiler, and soapy water squirted up.
In 1886 she patented the dishwasher.
Homes lacked the hot water, so restaurants bought it first.
|And the servants? The census shows one.
```
Beats: hook = line 1 (picture: rich woman washes her own china, servant stands idle). Turn = "Then her husband died..." (the rich woman is in debt). Joke: setup s3 ("servants", plural) and payoff s16 (a single servant, "one"), 25 s apart.

## Shots
Camera numbers are measured (review/DIRECTION.md). Lens: 24 mm wide / 35 mm normal / 100 mm macro.

| shot | seconds | in frame | camera | review |
|---|---|---|---|---|
| s1 | 0.0-1.9 | kitchen: woman (orange dress, cap) at counter, servant (teal dress) arms crossed, pan, kettle, rug, crate, pictures | FS establish, 24 mm, crane down + push, 4.5 -> 3.8 u | FAIL |
| s2 | 1.9-3.3 | plate_1 on counter edge, wood wainscot | CU insert, 100 mm, macro slide, 3.9 -> 3.1 u | FAIL |
| s3 | 3.3-5.1 | woman + servant two-shot, tins shelf, kettle, barrel | MS relation, 35 mm, swing, 7.2 -> 6.2 u | PASS |
| s4 | 5.1-6.65 | plate_2 on counter edge | CU insert, 100 mm, 3.9 -> 3.1 u | FAIL |
| s5 | 6.65-9.2 | woman at counter, plates and cup on it | MS tension, 35 mm, push, 6.1 -> 4.3 u | FAIL |
| s6 | 9.2-11.5 | woman walking left to right, rug, bare wall | MS calm, 35 mm, drift/push, 9.5 -> 4.6 u | FAIL |
| s7 | 11.5-13.4 | woman reaches to cup, plates, pan | MS relation, 35 mm, swing, 3.9 -> 3.7 u | PASS |
| s8 | 13.4-15.35 | copper boiler with wheel and plates | CU insert, 100 mm, 7.0 -> 5.5 u | FAIL |
| s9 | 15.35-17.0 | woman, boiler on bench, blue rug | MS relation, 35 mm, swing, 8.7 -> 7.2 u | FAIL |
| s10 | 17.0-19.1 | same, woman cranks | MS tension, 35 mm, push, 8.75 -> 6.3 u | FAIL |
| s11 | 19.1-21.3 | 1886 calendar card over the machine | WS awe, 24 mm, crane up, 8.3 -> 6.9 u | PASS |
| s12 | 21.3-23.5 | woman proud beside the boiler | MS calm, 35 mm, 8.8 -> 7.5 u | FAIL |
| s13 | 23.5-24.9 | kettle on the counter | CU insert, 100 mm, 3.95 -> 3.4 u | PASS |
| s14 | 24.9-26.95 | diner: cook (hat, glasses, apron), boiler behind | FS establish, 24 mm, crane down, 2.7 -> 2.2 u | FAIL |
| s15 | 26.95-28.2 | kitchen: woman + servant, chair, barrel, rug | FS calm, 35 mm, 9.5 -> 8.4 u | PASS |
| s16 | 28.2-30.0 | servant alone, smirk, kettle and pan behind | MCU shock, zoom to 27 mm, then hold/pull | PASS |

Places: `kitchen` (18 x 30 x 3.6 u, scaffolded from the kitchen recipe, then rebuilt) in scenes kitchen_day and kitchen_late; `diner` (scaffolded from the diner recipe). One graphic card: calendar "1886 / Patent 355,139" 19.2-21.1 s. Cast: woman, youngwoman, goldman (cook).

## What each still shows (one line each; stills in `review/stills/`, sheet in `review/sheet.jpg`)
Full-size review files are 360 x 640 (the kit's default Preview size at RES=720 reads 360 wide; see SKILL_ISSUES).
- `f28.png` (s1): two women in a plain room; nobody is scrubbing, the tub is off-frame; a red rug fills the lower 45%; two blank pastel rectangles stand for pictures and a white blob for the window. Not recognisable as a kitchen. Faces readable, nobody cut.
- `f78.png` (s2, same view as noun still `f76.png` "china"): a flat white ellipse on a counter edge between two bands of red wood. It does not read as a plate. Frame is ~85% wainscot.
- `f126.png` (s3): two-shot, both faces readable and uncut; tins shelf, kettle and a chest give a little kitchen. Best frame of the first half.
- `f176.png` (s4, noun still `f179.png` "plates"): the same white ellipse and wood; no chip, no people.
- `f238.png` (s5): woman at the counter, hands at her belly, tub not in frame; three white ellipses and a cup on the counter. Face readable. Does not show scrubbing.
- `f310.png` (s6): small woman at left mid-stride; ~60% rug, floor and bare wall. Reads as a mostly empty room.
- `f374.png` (s7, noun stills `f374.png` "plate" and `f390.png` "cup"): large woman reaching toward a cup on a row of discs; the cup reads as a cup, plates as discs. Counter, pan and chest in frame. OK.
- `f431.png` (s8, noun still `f428.png` "racks"): an orange tub with a pale lid-like wheel and white blobs on its rim; the racks are not recognisable. A blown-out window at top.
- `f485.png` (s9, noun stills `f466.png` "racks#2" and `f502.png` "boiler"): woman small at left, boiler an orange tub on a dark bench at right, a blue rug fills the lower 40%. Boiler is readable as a tub, not as a machine.
- `f542.png` (s10): the same view; no water squirt, no cranking visible.
- `f606.png` (s11): 1886 PATENTED card with Patent 355,139, inside the frame and readable; the scene behind it is dimmed.
- `f672.png` (s12, noun still `f673.png` "dishwasher"): woman small and proud beside an orange tub; the word dishwasher has no recognisable machine under it.
- `f726.png` (s13): a vintage kettle in CU, readable and nicely lit, on a counter; nothing shows "no hot water".
- `f778.png` (s14): cook in a brown hat and apron, large, grinning, faces readable and uncut; behind him a dark wood wall, a green rug and a copper tub. Not recognisable as a diner (no counter, sign or stools in frame).
- `f827.png` (s15): wide of the two women with chair, barrel, rug and counter; real-looking enough as a plain kitchen; faces small but readable.
- `f873.png` (s16): the servant in MCU, smirk, a kettle and pan behind; one arm points sideways, no raised finger.

## Honest summary
- Gates and lint pass because the plan is geometrically legal (nothing floats, nobody is cut, nouns are >= 4.5% tall). The stills show a sparse, flat room: wood wainscot, one tan wall with blank rectangles, big flat rugs.
- Hand-built plates, tub, boiler and wheel read as ellipses and tubs. The catalog has no plate, cup, tub, jar or rack, so every hero object is a primitive-looking kit.
- Hook: a moving subject and a contradiction (rich woman washing) are not in the picture. Two women stand next to each other.
- The turn (debt) is carried only by a facial expression and the voice; the joke (one servant) works mainly through the voice.
- I did not iterate on the pictures after the review, because the brief limited me to about 8 gate-fix cycles and asked for an honest review rather than a pass.
- Files: `script.txt`, `audio/` (voice.wav, words.json, sentences.json, script.json), `plan/*.json`, generated `timeline.ts, stage.ts, takes.ts, solids.ts, look.ts, set.tsx`, `review/{sheet.jpg,review.json,DIRECTION.md,PANEL_TIMELINE.md,stills/}`. Scratch (plan generators, probes): `/projects/sandbox/work/sb1/`.
