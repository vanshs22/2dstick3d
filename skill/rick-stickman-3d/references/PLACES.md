# Places: building ANY real-world scene (not only the references)

> Written for the old `stickworld/` engine. For a kit place use `PLACE_RECIPES.md` and `PLAN_FILES.md`; the ideas here are background only (`LEGACY_STICKWORLD.md`).

A story place is DATA, built by one generic builder: `stickworld/sets/place.js`. Never hand-code a new world from boxes.

```js
const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning', weather: 'clear', extra: [...items], remove: ['id'] });
// P.placed[id] = first copy, P.placed.all = every copy in order, P.room, P.sun
```

## 1. Start from an archetype (`sets/archetypes.js`)
An archetype is what a real place of that kind contains, at real scale. Current: `kitchen` (interior), `beach` (exterior
with sea). Add a new one when a story needs a new kind of place (office, shop, street, field, forest, desert, prison cell,
classroom, ship deck, station…). For each, list the furniture and objects a real one has: 8-15 items, 3-6 of them small
dressing (food, tools, papers, plants). Copy the structure of `kitchen` / `beach`.

| field | meaning |
|---|---|
| `kind` | `interior` (room: floor, 3 walls, ceiling; the front is open to the camera) or `exterior` (terrain + sky) |
| `room` | `w, d, h` (m), `floor {kind, base}`, `wall {kind, base}`, `wainscot` colour, `window {wall, x, w, h, sill}` |
| `ground`, `sea`, `flat` | exterior surface kind (`grass, sand, stone, planks…`), sea `{z, color}`, flat action area `[x, z, r]` |
| `items` | real objects, each placed by ONE rule (below) |

## 1b. Realism rule: a place is defined by its WORKING fittings, not by furniture
A kitchen with a table and a stove in an empty room is not a kitchen. Every archetype must list:
- (a) **structural fittings:** fitted counters with worktop and splashback, sink, wall cabinets, appliances set into the run;
- (b) **the working objects of the place:** pots on the stove, food on boards, utensils on a rail, kettle;
- (c) **life clutter:** plates, bread, a tea set, a clock, curtains;
- (d) **light that makes sense:** window daylight plus a ceiling lamp.

Procedural fittings live in `props3d.js` (`kitchenRun` with `gaps`/`sink`, `wallCabinets`, `fridge`, `curtains`,
`utensilRail`; add `shopCounter`, `officeDesk`, `bunkBed`… the same way when a story needs them). Real scans go ON them
with `on: '<prop>'` (+`dx, dz`). Surfaces use their working top (`userData.top`), so items stand on the worktop, not the
splashback.

## 2. Item placement rules (never guess coordinates for related objects)
| rule | use for | example |
|---|---|---|
| `at: [x, z]` | free-standing on the floor or terrain | `{ id: 'wooden_bucket_01', at: [1.4, 2.3] }` |
| `on: '<id>'` (+`dx, dz`) | on top of another object's top surface | `{ id: 'jug_01', on: 'small_wooden_table_01', dx: 0.25 }` |
| `beside: '<id>', side` | next to another object's real edge, turned to face it | chairs at a table, a stool at a counter |
| `against: 'back'|'left'|'right'` (+`at`) | backed against a wall | stove, shelves, bed |
| `wall: 'back', at: [x, y]` | hung on a wall | clock, picture, sign |
| `ceiling: [x, z]` | hanging from the ceiling | lamp, fan |
| `height` | force a real height when the scan is unusual | `{ id: 'island_tree_02', height: 6.5 }` |

## 3. Real objects: the model library (Poly Haven, 522 CC0 scans)
```
python3 tools/fetch_model.py search chair            # find ids (name, categories, tags)
python3 tools/fetch_model.py get dining_chair_02     # download into assets/cache/models (gitignored)
```
- **Scans are NOT reliably scaled.** `web/models.js` checks every model against `REAL_HEIGHT` (by keyword):
  - `MODEL SCALE`: out of range, rescaled to a real height.
  - `MODEL REJECT`: the correction is over 2x, so the scan is probably a different object (a 2.3 m throne listed as a
    "chair", a 32 m ship listed as a "pinnace"). Pick another model, or pass `height` if it really is that object.
  - `no real-size entry`: add the kind to `REAL_HEIGHT` before using it.
- A rescaled model keeps its proportions, so check the size printout. A coffee-table scan raised to dining height becomes
  a 2.5 m slab; choose a scan of the right object instead.
- Our own procedural props (`scenes/props3d.js`: buildings, cars, signs, coaster loop, trees, benches, lamps, fences…) can
  be placed the same way with `prop: '<builder>'`.

## 4. Time and weather (`TIMES` + `sky()` in place.js)
One preset sets sky gradient, sun direction/colour/intensity, ambient light, fog and the suggested exposure (`P.exp`), so
they always agree. Times: `dawn, morning, day, golden, sunset, night`. Weather: `clear, overcast, fog, rain, snow` (rain
and snow add particles). Interiors get the sun through their window plus a warm fill.

