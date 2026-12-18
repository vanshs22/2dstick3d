# Blender build guide: set first, then colour, light, depth, grade

This is the order every Blender scene in this repo is built in. Each stage is a function in
`skill/rick-stickman-blender/tools/world_v2.py`. `build(sc, stage=N)` stops after stage N, so every stage gets its own check
render. Check each stage before starting the next one. A stage that looks wrong cannot be rescued by a later one: grading
does not fix a sparse set.

```
python3 skill/rick-stickman-blender/scenes/world_stages.py --out /tmp/stages --stages 1,2,3,4,5 --res 360x640 --samples 16
```

This renders `stage<N>_{wide,mid,low}.png`, about 10 s build and 7–15 s per frame on 4 CPU cores. The three cameras are
storyboard shots 001 (aerial), 016 (along the line) and 008 (long lens).

![stages 1-5, three cameras](blender_build_guide/stages.jpg)

Columns are stages 1 to 5. Rows are the wide, mid and low cameras.

The cast is not part of the world. It is the kit's own characters, added after stage 5. See
[Characters](#characters-the-kits-cast-not-blender-sticks).

---

## Stage 1: model the set (geometry only)

The stage-1 render uses a clay override (`view_layer.material_override`), so you judge shape and density only.

| Piece | Function | How it is made |
|---|---|---|
| Ground | `height(x, y)`, `terrain()` | An analytic height function: a flat valley floor along the track, a flat road corridor, hills rising from \|y\| 26 m, and the valley closing past both ends of the line (the track runs on through a cutting). Analytic, so actors and props sit on `height(x, y)` without ray casts. A 300×300 grid over 520 m. |
| Scatter maps | vertex groups `forest`, `grass`, `bush`, `flower` | Weights 0..1 per vertex. There is no forest within 27 m of the line, plus 14 random clearings. Grass fades out by 80 m and is never on the road or track. Bushes only grow at the forest edge, never in front of the cameras. |
| Trees | `_tree_mesh(kind)` | One object per tree, built in four kinds: broad (oak crown of 20 lumpy clumps), tall (poplar), birch, and conifer (6 stacked cones). Trunk and branches are tapered cylinders. Each clump is an icosphere with low-frequency lumps (`_noisy_blob`). There are 10 prototypes. |
| Grass | `_clump_mesh` | A tuft of 10–18 curved, tapered blades with 4 segments each, fanning from one root. There are 5 prototypes. |
| Flowers | `_flower_mesh` | A stem plus a disc, in red, white and yellow. |
| Scatter | `_gn_scatter`, `scatter()` | Geometry Nodes: Distribute Points on Faces (Poisson, *Density Factor* = the vertex group) → Instance on Points (random pick, yaw, scale) → Join. There is one modifier per layer on the terrain. |
| Far land | `hills_far()` | Ridges on both sides of the valley and across both ends. |

The rule that fixed "everything looks cheap": **instance, don't copy.** v1 made every tree a set of real objects, so it stopped at
90 trees and a few thousand grass triangles. v2 instances everything: thousands of trees, tens of thousands of tufts, and a still
render takes about the same time. The densities are in `scatter()`:

```python
('gn_forest', 'lib_trees',   'forest', 0.030 /m², min 3.6 m, scale 0.75-1.45)
('gn_bush',   'lib_bushes',  'bush',   0.10,      min 1.6 m)
('gn_grass',  'lib_grass',   'grass',  14.0,      min 0.12 m, scale 0.6-1.1)
('gn_flower', 'lib_flowers', 'flower', 1.2,       min 0.3 m)
```

Bmesh gotcha: a Python list or set of `BMVert` wrappers is not a stable way to remember which verts belong to which part,
because membership tests fail after later bmesh ops. Use `v.tag = True` when you create foliage verts, then assign the
material by `all(v.tag for v in f.verts)`.

The prototypes live in hidden-by-distance collections (`lib_*`, 1 km below ground). *Reset Children* puts each one back at
its instance point.

## Stage 2: colour and materials

Stage 2 renders under a flat grey world, so you judge the albedo alone.

| Material | Function | What varies |
|---|---|---|
| Ground | `ground_material(P)` | Two noise scales pick from four grass tones plus a dry tone, held to patches by ×0.62. Wheat fields (a large noise mask beyond \|y\| 30 m, wave stripes inside) are mixed in, then dirt shoulders 2.8–5.2 m from the track and 3.8–5.4 m from the road, broken by noise. There is also a bump. |
| Leaves | `leaf_material(P)` | **Object Info › Random** is one value per instance, so each tree takes its own colour from the 7-stop autumn ramp. Object-space noise adds variation within the crown. The crown darkens toward the bottom (Generated Z, ×0.72..1). 22 % of the shader is translucent, so backlit crowns glow. There is also a bump. |
| Conifer | `leaf_material(P, conifer=True)` | Two dark greens. Their job is to break up the warm canopy, as in the references. |
| Grass blades | `blade_material(P)` | A gradient from the dark base to a bright tip (Generated Z). Each tuft is tinted from fresh green to straw by Object Info Random. 25 % translucent. |
| Ridges | in `hills_far()` | A Voronoi speckle that reads as tree crowns at distance, plus a bump. The colour runs near→far from green-grey to blue. |

The palettes are in `PALETTE['autumn' | 'summer']`. Change the colour there, never inside a function.

## Stage 3: light and shadow

`light(sc, P)` sets up a Nishita sky as fill (strength 0.7) and a separate Sun lamp for shadows, with a low warm sun:

- elevation 24°, azimuth −120°
- colour `#ffcf8a`, strength 4.6
- angle 1.5°, for a crisp cartoon shadow edge

Low sun means long shadows and warm rim light on the crowns, which is the golden look of the references.

`clouds()` builds painted cumulus. Each cloud is a cluster of lumpy blobs with a flat base, 800–1500 m out. They are
emissive-white so they never go grey.

From this stage on the view transform is **AgX**, because Standard clips the sky and hides what the light does.

## Stage 4: depth

- **Aerial perspective.** The mist pass (start 25 m, depth 320 m, quadratic) is mixed toward the cool haze colour `#cfd6e6`
  at up to 50 % in the compositor. The sky is masked out (`Depth < 5000`), so it keeps its blue. Far ridges also carry the
  blue in their own colour.
- **Depth of field, per shot:** `depth(cam, focus_point_or_object, fstop)`. Use f/8–16 for wide and EWS shots, f/4–5.6 for
  MS, and f/2–2.8 for CU.
  - Bug that cost a render: compute the focus distance from `cam.location`, not `cam.matrix_world`. The world matrix is stale
    until the depsgraph updates, which gives focus 0 and a fully blurred grey frame.
- **Layering.** Every frame should have something near (grass, a post), the subject in the middle, and the forest and hills
  far. The scatter maps keep the near layer out of the cameras' way.

## Stage 5: effects and grade

`grade(sc, P)` sets AgX with the **Punchy** look at exposure +0.45, then builds this compositor chain:

1. mist haze
2. Fog Glow bloom (threshold 0.9)
3. Lift/Gamma/Gain warm (gain 1.03, 1.02, 0.97; lift a touch blue)
4. Saturation ×1.38
5. soft vignette (ellipse mask, blurred, multiplied at 55 %)

Grading too warm turns the grass olive and the picture dull. Keep the gain near neutral and get the warmth from the sun
and the leaves.

---

## Characters: the kit's cast, not Blender sticks

The cast comes from the Remotion/three.js kit (`skill/rick-stickman-3d`, `experimental/mromi_style/kit`): the same painted
cards, wardrobe and faces. Steps 1 and 3 run in `skill/rick-stickman-blender`; step 2 runs in the kit.

1. Build the cast list: `python3 tools/kit_cast.py list <film>/shots.json film_spec/wrong_way_cast`. This writes one pose
   per (person, act, expression, view, screen direction) the shots need, as `cast.json` + `index.json`.
2. In the kit:
   `VIDEO=25_toaster npx remotion render src/index.ts CastDump out.mp4 --frames=0-<N-1> --props=<dir>/cast.json --log=verbose --concurrency=1 > dump.log`.
   - `CastDump` (src/engine/check/CastDump.tsx) draws one pose per frame.
   - `CharDump` logs every card's texture and world matrix.
   - Use `--concurrency=1`: two tabs interleave the console and cut long texture lines.
3. `python3 tools/chardump_pack.py film_spec/wrong_way_cast dump.log` writes the PNG parts plus `cards.json.gz`. Cards are
   keyed by mesh + part, because the kit reuses a mesh with a different texture between frames.
4. `scenes/storyboard.py` calls `kit_cast.Cast.place(cid, actor, pos, yaw, cam)` per shot:
   - The pose's cards go under a root at the actor's feet (seated: seat top − 0.45 m).
   - The root is turned so local −Y faces the camera (`atan2(dx, −dy)`). The kit's cards always face the camera; the
     *view* (front, side or back) carries the body's real facing.

The cast as defined in `kit_cast.CAST`:

| Person | Kit id | Era | Outfit | Body |
|---|---|---|---|---|
| Dad | `man` | today | blazer | height 1.05 |
| Maya | `youngwoman` | today | sundress | height 0.8, ponytail |
| Driver | `cop` | — | — | navy uniform, cap, moustache: the reference's guard |

Scale is 1.25 (kit metres to set metres).

## Matching the references

`scenes/ref_side.py <ours_dir> /tmp/refs3/out <out.jpg>` puts each storyboard frame next to the reference shot it must
match (the pairs are in `PAIRS`). It also prints five numbers per frame: saturation, value, warm share, detail and sky share.
A number more than 15 % off is shown in red.

Before v2 (shot 001 against car/001, for example): our saturation 0.26 vs 0.43, warm share 0.03 vs 0.34, detail 0.34
vs 0.61. The "cheap" look in numbers is washed out, cold and empty.

## Check list per stage

| Stage | Pass when |
|---|---|
| 1 | No bare ground or empty sky band behind any storyboard camera. Forest reaches the horizon. Nothing stands in front of the lens. |
| 2 | Under flat grey light: at least five distinct leaf colours, grass not one flat green, dirt and ballast visible along the line. |
| 3 | Shadows have a direction and an edge. Crowns are lit on one side. The sky is not clipped. |
| 4 | Far ridges are bluer and lighter than near ones. The subject is in focus at the shot's f-stop. |
| 5 | `ref_side.py` numbers are within ~15 % of the paired reference. By eye: saturated, warm and dense. |

## The eight-layer ladder (tools/layers.py)

Build and judge a scene one layer at a time: Blockout (clay, flat world), Model (details, vegetation), Color (flat albedo), Texture (procedural), Sky, Sun, Air (haze), Grade (compositor). Run `storyboard.py --ladder --only shot_005` and read the strip left to right. If a layer looks wrong, fix that layer, not the one after it. Themes (`world_v2.THEMES`), shot masks and card grading sit in the Sky to Grade layers. Credit: layer idea from InvincibleXray/blender-3d-asset (MIT).
