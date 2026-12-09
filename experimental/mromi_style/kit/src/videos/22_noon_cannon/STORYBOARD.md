# 22_noon_cannon: "The cannon that told Paris noon" (storyboard, 29.9 s of voice, 9:16)

Status: `tools/gate.sh` GATES: PASS (hard 0, 24 warnings); `plan_lint` PASS; `plan_build --check` PASS.
Eyes step: **13 of 18 shots FAIL** (review/review.json). The gates pass, the pictures do not: the cannon is drawn in the wrong place, a pot hides the motto, the watch is invisible. See SKILL_ISSUES.md items 24-28.
Review sheet: `src/videos/22_noon_cannon/review/sheet.jpg` (full-size stills in `kit/build/22_noon_cannon.review/f<frame>.png`, body shots in `review/body.jpg`).
Stills were rendered at 720 px with `LOOK_TIER` unset (preview tier crashes, issue 24).

## The true story and two sources
In 1786 the watchmaker Rousseau set a small bronze cannon in the Palais-Royal garden in Paris, on the Paris meridian, with a magnifying glass over its fuse.
At solar noon the sun through the glass lit the fuse and the cannon fired, so Parisians set their pocket watches by it. It only fired when the sun was out; the plinth is cut with
*Horas non numero nisi serenas* ("I count only the serene hours"). The cannon was stolen in 1998; the copy has no glass and is fired by hand.
- Atlas Obscura, "Small Cannon of the Palais Royal": https://www.atlasobscura.com/places/small-cannon-of-the-palais-royal (design by Rousseau, 1786, glass sets a wick alight at noon, Parisians regulate pocket watches, motto, stolen 1998, replica).
- BnF Passerelles, "Le petit canon qui tonne l'heure": https://passerelles.essentiels.bnf.fr/fr/chronologie/construction/ae7c8a67-1b2b-47bc-9024-4a69f1cd49cc-palais-royal/article/a2f887ca-8a6a-4576-b1ac-e384e4875497-petit-canon-qui-tonne-heure (installed 1786, fires at noon "if there is sun", glass focuses the sun on the fuse, theft in 1998, glass gone, now fired by hand on Wednesdays).
- Corroboration for the theft and replica: https://fusac.fr/my-french-neighbor-and-the-palais-royal-cannon/
Disputed: the replica date (2002 in Atlas, 2004 in BnF): not in the script. Invented: the neighbour's scoffing line, the two characters, the staging, the man of today.

## Script (voice 29.9 s, 86 words, natural tempo)
1. A cannon in Paris fired itself at noon, with nobody near it.   (hook, 12 words)
2. A watchmaker aimed a magnifying glass at its fuse.
3. His neighbour laughed. Cannons make noise, not time.   (doubt)
4. At noon, the sun crossed the glass, lit the fuse, and boom.
5. Soon, Paris set its watches by it.
6. | But on cloudy days, it stayed silent.   (turn; joke setup, s11)
7. Carved on its base: I count only the sunny hours.
8. | So it was never late. It just didn't show up.   (joke payoff, s14)
9. | Thieves stole it. Today, a man fires the copy by hand.   (button)

