---
name: character-animation
description: Pose and animate people so they prepare, act, touch and settle. Use for every shot with a person.
---

# Character animation

Each action has four phases: anticipation, main, contact, follow. Hands go to world points and the contact is measured.

Code: `tools/actions.py`, `tools/contacts.py`, `tools/props_held.py`, `tools/kit_cast.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Pick the action in `actions.ACTIONS` and the phase the storyboard frame should show.
2. Give a `target` world point for anything touched. The action refuses to run without one.
3. Held things come from `props_held`; the grip sits on the hand card.
4. Dump the poses again after any camera or staging change: `studio.py cast`.
5. Read `CONTACT_FAIL` lines. Move the person or the object, never the camera, to fix one.

## Example

Input:

```
actions.pose('operate', 'contact', target=[1.2, 8.0, 1.05])
```

Output: pose fields for the shot and four keys in `animation.json`.

## Known failures and the fix

- Hand short of the target: reach is 0.43 times the person's size, so step closer.
- `CAST_FALLBACK`: the pose was not dumped, run the cast step again.
- A front crouch hides the feet under the floor: use a landing pose with open hands.

## Quality standard

- Grip gap at most 0.05 m, feet within 0.06 m of the floor.
- No action without anticipation.

## Test

```
python3 tests/test_craft_env.py
```
