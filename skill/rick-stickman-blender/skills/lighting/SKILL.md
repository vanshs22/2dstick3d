---
name: lighting
description: Light a scene with one clear key, cool shadows and a painted sky, by place and time of day. Use for every location.
---

# Lighting

Rigs are named after place and hour. The look comes from light first and grading last.

Code: `tools/lighting_rigs.py`, `studio/craft.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Pick the rig in `lighting_rigs.RIGS`. A builder that owns its sun sets `env_sun`.
2. Change one shot with craft terms (`low_key`, `muted_memory`, `practical_haze`), not the whole place.
3. Check that faces read and that the bright end of the frame sits between 34 and 96.
4. Do not rescue a bad scene with grading.

## Example

Input:

```
craft=['low_key']  or  light='hall_daylight'
```

Output: the rig scaled for that shot only.

## Known failures and the fix

- White room: practical lamps and rig add up, lower `key_scale`.
- Flat exterior: the sun is behind the camera, move it 50 to 60 degrees to the side.

## Quality standard

- One main direction of light.
- Dark chapters keep one bright local source.

## Test

```
python3 studio/style_rules.py ../../film/otis_1854
```