## Shots
Camera columns: lens in mm; "wide-lens pot" = potted plant placed in front of the camera for the foreground gate.
| shot | seconds | in frame (plan) | camera |
|---|---|---|---|
| s1 | 0.0-2.35 | grandma walks to the cannon, startled; no watchmaker yet | FS, 35 mm, establish crane down, lin |
| s2 | 2.35-4.1 | grandma alone near the cannon | MS, 24 mm, push |
| s3 | 4.1-5.65 | watchmaker beside the cannon, hand toward the glass | MS, 24 mm, reveal |
| s4 | 5.65-7.4 | the magnifying glass on its arm | insert CU, 100 mm, side -30 |
| s5 | 7.4-9.0 | watchmaker + grandma laughing, cannon behind | MS two-shot, 24 mm |
| s6 | 9.0-10.65 | watchmaker over grandma's shoulder ("not time") | OTS as WS, 85 mm, side -1 |
| s7 | 10.65-12.45 | watchmaker, lens, cannon at noon | MS, 24 mm, push |
| s8 | 12.45-14.05 | glass lights the fuse | insert CU, 100 mm |
| s9 | 14.05-15.5 | boom: grandma jumps, watchmaker proud | FS, 24 mm, pull |
| s10 | 15.5-17.4 | grandma and her pocket watch | MCU, 85 mm |
| s11 | 17.4-19.5 | cloudy: both look at the silent cannon | WS from above, 24 mm |
| s12 | 19.5-21.2 | watchmaker points at the plinth | MS, 24 mm |
| s13 | 21.2-23.2 | the carved motto | insert CU, 100 mm |
| s14 | 23.2-24.7 | "never late": two-shot | MS, 24 mm |
| s15 | 24.7-26.2 | "didn't show up": watchmaker + plinth | MS, 24 mm |
| s16 | 26.2-27.43 | "thieves stole it": empty plinth, watchmaker | MS, 24 mm, shock |
| s17 | 27.43-28.7 | today, golden light: a man at the copy (dissolve) | WS, 24 mm |
| s18 | 28.7-30.3 | his hand fires the copy | insert CU, 100 mm |

## Verdict per still (what I see in the picture)
Cannon problem in every verdict below: the `cannon_01` model draws as a small black barrel poking out of the facade wall about 1 m above ground (right side), not on the plinth.
- f35 (s1): FAIL. Grandma walking, face readable, nobody cut. Plinth (dark stone block, left) is empty but for the lens disc; the cannon is a floating barrel in the wall. Place = paved plaza + orange apartment block + six identical clay pots + bench, bin, lamp: dressed, but it does not read as the Palais-Royal garden (no arcade, trees or gravel).
- f16 (s1 noun "cannon"): FAIL (same picture, the noun is not on the plinth and is under 4 % of the frame).
- f97 (s2): FAIL. Grandma readable; cannon again in the wall; the plinth is bare.
- f146 (s3): FAIL. Watchmaker in hat and apron, face readable; his arm does not touch the glass; cannon not in frame.
- f196 (s4) and f176 (noun "glass"): PASS. A pale-blue disc on a black post: reads as a lens or plate; the wall behind is plain; no fuse, no cannon.
- f246 (s5) / f259 (noun "Cannons"): FAIL. Two people, grandma laughing with arms up, faces readable; foreground leaves cover the lower half; no cannon in frame.
- f295 (s6): PASS with a note. Both faces readable with arms crossed; it is a wide two-shot, not an OTS.
- f346 (s7): FAIL. Watchmaker with arm out, tiny lens beside him, no cannon on the plinth.
- f398 (s8) and f376 (noun "glass#2"): PASS. Same glass close-up; no flame or fuse is shown.
- f443 (s9, body): FAIL. Both standing, grandma arms up; the cannon that fired is the floating barrel; no flash.
- f494 (s10, body) / f482 (noun "watches"): FAIL. Grandma's hands are empty: no watch visible; she is at the left edge.
- f554 (s11, body): FAIL. Both look sad beside the plinth; cannon floating in the wall; no cloud or grey light.
- f610 (s12): FAIL. Watchmaker readable; a pot covers his lower third; the motto sign on the plinth is not visible.
- f666 (s13) / noun "hours": FAIL. A pot stands in front of the sign: no text readable, his head cut at the top edge.
- f718 (s14): PASS. Clean two-shot, worried vs smug, both faces readable.
- f764 (s15): PASS. Watchmaker with open mouth, empty plinth behind (reads as "it did not show up").
- f804 (s16): FAIL. The plinth is empty (right) but a big pot and leaves hide his torso; face small.
- f842 (s17): FAIL. Man in boater readable, warmer light, plinth is a dark box with no cannon.
- f885 (s18) / f872 (noun "copy"): FAIL. Only a blank window in a wall and dark paving.

Is the place dressed with real objects? Yes: Poly Haven street lamp, benches, bin, planters, potted plants, flowers, shrubs, three apartment facades, pavement and sand paths. Does it look like a real place? A generic orange-block plaza yes; Paris-garden no.
Does anyone get cut or hidden? s13 (head at the edge), s5/s12/s16 (pots over bodies). Are nouns readable? glass yes; cannon, watch and motto no.
