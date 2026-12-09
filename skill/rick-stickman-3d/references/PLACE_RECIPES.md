# Place recipes

REALISM_PLAN.md 3.4 and 3b.5: a recipe is "what a place must contain" as data, not code. Each recipe lives at
`kit/src/engine/kits/recipes/<place>.json` (fields: `place`, `kind`, `landmark`, `room` {w,d,h}, `stage` {a,b}, `stage_prop`,
`min` {fg,mid,bg}, `objects`, `gaps`) and `objects` is a plain array of world.json objects, built only from `assets/catalog.json`
models and the existing kit props (Bx, Pl, Scatter, Practical, Sign, ShopFront, Building, CoffeePot, Cam...). A recipe's own ids are
plain (`floor`, `desk_1`, `table`...): `tools/place_scaffold.mjs` adds a prefix when it builds a world.json place from it.

**Units.** 1 kit unit is the height of a person (about 1.67 m). A `Bx` size and every `p` are in kit units. A model is placed at its
real height in metres times 0.6 (`h`, in metres, overrides it). So a real desk is 0.47 high and a Bx desk should be 0.5, not 0.75.

## Every recipe's default is a wide-shot room

The six defaults are big enough for the standard coverage (wide, two-shot, over-the-shoulder, single, insert) and pass CAMROOM,
SETBLOCK, SUPPORT and DRESS as shipped. Build the cast on `stage` and the standard coverage works without touching `--room`.

| place | default room w x d x h | stage (place-local x,z) | objects | catalog models | fg / mid / bg | landmark | insert prop |
|---|---|---|---|---|---|---|---|
| office | 16 x 26 x 5.8 | a 0.35,6.5  b -0.45,5.2 | 70 | 35 | 8 / 56 / 6 | desk_1 | laptop_1 |
| lab | 16 x 26 x 5.8 | same | 67 | 30 | 11 / 46 / 10 | coffee_table | coffee_pot |
| kitchen | 16 x 26 x 5.0 | same | 60 | 33 | 8 / 47 / 5 | table | plate_1 |
| diner | 16 x 26 x 5.0 | same | 60 | 31 | 11 / 44 / 5 | table_1 | plate_1 |
| street | 24 x 30 (open air) | same | 50 | 35 | 4 / 32 / 14 | lamp_1 | shop_2 |
| park | 36 x 30 (open air) | same | 42 | 35 | 4 / 22 / 16 | bench_1 | bench_2 |

Place-local coordinates: the back wall is at `z = 0`, `x = 0` is the centre, `z` grows toward the camera. The furniture stands in a
strip 0 to 4 units from the back wall, the cast on `stage` 5 to 7 units out, and a ring of low props (bin, plant, crate, stool) 3 to
4 units in front of the cast, off the lines from the camera to the faces. That ring is the DRESS foreground (see below). Cameras end
up 3 to 18 units from the cast, so the interiors are 26 deep: a wide shot (24 mm) needs the depth (DIRECTING.md section 7; CAMROOM
fails a camera outside the floor).

