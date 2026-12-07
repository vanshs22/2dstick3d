# The clean look: flat cut-out characters in crisp 3D sets (the Ricks Clips study)

Measured on 20 Ricks Clips story Shorts (1080x1920 masters), frame by frame (1 frame / 2 s, about 600 frames,
caption band excluded) with `scripts/look_metrics.py`, plus an eye study of full-size frames. Only the numbers and the
rules below are shipped; no frames. Learn the LOOK, the light and the rhythm. **Never copy their characters, faces,
designs, sets or props: make your own.**

This look replaces the template's default "painted toon" look for story Shorts. The default look (3D Character3D,
painted textures, ink on everything, a violet shadow ramp) measured **dull and soft** next to it.

## 1. The numbers (median; Ricks vs the template's old toon look vs the clean look)

| Metric (look_metrics.py) | Ricks Clips | Old toon look | Clean look (first test) | Target |
|---|---|---|---|---|
| Mean L* (brightness) | **51** | 59 | 60 | 48–56 |
| L* p5 (blacks) | **13** | 23 | 5 | 8–15 |
| L* std (contrast) | 20 | 19 | 24 | 19–25 |
| Chroma C* | **29** | 28 | 37 | 28–36 |
| Vivid pixels (C* > 40) | 24% | 16% | 47% | 20–40% |
| Saturation (HSV) | **0.46** | 0.39 | 0.50 | 0.44–0.52 |
| **Sharpness** (Laplacian variance) | **707** | **165** | 425 | ≥ 450 |
| Edge pixels | 3.4% | 3.2% | 1.6% | 2.5–4% (more set detail) |
| Ink pixels (L* < 12) | 4.1% | 2.4% | 8.2% | 4–8% |
| Highlights (L* > 93) | 2.0% | 0.7% | 12.5% (white heads) | ≤ 12% |
| **Warm share** of saturated pixels | **44%** | **92%** | 60% | 35–60% |
| Grain | 0.10 | 0.24 | 0.25 | ≤ 0.15 |
| Camera beats / min (analyze_pacing) | 55 (39–66) | 56 | 57 | 52–60 |
| Still frames / fast frames | 5.5% / 33% | — | — | ≤ 15% / ≤ 40% |
| Hard cuts per video | 0 (median) | 0 | 0 | ~0 |

The two biggest gaps were **sharpness (4×)** and **one-color warm washes (92% warm)**. Fix those first.

## 2. What the look is made of (eye study)

**Characters: flat 2D cut-outs standing in the 3D set**
- A big **pure-white round head** (about a quarter of the body height), with a **soft cool-gray gradient** toward the far lower
  edge. That gradient is what reads as "shiny" and round.
- A **very thick black outline**, about 3% of the head width, marker-like, on the head, body, hats and props held.
- **Bold, simple faces**: thick rounded brow bars, small dark eyes (often half-lidded), a thick pill or arc mouth,
  optional pink blush. The features shift a little toward the facing side, for a 3/4 read.
- **Stick limbs**: thin black lines, **dot hands**, small oval feet. Poses are read from the arm lines.
- A **flat costume body** (bean or pear shape) in one saturated color, with a few graphic details (apron, stripes, lapels,
  belt, badge). Smooth gradients and a **gloss highlight streak** on hats and shiny clothes.
- Characters are **unlit and crisp**: always the cleanest, brightest thing in the frame. They still **cast a shadow**.

**Sets: rich, clean, lit 3D**
- Real depth, a gradient sky, soft shadows, reflections on floors and metal, glowing practicals (lamps, screens, embers),
  light shafts. **No ink outlines on the set.** Only the characters carry ink.
- Clean surfaces with crisp structure lines (mortar, boards, tiles), **not painted noise**.
- **One bold palette per video, never a one-color wash**: deep blue night + warm accent, teal + pink, purple + gold, green
  + red. Cool against warm in every frame.
- Lots of **hero-prop close-ups with no character** (gold dust, a bill, a scratch card, a pot of oil): about a third of shots.
- **Cartoon effects over the 3D**: white cartoon smoke clouds with ink, anger puffs, sparkles, glow rings, light trails.

**Captions**: one word (sometimes 2–3), white, heavy rounded sans, dark outline, at about 70% height, medium size.

### Environments up close ("realistic and amazing surroundings")
From full-size frames of his mine, throne room, castle and a living room/kitchen. What makes his sets rich, beyond prop
count:
- **Sculpted relief, not flat boxes.** Rock walls bulge in big faceted slabs with thin dark crack lines and strata; the
  key light grazes them, so every wall has its own highlights and shadows. Brick and stone are individual blocks with
  depth, not a texture on a flat plane. Floors carry loose pebbles, rubble piles, planks with visible seams.
- **Light pools from practicals.** Underground he lights with a hanging lantern and a wall candle: warm pools on the
  walls, dark falloff into the corners, a soft glow haze around each flame, dust motes. Bright doorways/windows blow out
  warmly. The room is never evenly lit.
- **Real-scale small dressing at hand height:** a coffee pot on a stove, cups, salt shakers, stenciled crates
  ("CANDLES 40 LBS"), a log stump seat, a lantern on a hook, a wall calendar, framed pictures, a wall phone, plants, a
  lamp, a rug with a border and a speckle.
- **Three depth layers in nearly every frame:** a foreground prop near the lens, the character in the middle, and a deep
  background (a tunnel receding to a far lamp, a doorway into another colored room, a city behind a balcony).
- **Rich materials where it counts:** damask fabrics, gold trims, patterned carpets with borders, wallpaper patterns,
  checker tiles. One cool accent prop (a blue coffee pot) in a warm room keeps the palette from washing out.
