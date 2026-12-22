---
name: cinematography
description: Choose framing, angle, move, lens and cut from the craft library, each with a reason. Use when writing a shot list.
---

# Cinematography

`studio/craft.py` turns the words a director uses into camera numbers. It also stops overuse.

Code: `studio/craft.py`, `tools/camera_grammar.py`, `studio/shot_director.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. For each line write what the viewer must understand, notice and see change.
2. Search by intention: `craft.py find "make him look small"`.
3. Put the terms in `craft=[...]` on the shot. One camera move per shot.
4. Start each shot on a spoken word with `at=`.
5. Reuse the same camera to compare two states.
6. Run the build. It refuses monotone sizes, too many special moves and two pushes in a row.

## Example

Input:

```
dict(at='hoist', shot='LOW', craft=['dutch_angle', 'muted_memory'], cam=dict(loc=..., target=..., lens=20), event='the rope parts')
```

Output: a compiled camera with start and end in `shots.json`.

## Known failures and the fix

- Two people crop in portrait: 2.8 m apart needs about 22 mm at 7 m.
- A deck hides the crowd below: move the camera to the side of the platform.

## Quality standard

- Median shot 1.2 to 2.2 s.
- At least six shot sizes in 30 seconds.
- Every move ends on something new.

## Test

```
python3 tests/test_craft_env.py
```