How each default was checked: a throwaway video (the `_template` copy with the scaffolded recipe, `woman` and `goldman` on `stage`, and
five shots: WS 24 mm, MS 35 mm two-shot with a swing, OTS 85 mm, MCU 50 mm push, ECU 100 mm insert on the insert prop) was gated with
`tools/gate.sh`. DIRECT, THIRDS, HEADROOM and LEADROOM were waived (camera craft is not what a place recipe owns); every other hard gate
ran. All six: `GATES: PASS hard=0`, also with a calm eye-level variant of the first shot. Fewest distinct dressing objects in a
non-insert shot: office 8, lab 11, kitchen 10, diner 7, street 7, park 7 (park's MCU is skipped: one tree box covers > 40 % of it).
Foreground: 2 of 4 non-insert shots in every probe (the over-the-shoulder shot, and the two-shot past the ring prop).

## Using the scaffold

```
node tools/place_scaffold.mjs kitchen --place home_kitchen --origin 12,40 \
  --kit ../../../experimental/mromi_style/kit \
  --merge ../../../experimental/mromi_style/kit/src/videos/20_new/plan/world.json --check
```

Flags (all optional except `<recipe>` and, in practice, `--origin`):

- `--place <key>` the key in `world.places` (default: `--id`, else the recipe name). It is never empty.
- `--prefix <p>` object ids become `<p>_<id>` (default: `--id`, else the recipe name; a trailing `_` is not doubled). `--no-prefix` (or `--prefix ""`) keeps the recipe's own ids: use it when a story already names them,
  as the `lab` recipe's `coffee_pot`, `cam_obj`, `monitor_1`, `monitor_2`, `work_a`, `work_b`, `coffee_table`, `cam_stand` and `window`
  do for `18_coffee`.
- `--id <name>` shorthand for the two above. `--id ""` still works and means `--no-prefix` with the recipe name as the key
  (it used to create a place whose key was the empty string).
- `--origin x,z` the place origin in world coordinates. The scaffold prints the stage positions in world coordinates on stderr.
- `--room w,d,h` resize the room (the default is already a wide-shot room; widen only when a gate names the shot). The shell (floor,
  back / side walls, ceiling, wall bands) stretches. Furniture keeps its size and its place near the back wall: same `x`, same `z`,
  same `y`. Only things within 1 unit of a side wall follow that wall, and ceiling fixtures follow the ceiling. A smaller room moves
  nothing and lists on stderr what now lies outside it. For the open-air recipes `--room w,d,0` scales the ground strips in proportion; objects stay where they are.
- `--merge <world.json>` writes `places.<key>` into that file (replacing it if present); without it the scaffold prints
  `{"places": {"<key>": ...}}`.
- `--check` validates against `templates/plan/world.schema.json` and that every `model` is in the kit's catalog. It checks shape, not
  gates: the gates need a plan (see the probe above).

`tools/place_scaffold_test.sh` runs `--check` on all six recipes, rebuilds `18_coffee`'s plan with a scaffolded `lab`, checks that
`--id ""` makes no place with an empty key and that `--room 30,60,6` keeps the furniture where the recipe put it.

## The layer rule

Every object may carry `layer: "fg" | "mid" | "bg"` (an optional field in `world.schema.json`). `fg` = near the camera path (a desk or
bin at the open side of the room), `bg` = the shell and anything far or structural, `mid` is everything else. The scaffold fills `mid`
on any object a recipe left untagged. A recipe's `min` field is the count per layer it ships with; `--check` does not enforce it.

## DRESS: what the gate measures (check_dress.ts)

DRESS is a hard gate: a bare room is not a set. For each shot it casts a 36 x 64 grid of rays from the shot camera at 25 %, 50 % and
75 % of the shot against the boxes of the place on screen (the nearest hit wins) and takes the median of the three samples.
`cd kit; VIDEO=<v> DRESS_REPORT=1 npx tsx --tsconfig src/videos/<v>/tsconfig.json src/engine/check/gates.ts` also prints every shot's numbers.

**Structural** (never counts as dressing, only as surface): the ground, any `Bx` / `Pl` with a side of 4 kit units or more (walls,
floor, ceiling, a big rug), a Practical, Dust. Everything else is a dressing object. A `Building` and a `Scatter` have no box: they are
neither dressing nor a blocker.

1. **At least 6 distinct dressing objects per shot.** Distinct = distinct object ids. Ten crates with ten ids count ten; one object
   hit by many pixels counts one. A wall picture is three ids (`_frame`, the picture, `_ground`), a window is six (pane, four bars, sill).
   Does not count: walls, floor, ceiling, Practicals, any box with a side >= 4, ground cover (`Scatter`), a `Building`.
   Fix: put more objects on the part of the wall or floor behind the subject (the line from the camera through the face to the back
   wall is what the long lenses see: a 85 mm over-the-shoulder shot sees a strip about 1.5 units wide there).
2. **At most 35 % of the frame in one structural family** (one `pbr` material, else one id). The message names the ids in the
   family and their shares: `43 % of the frame is plaster (back_wall 43 %)`. Fix: break the surface with real objects (shelf, window,
   door, picture, furniture), with a second material (a wood dado under 1.2, a brick band above 3, a stone strip in a pavement)
   or with a rug narrower than 4. Splitting one wall into two boxes of the same `pbr` does not help: the family is the material.
   Outdoors the families are the ground materials: bands of `brick` / `walk` / `curb` / `road` break up a pavement.
3. **Skipped for a close-up or insert**: when one dressing object covers more than 40 % of the frame, rules 1 and 2 do not apply
   (a macro shot of a cup is legitimately plain). A small prop with a wall behind it does not qualify: frame the prop bigger, or dress
   behind it. The stage props in the table above are chosen so the standard insert passes.
4. **Foreground in at least 30 % of the shots, inserts excluded.** An insert here is a shot whose `sub` names no person. A shot has a
   foreground object when a dressing object, not ground cover and not a flat floor cover (a box lower than 0.1 and 1 or more wide):
   - has its nearest visible point within the **nearest third of the camera-to-subject distance**,
   - shows **no pixel inside the subject's screen rect** (the head box of the people in `sub`, 15 % margin, at least 0.04 of the
     half-frame), so it never covers the face (this is what FGBLOCK and SETBLOCK also want),
   - covers **at least 2 % of the frame outside that rect**. The frame edge may cut it.
   An over-the-shoulder shot (`type: ots`) counts by construction (its `fg` person is the foreground).
   How to satisfy it: put two or three low or mid props (a bin, a planter, a stool, a plant, a crate, a lamp) 3 to 4 units in front of
   the cast and to the side of the camera corridor, so that a wide or medium shot sees them at the frame edge. The recipes ship that
   ring. What does not count: an object between the camera and the face, a rug, grass, a prop only an insert sees.
   When it fails the message says how many shots had one; `DRESS_REPORT=1` names, per shot, the closest candidate and how far it is
   (`nearest candidate chair_b at 46 % of the subject distance, needs <= 33`).