- Skies are gradients with painted clouds; the far city sits in a light haze; the subject never does.

### Interior sets: what was added on a palace/court test Short, and what it measured
(look_metrics on 16 full-size stills of a castle terrace, a forge, a throne room and a court):
- **First pass edges 2.14% (target 2.5–4%).** The bare shots were close-ups against big flat panels (a throne back,
  a judge's bench, a round stone tower), not the wide shots. Wides were already 2.8–3.4%.
- **A patterned-fabric canvas texture fixes flat panels cheaply:** a damask (base color + gold diamonds + dots, 256 px,
  repeat 2–6) on throne backs, seat backs and table cloths, plus gold trim strips and carved vertical slats on wooden
  fronts. Close-ups went from 0.85–1.5% to 1.7–3.5% edges and read "palace".
- **Big plain masses need structure bands:** a stone tower got 3 stone rings, arrow slits, ivy clumps, two wall torches
  and a notice board; a far city needs lit windows and roof tiles.
- **A cosmati-style mosaic floor** (canvas texture: roundels, borders, triangle tesserae) made every court framing rich.
- Warm interiors: the "lamp" mood with a lilac hemi made a cream floor read pink. For a candle-lit hall set the hemi
  sky/ground warm (`#d0a880` / `#4a2a1e`) and keep the cool only in the windows; warm share stayed 54% overall.
- Final numbers: L* 49.6, p5 14.5, chroma 32.8, saturation 0.46, sharpness 513, warm 54%, edges 2.4% (still a bit
  under Ricks' 3.4%: keep pushing detail into close-ups).

### Outdoor environments
From full-size frames of his railroad canyon, a battlefield, a small town and a field. Outdoors he gets the
richness from:
- **The ground fills the lower 30-40% of the frame with high-frequency detail:** railway ballast of hundreds of
  individual pebbles, a meadow of thousands of thin grass blades, tufts at path edges. The lens is low (knee to waist), so
  this layer is always in shot. A flat textured ground plane never reads like this.
- **A deep painted backdrop:** striated canyon walls, distant mountains, patchwork fields, a river, a castle on a hill,
  all slightly hazed; the subject itself is never hazed.
- **A deep saturated blue sky full of bright puffy cumulus** (the template's default day sky reads pale and empty).
- **Big smoke plumes, birds, bunting, cranes, lamp posts and rails** as line detail between the layers.
How to build it (not in the starter; write it when a story needs it): every layer is ONE `InstancedMesh` with
per-instance color, placed by the deterministic `h1` hash from `src/rc/core/kit.tsx` (never `Math.random`): grass (cone
blades **radius 0.016 m**: 0.035 reads as green shark fins up close; 20-75k blades near the lens), pebbles, ferns, broad
leaves + flowers, trees (canopy blobs `IcosahedronGeometry(1, 2)` plus ~14 small **leaf clumps on each blob's surface**,
which turns lollipop trees into foliage), a far horizon ring of hills and a river. A whole outdoor town with ~100k
instances renders a half-size still in a few seconds. A day sky override that matched Ricks:
`sky: { top "#2560d8", mid "#4f94f0", bottom "#c4e0ff", clouds 0.85, cloudLit "#ffffff" }`.

## 3. How to get it with the template
1. `STYLE.clean = true;` (from `src/rc/mat/materials.ts`) at the top of your story component's body, before anything
   is drawn (see `src/story/StoryDemo.tsx`). This switches the sets to crisp line patterns (`cleanTexture`) and a light,
   cool, smooth shadow ramp. Use only colors and real props. (The `Demo*` compositions set it back to false.)
2. `<View mood={cleanMood("day")} blur={0} ...>` (`rc/flat/cleanLook.ts`) does several things:
   - Ink on the set is off.
   - The light rig is scaled (key ×0.55, hemi ×0.62), so colors stay rich instead of bleached.
   - The grade is neutral-cool: contrast 1.2, saturation 1.32, sharpen 1.0.
   - Bloom only on true glows (threshold 1.3), no grain.
   - `blur={0}`: depth of field is the main softener.
3. Characters: `<FlatChar position cam={cam.pos} facing look face pose />` (`rc/flat/FlatChar.tsx`). The parts:
   - `look`: head color, body color, a second color, details, shape, hair, hat, mustache, blush.
   - `face`: eyes, mouth, brows, look direction, sweat.
   - `pose`: arm angles, walk, bob, lean, tilt, squash.
   - Held props: `flatHandWorld()`. Head point: `flatHeadWorld()`.
   - Hats: toque, shako, bicorne, cap, beret, tophat.
   - The canvas is 1000x2000, so it stays sharp in close-ups, and it is cached by quantized state.
4. **Practical lights must be weak** near objects: a fire under a pot at full strength bleaches it white. `Flame` takes
   `glow` (use about 0.2 in the clean look).
5. **Pick a two-color scheme per set before building it**, for example cool walls (#5d8fa6) against warm wood (#b07a4a)
   and copper (#b8582a). Then measure: warm share 35–60%.
6. Add set detail: ≥ 12 props per framing, structure lines, hero-prop close-ups, so edge density reaches 2.5–4%.

## 4. QA: measure every look-dev pass
`python scripts/look_metrics.py out.json still1.png still2.png ...` (render stills at `--scale=1`: half-size stills read
falsely soft). Compare with the targets in section 1. Fix in this order: brightness and blown highlights (lights,
exposure), warm wash (palette), sharpness (blur 0, sharpen, character canvas size), then saturation.