## 5. Camera: `autoCamera(cards, { shot, prefer, bounds, allowBack })`
Never hand-place the camera for a new place. autoCamera tries angles and heights around the characters and picks the
first view where:
- every face is inside the frame;
- no world geometry hides a face;
- nothing fills the frame within 1 m of the lens;
- the camera is not inside an object;
- faces are seen from the front or three-quarter (a back view costs points unless `allowBack`).

Interiors pass `bounds` (the room) and the lens widens up to 75° if needed. It prints `AUTOCAM … score`. A score of 10 or
more names what failed (`face 1 out of frame`, `face 0 hidden by dining_chair_02`). The fix is staging (move people
closer together, use another seat, split into two shots), never ignoring it.

## 6. Lessons from the first non-reference places (kitchen, beach)
0. Round 2 (the user's review): "there is no kitchen". The fix was fitted counters, sink, cabinets, fridge, curtains, and cooking
   things on the stove and worktop, with the cook stirring the actual pot (`reachWorld` + spoon) and the kid seated with
   `seat()`. Keywords for real sizes match whole words ('car' must not match 'carved').
1. Scale every scan (see §3): a chair, a table and a boat were all wrong out of the box.
2. Place related objects relationally (`beside`, `on`), or a rescaled table swallows its chairs.
3. Two characters far apart can't share a vertical wide from inside a room. Stage them within about 1.5 m, or cut between them.
4. A seated character seen through the chair back hides the face. Shoot from the front side of the seat.
5. A huge object close to the lens (palm canopy, ship) kills the sky. Keep big objects far, or frame them on purpose.
6. Every new place still passes the same gates: CARD ISSUES, SHOT ISSUES, AUTOCAM score, then eyes.

## 7. Round 3 lessons (the user's review: "no utensils, no slab, fridge is a white box, beach not real, sitting wrong")
Kitchen checklist (any interior where work happens):
- Fitted run with worktop ("slab"), tiled splashback, sink + tap, wall cabinets, the stove IN the run; a fridge with
  doors, handles, hinges and a vent (`props3d.fridge`), never a white box.
- Working objects where the work happens: pot on the FRONT burner (the stove's back panel hides the back ones),
  utensil rail, knife block, dish rack, hanging pans, jars, kettle; food and plates on the table.
- The window zone stays clear: a sink tap sits below the sill; `PLACE ISSUE … covers the window` means move or lower
  the part.

Beach / outdoor checklist:
- The sea is a huge plane to a TRUE horizon; the sky is a dome (not a screen gradient), so sky and water meet at eye
  level. Sea scenes get sea-air haze (fog 25-280 m, horizon colour): far water lightens into the sky with no hard line.
- Water has ripple normals; a low sun gets a visible disc and a glitter path on the water.
- The camera stands on the land side looking OUT to sea; the subject (shell, child) is a `mustSee`.
- Crouching to pick something up is a SQUAT (`pickup`: back fairly upright, hips sink, knees forward), not sitting on air.

Character vs real-scale world:
- The big head shortens the body: at 1.64 m a figure's shoulders are ~1.07 m, so a 0.9 m worktop sits at her chest.
  Scale an adult who works at a counter (`{ scale: 1.2 }`) until the worktop meets the waist; check by eye.
- A hand that reaches INTO an object (`reachWorld`) can go behind the object's front face (the card is flat). The engine
  slides such a card toward the lens and shrinks it by the same ratio (`REACH SLIDE` in the log): the picture is the
  same and the hand stays in front.
- A tool dipped into something (spoon in a pot) leans its handle back TOWARD the body (automatic in `placeObjects`).

## 8. Round 4 lessons ("the utensils don't even look like utensils")
- **Orientation rule.** Procedural props are built with their FRONT toward +z. On or against a wall they turn to face
  into the room (back π, left π/2, right −π/2; done by `placeItems` unless `rot` is given). Round 4 found the counter run
  facing the wall: the splashback stood at the front edge and hid the worktop and everything on it. Opts given in a
  prop's own x (gaps, sink) are mirrored by that turn.
- **Silhouette rule.** Every utensil must read as itself at a glance, from its outline alone. Build from real profiles
  (`scenes/kitchenware.js`): lathe for bowls/pans/crocks, tubes along curves for handles/hooks/whisk wires, extruded
  outlines for blades. Never a stick with a box on the end. Keep handles ≥ 1.2 cm thick so the ink draws them.
- **Logic of state.** An object in use is in its in-use state: the pot being stirred has its lid off and soup in it
  (`hide: ['lid'], fill: '#7a3414'`); pans hang flat by their handles; a knife lies beside the chopped food.
- **Prop readability gate (before any story frame).** Render close-ups of the set dressing IN the set
  (`node render.mjs props_kitchen 0..3`: stove, crock + rail, prep board, hanging pans) and name each object from the
  picture alone. Anything you can't name gets rebuilt. Make a `props_<place>.js` sheet for every new place.