Waive with `story.json` `waivers` (`{key, kind: "DRESS", why}`; `key: "story"` for the foreground rule, the shot name for the others).

Measured on the four stories (shots with a foreground object, before: object within 0.9 units of the camera covering 3 % in 40 %;
after: the rule above, 30 %, inserts excluded): 19_dishwasher 0 of 16 / 0 of 12, 20_millends 6 of 14 / 3 of 7, 21_microwave 7 of 17 /
2 of 9 (22 %, below 30: its tele inserts and a bench in front of every camera were what passed before), 22_noon_cannon 9 of 18 / 8 of 14.
Rules 1 and 2 give no message on any of the four stories, before or after; only the foreground line differs.

## Honest gaps (REALISM_PLAN.md 3b.6, "a noun with no real asset blocks the story, so nothing silently falls back to a box")

- **office**: no printer, fax or landline-phone model (a payphone exists).
- **lab**: no coffee-maker / percolator model: `coffee_pot` stays the hand-built `CoffeePot` kit and `cam_obj` the `Cam` kit.
  `monitor_1`, `monitor_2` are now the catalog CRT `television_02`.
- **kitchen**: no fridge, no sink or tap model; `tub_1` (a plastic tub on the counter) is the washing-up bowl.
- **diner**: no grill / griddle, no neon sign model (`sign_1` is a hand-painted `Sign`), no jukebox.
- **street**: no uncovered car (`covered_car` is a tarp over a car), one facade family (`Building` kit of
  `modular_urban_apartments_facade`), the shop fronts are the hand-built `ShopFront` kit, no traffic light or road sign.
- **park**: no playground equipment, no deciduous trees, no chainlink fence model that fits (a Bx post-and-rail line). The trees and
  boulders are dry-country species: recipes are region-specific, replace them for a European or tropical park.
- **all interiors**: no door model (a `Bx` frame: `door_frame`, `door`, `door_knob`), no window model (a frame of four `Bx` bars with
  a sill around an emissive pane, plus the Practical `window_light` behind it).
- **nouns with no catalog model at all** (Poly Haven has none): egg, popcorn, candy, jar, fridge, sink, keyboard, typewriter, toaster,
  basin, fork, newspaper, telescope, dishwasher. Plate, cup / mug, bowl, tub / bucket, rack, monitor / television, laptop, microwave,
  clock, hammer, toolbox, basket, bottle, jug, fruit, pocket watch and magnifying glass are in the catalog now.

## Test output

```
== scaffold --check ==
office: PASS    lab: PASS    kitchen: PASS    diner: PASS    street: PASS    park: PASS
== lab plan build (18_coffee copy) ==
place_scaffold --check: PASS
lab --id "" == --place lab --no-prefix, no "" key: PASS
office --room 30,60,6 keeps the action strip: PASS
== plan_lint on the copy (failures outside this recipe's rules are expected; listed, not asserted) ==
PLACE SCAFFOLD TEST: PASS
```

The `plan_lint` failures on that copy come from `18_coffee`'s own story (hand-built `CoffeePot`, `Cam`, a "monitor" noun now covered
by the catalog, hook and turn), not from the recipe.
