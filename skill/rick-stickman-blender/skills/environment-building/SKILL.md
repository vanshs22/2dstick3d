---
name: environment-building
description: Build a place with near, action, middle and far layers from a named, configurable builder. Use for every location.
---

# Environment building

Builders cover streets, stations, factories, halls, rooms, forests, mountains, beaches and farms. `layout(kind)` gives stage marks and bounds without Blender.

Code: `tools/env_builders.py`, `tools/env_assets.py`, `tools/scene_templates.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Pick the kind with `env_builders.ENVS`; read `layout(kind)` for the stage, marks and bounds.
2. Change it with `opts` (size, dressing, colours). Write a new builder only for a new type of place.
3. Rooms: about 4 to 5.6 m wide, because a portrait frame sees only 3.5 m at 6 m.
4. Close every direction a camera may look. Look back toward the entrance too.
5. Render one high wide and one eye-level view and look at both.

## Example

Input:

```
template='env', env=dict(kind='exhibition_hall')
```

Output: a built scene with its own key light, sky and dressing.

## Known failures and the fix

- Empty shelves read as placeholders: use `bookcase`.
- A path coloured by terrain faces has stairs: use `ribbon`.
- Dimming meant for rooms also dimmed the sun: `key_scale` belongs to the layout.

## Quality standard

- Four depth layers, ground with texture, no visible edge of the world.
- Something in front of the action and something behind it.

## Test

```
python3 tests/test_craft_env.py
```
