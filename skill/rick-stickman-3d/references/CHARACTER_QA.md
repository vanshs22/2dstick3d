# Character QA: every way a character can be wrong, and what stops it

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Each row is a failure seen in practice or reasoned out. **PREVENT** means the engine makes it impossible by construction.
**CHECK** means code reports it: `blocking.js` prints `ISSUE`, `char.js` prints `CARD ISSUES`, and `main.js` prints
`SHOT ISSUE`. **LOOK** means only eyes can judge it: use the checklist in `SCENE_LOGIC.md` §8 on every frame.
A shot is finished only when all CHECK lines are silent and every LOOK item is a yes.

## A. Anatomy and limbs
| failure | guard | where |
|---|---|---|
| zig-zag / over-folded arm | CHECK: elbow under 34° (under 17° for hand-to-face landmarks) | char.js drawArm |
| elbow bending backwards or up | PREVENT: of the two IK solutions, the lower elbow wins (and slightly outward for low hands) | char.js drawArm |
| arm crossing the body by mistake | PREVENT: index 0 is always the screen-left shoulder (mirrored targets are re-sorted) | char.js |
| raised or gesturing arm hidden behind the torso | PREVENT: active hands are drawn in front of the body | char.js draw order |
| hand target missing the body (chin, hip…) | PREVENT: hands aim at named LANDMARKS computed from the live skeleton | char.js `lm()` |
| hand inside the head | CHECK (except hand-to-face landmarks: chin, mouth, forehead, ear, cheek) | char.js validator |
| feet off the ground or sinking | PREVENT: hips lower until both feet reach; CHECK `foot off the ground` | char.js |
| knees bending backwards | PREVENT: knees bend toward the facing side | char.js legs |
| body off balance (weight outside the feet) | CHECK, except run, fall, push, pull | char.js validator |
| reach impossible (target too far) | CHECK `hand target out of reach`: move the character, never stretch the arm | char.js solver |

## B. Pose versus action
| failure | guard | where |
|---|---|---|
| verb shown by a standing body (planting while upright) | PREVENT: below-shoulder work targets make the body hinge at the hips, then the knees; CHECK: ground work must have gaze `work` | char.js solver, blocking.js |
| unknown verb improvised badly | CHECK: an unknown verb needs `task.body/tool/contact/effect` plus pose data | blocking.js |
| action needs a tool that is missing | CHECK: NEEDS table (plant→sapling, dig→shovel, read→book…) | blocking.js |
| sitting on air | CHECK: the seat must exist in the place; `sit` without a seat shows `hand… short` | blocking.js, char.js |
| talking pose without speech, or speech without talking | CHECK: `says` versus emotion/mouth | blocking.js |
| listener with an open mouth | CHECK: an open mouth while not speaking (unless a shock/anger reaction) | blocking.js |

## C. Objects and hands
| failure | guard | where |
|---|---|---|
| object floating (no hand, no support) | CHECK `floats` | char.js validator |
| hand not on the object's grip | CHECK `misses the … grip by N px` | char.js validator |
| object held by the wrong hand | CHECK: `holds X but its holder is Y`; the picture side is printed next to every hand | blocking.js |
| two-handed object in one hand | CHECK | blocking.js |
| writing on nothing | CHECK: the other hand holds it, or it is on a table/lap | blocking.js, char.js |
| object covering the face | PREVENT: reading height sits below the chin; auto-repair slides objects until the arms have room | char.js placeObjects |
| object from nowhere / object vanishing | CHECK: the previous shot's holder versus this shot's (hand-off required), and look-ahead to the next shot | blocking.js |
| item not modelled | CHECK: an item must exist in ITEMS/PROPS with grips | blocking.js |

## D. Facing, gaze and views
| failure | guard | where |
|---|---|---|
| looking away from the person spoken to | PREVENT: facing and gaze turn to the gaze target; CHECK: the target must exist | main.js placeCast, blocking.js |
| front face shown while the camera is behind | PREVENT: views (front/side/back) come from world facing versus the camera | main.js renderFrame |
| card edge-on from a high camera | PREVENT: the card tilts toward the lens above 35° elevation | main.js |
| L/R confusion when authoring | PREVENT: own L/R in the film file, with the picture side printed on every line | blocking.js, char.js |
| eyes not on the task | PREVENT: gaze goes automatically to the task object or pen tip; the head dips | char.js |

## E. Light and material
| failure | guard | where |
|---|---|---|
| character parts glowing (white cap blooms) | PREVENT: card colour is clamped below the bloom threshold | main.js card shader |
| lantern or lamp not glowing | PREVENT: glowing props paint a glow map and get a real point light that follows the view | char.js glows, main.js |
| lit side opposite to the scene's key light | PREVENT: the `light` side is computed from the key light's screen position | main.js placeCast |
| character not grounded in the world | PREVENT: contact shadow + real cast shadow on every card | main.js card |

## F. Clothing, identity and scale
| failure | guard | where |
|---|---|---|
| outfit or hair changing between shots | PREVENT: identity lives in `cast`, so shots can't change it | blocking.js |
| face changing between shots | PREVENT: face asymmetry is seeded by the character's name | char.js |
| summer clothes in snow or rain outdoors | CHECK | blocking.js |
| impossible height | CHECK: height must be 0.5-1.3 | blocking.js |
| hat/hair wrong from behind (front panel, face) | PREVENT: the back view hides the face and front details; the cap shows its crown + strap opening, and hair covers the head down to the nape | char.js |
| hands/props showing in the back view | PREVENT: in the back view every arm and object is drawn BEHIND the body (they are in front of the character); forward offsets go to 0; own-left grips mirror to the picture-left | char.js |
| front-only clothing seen from behind (buttons, pocket, bib, apron panel, tie) | PREVENT: hidden in the back view; back details are drawn instead (collar band, centre seam/vent, overalls straps over the shirt, apron bow) | char.js |
| thin, uniform ink | PREVENT: limbs 0.18 head radius; every outline (head, body, limbs) carries a second, offset stroke on the shadow side (away from the key light) | char.js SHADE |

