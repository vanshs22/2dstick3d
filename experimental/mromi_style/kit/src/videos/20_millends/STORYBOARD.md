# STORYBOARD: `20_millends` "The Park That Lost Its Tree"

Vertical 9:16, 30 s (voice ends 29.06 s). Test of `skill/rick-stickman-3d`. **Result: gates PASS, but 12 of 14 shots FAIL my own eyes-step review.** Details below and in `SKILL_ISSUES.md`.

## Checks
| check | result |
|---|---|
| `bash tools/gate.sh 20_millends` | `GATES: PASS hard=0 waived=0 warnings=94` |
| `node skill/.../tools/plan_lint.mjs src/videos/20_millends --kit .` | `PLAN LINT: PASS` (4 LINT waivers in story.json, reasons there) |
| `node skill/.../tools/story_lint.mjs` | `STORY LINT: PASS` |
| `node skill/.../tools/plan_build.mjs . 20_millends --check` | `PLAN BUILD: PASS` (0 type errors) |
| `tools/review.sh 20_millends` | ran with `LOOK_TIER` unset (preview crashes, issue 18): 25 stills + `review/sheet.jpg` |
| `review/review.json` | filled by looking: 2 PASS (s6, s11), 12 FAIL |
Output of the checks: `review/checks.txt`. Review sheet: `src/videos/20_millends/review/sheet.jpg`. Stills: `review/stills/f<frame>.png` (360x640). 18 gate-fix cycles were needed (440 hard fails at first).

