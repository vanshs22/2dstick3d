# Forma harbour test: old vs new, same cameras, same grade

Setup: `scenes/harbour_common.js` builds the same night wharf (sky, sea, lights, guard actor, fixed grade `LOOK.fixed`) for both variants; `filmH_harbour_old` uses the existing scanned/procedural props, `filmH_harbour_new` swaps in Forma assets (pier, ship, 3 buildings, lamp, 6 crates, 3 barrels, ropes, piling). 8 cameras, HQ 720x1280 through `render.mjs` (headless Chromium, three.js). Sheet: `out/h_ab3.jpg` (old top, new bottom).

## Read from the rendered frames
- Better (new): deck (staggered nailed planks, visible nails and kerbs), crates (slats, braces, battens), barrels (staves, hoops), brick/plaster buildings with lit windows, rope on the quay.
- Worse (new): the ship. Hull is a smooth two-tone slab with faint strakes; the scanned ship has far richer planking and detail. Camera 0030/0040/0070 show it. Recommendation: scanned ship + Forma everything else.
- Cameras with the guard (0000, 0050) read better with Forma dressing around them.

## Numbers (FAST stats probe, frame 30)
| | old | new |
|-|-|-|
| triangles | 191,596 | 102,500 |
| meshes | 244 | 91 |
| textures | 19 | 13 |
| JS heap | 24.8 MB | 42.6 MB |
| FAST frame time | ~2.5 s | ~1.6 s |
Generation (Forma, no GPU, no Blender): 0.1-0.5 s per asset LOD; ship LOD0 2.5 s; pier LOD0 11.8 s. 34 asset manifests, 5.4 MB of GLB. LOD auto-switch adds 18 LOD objects. Heap is higher because new geometry is non-indexed (per-triangle box UVs) and procedural textures are generated per role.
Caveat: single machine, SwiftShader (CPU) rendering; times are indicative.

## Bug found and fixed
HQ frame 50 had a black rectangle. Cause: bump map on barrel meshes with sliver triangles gave NaN, which the bloom pass spread into a tile. Fix in `web/formaAssets.js` (per-triangle box UVs, bump dropped on sliver meshes). Verified on all 8 cameras.

## Not done / unchecked
Scenes D, E, F still use the old props (E has an opt-in `forma:` item path via `sets/place.js`, tested only for fallback and no-crash). No full-video re-render. Ship hull not improved. Heap and tri counts are from one frame.
