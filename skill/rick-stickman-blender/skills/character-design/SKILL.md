---
name: character-design
description: Cast a film: silhouette, one main colour, hat or hair, and clothes of the right era. Use before any staging.
---

# Character design

Characters are the kit's own drawn figures. Clothes come from era wardrobes, so a new period is a data file and not a new character.

Code: `studio/costume.py`, `tools/kit_cast.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Give each role an outfit from the era wardrobe and one colour no one else has.
2. Fix `seed`, `height` and hair in `body` so the person is identical in every shot.
3. For a new era copy the nearest `wardrobe/<era>.json`, change outfits, and add it to `castparts.ts`.
4. A person from another time gets `year` in the role.
5. Look at all of them side by side in one shot.

## Example

Input:

```
otis=role('inventor', 'otis', 1.04, 'black stovepipe hat, blue frock coat, red cravat, moustache')
```

Output: `film/<id>/cast.json` and `characters.json`.

## Known failures and the fix

- Two people share a hat and a coat: change the colour before the hat.
- `outfit not in era`: the wardrobe lists the valid names in the error.

## Quality standard

- Each person can be named from a thumbnail.
- A crowd has no twins.

## Test

```
python3 tests/test_cards.py
```
