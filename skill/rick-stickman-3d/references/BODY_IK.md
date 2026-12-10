# Two-hand IK (`reach2`), grips and seats from the catalog probe, sit poses

Paths: `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`. Code: `K/src/engine/chars/rig.tsx` (`applyReach`, `applyReach2`, `assignGrips`, `SIT_ACTS`), `K/src/engine/plan/plan.ts` (`probeOf`, `seatM`, `carry2`), `K/src/engine/check/check_body.ts` (SEAT, CONTACT). Test: `bash K/tools/bodytest.sh`.

## The catalog probe

`K/tools/model_probe.py --fill` writes `probe` into `K/assets/catalog.json` (the file stays valid for `fetch_assets.py`; extra fields are ignored). Lengths are metres in the model's local space, as `<Mdl>` places it: x and z centred, bottom at y = 0, scaled to the entry's `h_m`.

- `top_y`: the model's height.
- `seat_y` (chairs, stools, benches, sofas): the seat top, found by downward rays at the centre. Models: GreenChair_01, Rockingchair_01, SchoolChair_01, WoodenChair_01, painted_wooden_chair_01, metal_stool_01, wooden_stool_01, painted_wooden_bench, modular_street_seating, sofa_02.
- `grip` (holdable props): two hand points `[[x,y,z],[x,y,z]]`, the two ends of the object's long horizontal axis at hand height (kettle, pan, cameras, radios, bowl, plate, binder, books, crates, basket). `tea_set_01` and `brass_goblets` are sets of several cups, so they have no grip.
- The engine scales a probe by `placed height / h_m` (`o.h`, else `PH_H`), then by `RS` for kit units.

Check a probe by eye: `python3 K/tools/model_probe.py K/public/models <name> <h_m>`. A bench's seat is not its bounds (see KIT_DIRECTING_AND_BODY.md).

## Seats

A seat object needs no `seat` field when its model has `probe.seat_y`: `seatM(o)` = the plan's `seat` if given, else `seat_y` scaled to the placed size. The SEAT gate and `sit.y` use it. `plan_lint` rule `seat` (0.40 to 0.50 m) applies to the scaled probe value too.

Four acts sit on a seat; the legs and hips are the same for all (hips at seat top + 0.04 `SEAT_CUSHION`, feet on the floor), the act shapes the upper body. All are drawn in profile, facing the way the seat faces (`ry`; a seat turned toward the camera fails SEAT):

| act | upper body |
|---|---|
| `sit_chair` | upright, hands on the thighs |
| `sit_desk` | torso leans 0.16 rad toward the desk, both forearms on its top (0.30 m above the seat), head down. Thighs point the way the chair faces, so put the desk there |
| `sit_lean_back` | torso 0.22 rad back, head tipped back, one hand on the belly, the other arm hanging back over the chair |
| `sit_side` | upright, sitting sideways to the chair: one arm over the backrest, the other hand on the knee, head turned back |

Changing from one sit act to another keeps the person seated (the sit-down runs once per run of sit acts). `sit_side` is a profile pose: the rig has no mixed front-torso, side-legs card.

## `reach2`: both hands on one object

In `acting.json` a contact `{"hand": "both", "object": <id>, "from", "to"}` on a model with `probe.grip`:

1. The hands arrive over 0.25 s from `from`; the object rises from where it stands to the carrier's chest (`HOLD_Y` 0.55, grip midpoint in front of the body) over the next 0.5 s, turned so its grip axis lies across the body.
2. It is held until `to`, then goes back where it stood (a carrier who did not move) or onto the floor in front of the carrier, over 0.5 s; the hands let go over 0.25 s after that.
3. The object is placed from the same function that gives the hand targets (`carry2`), so it follows the hands exactly. `HELD(f)[id]` has a 4th value, the yaw.

Each frame `PersonP.reach2 = {pA, pB, k}` holds the two world grip points. `assignGrips` gives the point further right on screen to the right hand. Each hand then runs the single-hand solver: the hand centre lands on the point (the wrist is solved so the hand, 0.035 along the forearm, ends there), the elbow interior angle stays at least `ELBOW_MIN` = 35 degrees (the legacy zig-zag limit), and the elbow stays outward unless the other solution is 10 cm lower.

Limits:
- Grips below `REACH_LOW` = 0.4 kit units (an object on the floor) are out of reach for a standing person; that contact stays a plain carry (`carry` pose, object on the hands' centre, CARRY gate). A crouch is not built.
- An object without `probe.grip` (kit-built props, sapling, flowers, pocket watch) is a plain carry too.
- The 2D arm has two elbow solutions. When a target slides across the shoulder line in a moving oblique shot (the object at rest is behind the person, so an oblique camera shifts it sideways), the elbow can jump to the other side for a few frames. Stage the lift so the object stands in line with the camera, or cut.

## Gates

CONTACT (hard): every frame where `reach2.k` = 1, both hands must be within 4 cm of their grips, measured on the card plane (the projection the solver uses). `CONTACTS` in `solids.ts` accepts `{f, who, hand: 'L'|'R'|'both', p, p2?}`; `both` checks both hands, each grip to the hand `assignGrips` gives it. The CARRY gate skips a `reach2` object (the CONTACT check covers it).

SEAT (hard): unchanged: hips on the seat top (3 cm), feet on the floor, seated people in profile.

## Test

`bash K/tools/bodytest.sh` runs `K/src/engine/check/fixtures/body/bodytest.ts` on the `_bodytest` video (`K/src/videos/_bodytest/plan`: a kettle lift, three sitters at desks, a floor crate): probe scaling, `carry2`, hands within 1.5 cm of the grips on every hold frame, elbows at least 35 degrees, hips on the seat, thigh and lean per pose, and a gate fixture where a left (then right) grip 15 cm off fails CONTACT naming that hand.
