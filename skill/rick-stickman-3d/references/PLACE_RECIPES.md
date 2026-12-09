# Place recipes

REALISM_PLAN.md 3.4 and 3b.5: a recipe is "what a place must contain" as data, not code. Each recipe lives at
`kit/src/engine/kits/recipes/<place>.json` (fields: `place`, `kind`, `landmark`, `room` {w,d,h}, `min` {fg,mid,bg}, `objects`,
`gaps`) and `objects` is a plain array of world.json objects, built only from `assets/catalog.json` models and the existing
kit props (Bx, Pl, Scatter, Practical, Monitor, CoffeePot, Cam, Stove, Plate, Sign...). A recipe's own ids are plain
(`floor`, `desk_1`, `table`...): `tools/place_scaffold.mjs` adds the place prefix when it builds a world.json place from it.

## Using the scaffold

```
node tools/place_scaffold.mjs office --id lecturers_office --origin 12,40 --kit ../../../experimental/mromi_style/kit \
  --merge ../../../experimental/mromi_style/kit/src/videos/20_new/plan/world.json --check
```

This writes `places.lecturers_office` into that video's `world.json`: every recipe object id gets the `lecturers_office_`
prefix (`floor` -> `lecturers_office_floor`), the place's `origin` is set to `[12, 40]` (object positions stay the recipe's
own local coordinates: room centre at the back wall, `z` growing toward the open, camera-facing side), and `--check`
validates the result against `templates/plan/world.schema.json` and confirms every `model` is in the kit's catalog.

Pass `--id ""` to keep a recipe's ids exactly as written (no prefix) when a story already names them, as the `lab` recipe's
`coffee_pot`, `cam_obj`, `monitor_1`, `monitor_2`, `work_a`, `work_b`, `coffee_table`, `cam_stand` and `window` do for `18_coffee`.
Add `--room w,d,h` to stretch a recipe's shell (floor, back/left/right wall, ceiling) to a different footprint; furniture keeps
its own size and just moves with the shell (a widened room doesn't stretch the desk).

Without `--merge`, the scaffold prints `{"places": {"<id>": ...}}` to stdout, for pasting into a world.json by hand.

`tools/place_scaffold_test.sh` runs `--check` on all six recipes and rebuilds `18_coffee`'s plan with a scaffolded `lab` to
confirm the referenced ids still resolve (see "Test output" below).

## The layer rule

Every object may carry `layer: "fg" | "mid" | "bg"` (an optional field added to `world.schema.json` for this). It feeds the
DRESS gate (REALISM_PLAN.md 3.1/3.2): `fg` = within about 1.5 m of the camera path (a coffee pot, a desk at the open side of
the room), `bg` = the shell and anything far or purely structural (floor, walls, ceiling, a Practical light), `mid` is
everything else. The scaffold fills `mid` on any object a recipe left untagged. A recipe's `min` field states the minimum
count per layer it was built to guarantee; it is not itself enforced by `--check` (object-visibility counts need a rendered
frame, which is the DRESS gate's job, not this data tool's).

## The six recipes

| place | kind | objects | real catalog models | fg / mid / bg | landmark |
|---|---|---|---|---|---|
| office | small office interior | 27 | 13 | 4 / 18 / 5 | desk_1 |
| lab | university research lab interior | 34 | 15 | 5 / 22 / 7 | coffee_table |
| kitchen | home kitchen interior | 27 | 13 | 3 / 20 / 4 | table |
| diner | roadside diner interior | 27 | 12 | 5 / 17 / 5 | table_1 |
| street | downtown street exterior | 17 | 11 | 3 / 6 / 8 | lamp_1 |
| park | neighborhood park exterior | 23 | 11 | 3 / 8 / 12 | bench_1 |

Every interior has a floor, four walls minus the one facing the camera, a ceiling, a baseboard strip, a window with a
Practical light behind it, a door (a Bx frame: the catalog has no door model), wall dressing, 11-15 real catalog models in
place, and at least one visible ceiling lamp model plus a Practical for the actual light.

## Honest gaps (REALISM_PLAN.md 3b.6, "a noun with no real asset blocks the story, so nothing silently falls back to a box")

- **office**: no printer, fax or landline-phone model in the catalog.
- **lab**: no real monitor or coffee-maker/percolator model (the CRT and the Trojan Room pot stay the hand-built Monitor and
  CoffeePot kits); `vintage_video_camera` (the catalog's only "camera" noun) was left out on purpose, so `cam_obj` staying a
  hand-built `Cam` doesn't collide with the word "camera" already spoken in `18_coffee`'s audio.
- **kitchen**: no fridge model, no sink/tap model (the counter is a bare Bx worktop).
- **diner**: no grill/griddle model (the Stove kit stands in), no neon diner-sign model (Sign is a hand-painted board).
- **street**: no uncovered car model (`covered_car` is a tarp over a car shape), only two facade kits exist
  (`modular_urban_apartments_facade`, `modular_factory_facade`: no small shopfront variety), no traffic light or road-sign
  model.
- **park**: no swing set or any playground equipment (REALISM_PLAN.md 3b.8 already flags this), no car model that reads as
  parked at a park's edge rather than on a street, no chainlink-fence model (a hand-built Bx post-and-rail line stands in).
- **all interiors**: no door model anywhere in the catalog; every recipe's door is a Bx frame with a `why`.

## Test output

`tools/place_scaffold_test.sh` (`KIT=... WORK=... bash tools/place_scaffold_test.sh`):

```
== scaffold --check ==
office: PASS
lab: PASS
kitchen: PASS
diner: PASS
street: PASS
park: PASS
== lab plan build (18_coffee copy) ==
place_scaffold --check: PASS
== plan_lint on the copy (failures outside this recipe's rules are expected; listed, not asserted) ==
LINT FAIL primitive_noun world.json: noun 'camera' (object "cam_obj") is a hand-built kit Cam but the catalog has a real
model 'vintage_video_camera': use it, or waive with a reason
PLAN LINT: FAIL (1)
PLACE SCAFFOLD TEST: PASS
```

The one `plan_lint` failure is `primitive_noun`, not one of this recipe's own rules (schema/model/licence/scale/realness):
`18_coffee`'s own original `world.json` has the same `cam_obj` built as a hand-built `Cam` kit, so this is a pre-existing
tension in that story, not something the lab recipe introduced.