## F2. Asymmetry (the refs are never mirror-symmetric; a symmetric card reads as clip-art)
| failure | guard | where |
|---|---|---|
| face centred like an emoji | PREVENT: front view is a 3/4 turn; features sit ~0.24 head-width toward the facing side, far eye 14 % smaller, 4 px higher, closer to the near eye; mouth off-centre | char.js face |
| body like a mirrored pill | PREVENT: the torso bulges on the facing side and is straighter at the back; the button line follows the turn; the head leads toward the facing side | char.js bodyPath/head |
| soldier stance | PREVENT: default contrapposto (weight leg under the body, free leg forward), hands hanging at different heights | char.js ACTIONS/landmarks |
| even shoulders | PREVENT: far shoulder narrower and 8 px lower | char.js frame() |
| chunky body | PREVENT: torso width ≈ 0.73 x head width (the head dominates, as in the refs) | char.js body() |
| outline and face identical for everyone | PREVENT: seeded per-character asymmetry (lumpy outline, uneven eyes/brows, mouth offset) | char.js |

## G. Staging in the shot
| failure | guard | where |
|---|---|---|
| two characters inside each other | CHECK: closer than 0.4 m | main.js checkShot |
| character inside a wall, wardrobe or car | CHECK: chest point inside any object's bounds | main.js checkShot |
| face cut by the frame edge | CHECK | main.js checkShot |
| caption over a face | CHECK | main.js checkShot |
| teleporting between shots | CHECK: over 1.2 m without a walk or dissolve | blocking.js |

## H. Still only for eyes (LOOK)
- Does the emotion fit the story beat (smug at the payoff, shock at the twist)?
- Is the action readable at thumbnail size, with a clear silhouette and no limbs stacked on the face?
- Does the costume fit the era and the place?
- Does the object scale read right next to the body (book about 0.3 m, shovel about 1.4 m)?
- Does a gesturing or reaching arm enter another character's body? Close characters gesture with the hand AWAY from the neighbour, or rest the hand (`rest:chest`).
- Are hands meeting world objects correctly (door handle, cart handle)? Only the card side is checked in code.

## Test scenes (run after ANY change to char.js / main.js / blocking.js)
| command | must show |
|---|---|
| `VW=1600 VH=1280 node render.mjs cast 0` | all 35 actions; the only ISSUE is `sit` (no chair in the sheet) |
| `VW=1250 VH=620 node render.mjs logic 0` | every object task OK; `BROKEN` is rejected |
| `node render.mjs views 0,1,2,3` | front / side / back / high views of one character; the lantern glows, nothing else does |
| `node render.mjs shotbad 0` | 3 SHOT ISSUEs (inside an object, overlap, face cut) |
| `node web/blocking.js films/test_bad.json` | 8+ ISSUEs; `films/test_porch.json` → `blocking OK` |

## Hair (round 7: "fix the characters' hair")
Reference (char atlas, 20 characters): hair is a THIN cap hugging the top and back of the skull; the hairline sits well
above the brows (big clear forehead) with a side part + swoop, or a centre part for women, smoothed down to the ears
with a small knot on top; kids get a few strands sprouting up; the back view covers the back of the head to the nape;
one soft highlight streak, two faint strand lines, the same ink as the head. Never a bowl or helmet down to the brows,
never beads/bands that read as a tiara.
- Code: `hairCap()` in `web/char.js` draws the cap per VIEW (front/three-quarter, side, back); styles are parameter sets
  (`line` hairline height, `part`, `drop` side length, `knot`, `sprouts`, `long`): `HAIR.side` (man), `HAIR.short`
  (young man), `HAIR.kid`, `HAIR.bun` (woman), `HAIR.long`. Hats (`cap`, `fedora`, `beanie`, …) stay separate.
- Checks (look at `references/hair_sheet.png` after any hair change: `VW=1080 VH=1160 node render.mjs hairsheet 0`):
  - [ ] brows fully below the hairline in every view; forehead clear;
  - [ ] the side view shows hair only on the top/back half, behind the ear;
  - [ ] the back view covers the back of the head to the nape (no skin "face" band);
  - [ ] the ink outline follows the hair edge (bug fixed: the outline once traced the last strand line);
  - [ ] the same character keeps the same hair in every shot (hair is part of the cast identity in film.json).
- Long hair (round 7b, "the long hairs are not good"): three parts, in this draw order:
  1. the mass BEHIND head and neck: its top follows the skull (no square corners poking out), slight flare, falls to the
     shoulders, wavy ends;
  2. two locks framing the face, drawn BEFORE the cap so their tops tuck under it; in 3/4 the lock on the facing side
     stays off the cheek;
  3. the cap. Back view: cap + fall are ONE shape from crown to shoulders (two shapes read as a helmet on a curtain),
     with 3 strand lines and a soft parting.
  Check the sheet crop down to the shoulders (`hairsheet` shows 290 px per cell).
