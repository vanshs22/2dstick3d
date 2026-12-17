# Blender scene upgrade, round 2: planned, done, fixes

Test frames 1, 200, 330, 600 and 700 of 25_toaster, 360x640, CPU, 12-16 samples. Top row of each sheet is the kit (Remotion and three.js), bottom row is Blender, same spec and same character cards.
Before: `SIDE_BY_SIDE_kit_vs_blender_round0_before.jpg`. After: `SIDE_BY_SIDE_kit_vs_blender_round2.jpg`.

## Planned upgrades (from the first side by side)

| # | Gap seen against the kit | Planned upgrade |
|---|---|---|
| U1 | Ground, walls and floors were flat procedural noise | Use the kit's own Poly Haven PBR sets (diffuse, roughness, normal, AO), box-projected, tinted per spec |
| U2 | Sky was cream, no blue gradient | Sky dome with the kit's sunny_day colours, Nishita kept for light |
| U3 | Washed, grey colour (AgX, strong haze) | Filmic High Contrast, lower exposure, warmer sun, less haze |
| U4 | Lawn pale, dirt grey | Vivid procedural turf, extra saturation for lawn, dirt, deck |
| U5 | Kitchen wall bands wrong colour (dado grey) | Stronger tint on painted surfaces, dimmer neutral room fill |
| U6 | Sign boards blank | Put the text on the camera side of the board, scale to fit |
| U7 | Empty ground, no pebbles or grass | Rebuild the kit Scatter piece (merged meshes per colour) |
| U8 | Cards float, no contact shadow | Blob shadow under each person, keyed per frame |

## Done (all viewed on the after sheet)

- U1 done: kitchen brick, teal dado, planks and paving now read as real materials.
- U2 done: blue gradient sky behind the park.
- U3 done: less grey, kitchen no longer pink or red.
- U4 done: lawn green, dirt and deck brown-red. Lawn is flatter and slightly more neon than the kit's.
- U5 done: dado is teal like the kit, wall tones match.
- U6 done: signs show their text (small, not as large as the kit's).
- U7 done: pebbles and grass tufts appear. Fewer and bigger than the kit's.
- U8 done in code. The shadow is faint at this test size and I could not judge it by eye, so treat as unverified.
- The GPU box script now fetches the PBR sets (`fetch_pbr.py`) and sets `PBR=/w/pbr`. Not run on a box yet.

## Fixes still needed (seen on the same sheet)

1. Lawn and far trees: the kit has a darker, textured lawn with dense foliage; Blender is flat and light. Add a lawn albedo variation and denser, darker tree belt.
2. Paving: Blender is one large pale slab; the kit has small warm slabs with pebbles on it. Use a stone-tile layout at the right scale.
3. Kitchen: still warmer and brighter than the kit; the kit floor is darker plank. Lower the window light and key the room fill by shot.
4. Scatter density and size: closer to the kit's (more, smaller blades, grass clumps and ferns).
5. Foliage models (ferns, shrubs) are replaced by lollipop trees; the kit shows real leaves in the foreground.
6. Missing: captions, dissolves, Burst and Glint effects (embers, sparks, smoke, glints), motion blur.
7. Cards have no cast shadow, only the blob.
8. Grandma and woman cards have not been looked at closely in Blender.
9. Frame mapping kit frame f to Blender frame f+1 was judged by eye only.
10. Full-film GPU render is still not run.