## The true story and its sources
Mill Ends Park in Portland, Oregon, is a circle 2 ft (0.61 m) across, 452 sq in, in the median of SW Naito Parkway at Taylor St. It began in 1946-48: a hole where a light pole was meant to go stayed empty and filled with weeds; Oregon Journal columnist Dick Fagan planted flowers in it and named it after his column "Mill Ends" (dedicated 17 March 1948). Guinness listed it as the world's smallest park from 1971 (until Feb 2025). In March 2013 its one tree was stolen; Portland Parks planted a replacement sapling (about $3) and the stolen tree turned up lying beside it. In April 2013 two Britons from Burntwood (promoting a "world's shortest fun run" at Prince's Park) said it was no park (no fence, no room for a picnic); Portlanders put a fence and a toy soldier with a bazooka in it. The joke is the toy guard.
1. City of Portland, Parks & Recreation, "Mill Ends Park": https://www.portland.gov/parks/mill-ends-park (hole for a light pole, Fagan, 1948, 2 ft, Guinness 1971); and Wikipedia "Mill Ends Park": https://en.wikipedia.org/wiki/Mill_Ends_Park (also 2013 tree theft, replaced, found; fence and armed guard).
2. Tree theft: The Oregonian/OregonLive, "Tree stolen from Portland's Mill Ends Park returned": https://www.oregonlive.com/portland/2013/03/tree_stolen_from_mill_ends_par.html and Portland Parks news, "Tree Stolen from World's Smallest Park Has a New Home": https://portland.gov/parks/news/2013/3/26/tree-stolen-worlds-smallest-park-has-new-home ($3 sapling: New York Daily News, https://www.nydailynews.com/2013/03/10/tiny-tree-stolen-from-portlands-worlds-smallest-park-returned/).
3. Fence, bazooka soldier and the picnic quip: AP, "Brits, Americans feud over park, tongues in cheeks" (Yahoo copy: https://www.yahoo.com/news/brits-americans-feud-over-park-tongues-cheeks-182725217.html) and ABC News, "Controversy Over Guinness' 'Smallest Park' Designation": https://abcnews.com/blogs/headlines/2013/04/controversy-over-guinness-smallest-park-designation/ (three toy figures incl. a toy soldier, a small fence).
Disputed/avoided: how many days until the tree was found (sources say one day or about two), so the script says "soon". Invented: who stood where, the Guinness sign, the worker, the Briton's look.

## Script (`script.txt`, voice via piper, 8 sentences, 84 words, ends 29.06 s)
```
Someone stole the only tree from Portland's two-foot park.
|It began with an empty hole meant for a lamp post.
A newspaper man planted flowers in it, and called it a park.
|Guinness named it the smallest park in the world.
|The city replaced the tree with a three-dollar sapling.
|Soon, the old tree turned up, lying beside it.
|Then England said it was no park: no fence, no picnic room.
|So Portland built a fence, and posted a toy soldier with a bazooka.
```
Beats: hook (s1), turn = "old tree turned up" (s9), joke setup s11 ("no fence, no picnic") to payoff s13 ("toy soldier with a bazooka"), 4.3 s apart.

## Place
One scene `median_day` (bright day, street median, `place_scaffold street` edited): brick pavement, kerbs, a median with four ground patches (meadow, sand, plaster, brick), a concrete ring r 0.2 u with soil and a MILL ENDS PARK sign, a street lamp, bins, hydrants, benches, planters, shrubs, trees, crate, a Guinness sign on a post, two facade models behind. Cast: youngman (thief), goldman (Fagan), rancher (city worker), preacher (the Briton, dark suit and black hat).

## Shots (plan = `plan/shots.json`; camera facts from `review/DIRECTION.md`)
| shot | seconds | what is in frame (as planned) | camera |
|---|---|---|---|
| s1 | 0.0-2.9 | thief holding the stolen tree beside the ring and its sign (hook) | FS, 55 deg lens, push, lands "tree" |
| s2 | 2.9-5.0 | the empty ring, top down | ECU, 100 mm, high/top, push |
| s3 | 5.0-6.8 | the lamp post (the pole the hole was meant for) | MS to FS, crane up, 39 deg |
| s4 | 6.8-8.9 | Fagan with his flowers beside the ring | MS to MCU, push |
| s5 | 8.9-10.9 | flowers in the ring + tiny sign | CU, 100 mm, pull |
| s6 | 10.9-13.0 | Fagan beside the GUINNESS RECORD sign | MS to MCU, push |
| s7 | 13.0-15.4 | city worker beside a crate with the spare sapling | MS, swing 20 deg |
| s8 | 15.4-17.4 | the new sapling in the ring | ECU, 100 mm, macro slide |
| s9 | 17.4-20.2 | old and new saplings side by side | MS to FS, pull |
| s10 | 20.2-22.2 | the Briton to camera: "England said it was no park" (setup shot) | CU, symmetric, push |
| s11 | 22.2-25.1 | the Briton points at the bare ring | MS, swing -25 deg |
| s12 | 25.1-26.5 | the little fence goes up around the ring | ECU, 50 mm, macro slide |
| s13 | 26.5-28.6 | the toy soldier with the bazooka (payoff) | MCU, snap zoom on "soldier" |
| s14 | 28.6-30.0 | the Briton backs away from the tiny guard | WS to EWS, pull |

## Per still: what I actually see
(Files in `review/stills/`; "noun" stills are the extra frames the skill renders at each story noun. I opened full size: f44, f118, f178, f236, f247, f297, f358, f426, f492, f551, f564, f636, f710, f774, f793, f826, f859, f879; f43, f91, f182, f343, f459, f490, f836 are judged from the sheet and from the shot frame beside them.)
- `f44.png` (s1, "tree") and `f43.png`: CU of the thief's face and torso, mouth gritted, hands on chest; the "tree" is a few green twigs on his shirt; MILL ENDS PARK sign visible at the bottom in weeds, hydrants and bins behind. Hook picture not delivered. Not a FS; nobody cut but the tree is unreadable. FAIL.
- `f118.png` (s2): top-down on a grey ring with brown soil, a fern and a fallen sign inside, 30 orange flowers around, brown sand slab across the bottom. Ring readable, hole not empty. FAIL.
- `f91.png` (s2 noun "park"): same top-down view, sign lying in the ring, only readable at the edge. FAIL.
- `f178.png` (s3, "lamp"): black Victorian lamp clearly readable on a brick plaza, bins, hydrants, a GUINNESS RECORD sign standing in front of its foot; Fagan and the worker cut by the bottom corners; the building behind is floating panels with sky between. Real brick street, wrong objects in front. FAIL.
- `f182.png` (s3 noun "lamp"): the same frame a moment later. FAIL.
- `f236.png` (s4, "man planted"): Fagan (face readable, arms spread, empty hands) in a weedy bed, thief cut by the left edge, bin cut at lower left, GUINNESS sign cut at right. FAIL (flowers missing).
- `f247.png` (s4 noun "flowers"): same, bed is a rectangular raised weed bed with a brown side, no flower in his hand. FAIL.
- `f297.png` (s5): a trash can fills 85 % of the frame; ring and flowers are a sliver at the right edge. FAIL.
- `f358.png` (s6, "named it"): Fagan in front of a readable GUINNESS RECORD sign, two hydrants and two bins as foreground, lamp and facade behind; looks like a dressed street (facade panels float at the top). PASS.
- `f343.png` (s6 noun "Guinness"): the sign is cut by the lamp/bin foreground, a black lamp lantern cuts the lower right. Readable. PASS with the above.
- `f426.png` (s7): the worker (face readable) behind a crate with three tiny twigs; sign cut at left; trash-can rim at the bottom. Tree noun barely recognisable. FAIL.
- `f459.png` (s7 noun "tree#2"): same, worker's face and crate; twigs are the "tree". FAIL.
- `f492.png` (s8, "sapling"): ground-level wall of grass blades and orange flowers, half a green MILL ENDS PARK sign, white pebbles; no identifiable sapling. FAIL.
- `f490.png` (s8 noun "sapling"): same frame. FAIL.
- `f564.png` (s9, "up,"): low across the weed bed with a tiny readable MILL ENDS PARK sign, a hydrant pair and a bin behind; a person's face is cut by the right edge; neither tree visible. FAIL.
- `f551.png` (s9 noun "tree#3"): same, "tree turned"; no old tree beside the new one. FAIL.
- `f636.png` (s10): entirely black, only the caption "then england". FAIL.
- `f710.png` (s11, "no picnic"): the Briton (black hat, dark coat, pointing arm, face readable) and Fagan, whole figures, a weedy bed between them on a brick patch, hydrant at right, grey road in front, panel-facade behind. The ring is a green patch, not a circle. PASS (street reads; the "no fence" ring is weak).
- `f774.png` (s12, "built"): blurred low shot between a trash can and a lamp/bin lid; a small MILL ENDS PARK sign and pebbles in the bed in the distance; no fence. FAIL.
- `f793.png` (s12 noun "fence"): a lid and a bin in front, bed behind, white pebbles; no fence visible. FAIL.
- `f826.png` (s13, "a toy"): a green cylinder with a beige cap standing in tall grass blades and orange flowers, with a low white box behind (fence panel); looks like a pot, not a toy soldier; no bazooka. FAIL.
- `f836.png` (s13 noun "soldier"): judged from the contact sheet only (I did not open it full size): the same green-cylinder-in-grass frame as `f826`, caption "soldier". FAIL.
- `f859.png` (noun "bazooka", but frame 859 = 28.63 s is already shot s14) and `f879.png` (s14): wide on a brick plaza with lamps, hydrants, bins and benches; the Briton (black hat, face readable) and Fagan stand whole, the thief is half behind the Briton; the bed, soldier and bazooka cannot be told apart at this size; panel facade with sky gaps behind. FAIL for the soldier/bazooka nouns, but the place reads as a real street. (The skill's noun still for "bazooka" lands in the next shot.)

## What this storyboard cannot yet do
It does not deliver the hook contradiction (a tree thief and a two-foot park) or the payoff object (toy soldier with a bazooka). Fixes I would make with another cycle (not done; each look costs about 30 min): put the thief in a true FS and make the tree a real model taller than 0.4 m; remove the trash-can/hydrant foreground objects from the insert corridors and find another way to pass DRESS; replace the four ground patches by one ring in a brick median; replace the factory/apartment facade models by assembled `Building`s; find why s10 is black; build the soldier from more than one cylinder or choose another payoff noun.
