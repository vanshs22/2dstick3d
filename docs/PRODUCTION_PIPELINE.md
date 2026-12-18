# Production pipeline (wrong_way / stalled crossing)

One film spec feeds two renderers. Blender is the canonical asset source; the Remotion + three.js kit renders the same GLBs.

```
story + narration ──► film/stalled_crossing/build_spec.py ──► shots.json, characters.json, props.json, locations.json, lighting.json,
                                                              render_config.json, animation.json, audio.json, subtitles.json
                                                                   │
        ┌──────────────────────────────────────────────────────────┴───────────────────────────┐
        ▼                                                                                      ▼
 Blender (skill/rick-stickman-blender)                                              Remotion kit (experimental/mromi_style/kit)
  tools/hero_assets.py, rail_assets.py   hero assets (car with interior, coaches, loco, crossing)   public/models/<id>/<id>.glb  (same assets)
  tools/export_hero.py  ──────── GLB + qa_check + clean re-import + assets/catalogue.json ───────►   src/videos/<id>/set.tsx, stage.ts, takes.ts
  tools/world_v2.py     world: terrain, vegetation, themes, depth, shot masks, grade
  tools/kit_cast.py     cast cards dumped from the kit (CastDump) and billboarded in Blender
  scenes/storyboard.py  one frame per shot (+ keyframes), gates, labelled output
  tools/layers.py       8-layer ladder per shot
  scenes/ref_side.py    REF | OURS metrics and sheet
```

## Phases and the command for each

1. **Spec.** `python3 film/stalled_crossing/build_spec.py` rewrites every JSON. Shots carry a `ref` (reference shot that sets the look), camera, character poses, state.
2. **Assets.** `python3 tools/export_hero.py --out <kit>/public/models` (bpy 4.2: `/tmp/bpyenv/bin/python`). Writes GLBs and the catalogue. Z-fight warnings from `qa_check` are listed, not hidden.
3. **Cast.** `tools/kit_cast.py list` → kit `CastDump` render → `tools/chardump_pack.py`. About 18 s. Re-run when a camera angle or seat changes.
4. **Storyboard.** `scenes/storyboard.py --film film/stalled_crossing --out <dir> --res 270x480 --samples 8` (about 11 min on 4 CPU cores for 24 shots plus 9 keyframes). `--only shot_004,shot_006` for single shots. `--theme` picks a `world_v2.THEMES` entry.
5. **Sheets.** `scenes/storyboard_meta.py` then `scenes/contact_sheet.py` write the labelled sheet and per-scene sheets.
6. **Layer QA.** `scenes/storyboard.py --ladder --only ...` then `scenes/layer_qa.py` (sheet + report).
7. **Reference QA.** `scenes/ref_side.py <frames> <refs> output/comparisons/reference_vs_ours.jpg --film ... --sb ... --human ...`.
8. **Renderer A/B.** Kit scene `src/videos/27_wrongway` (stills with `VIDEO=27_wrongway npx remotion still src/index.ts Preview <png> --frame=N`) against the Blender frames of the same three shots.
9. **Quality render.** Only after every selected shot passes: larger resolution, more samples. No full-film render and no GPU without approval.

## Rules that held in this round
- Interior cabin light sits low (car z 1.30), not under the headliner: a light 7 cm below the lining blew the ceiling to cream.
- Sun and sky are balanced by measurement (sun roughly 1:1 with sky before this round; now about 3:1 for warm_autumn).
- No debug geometry in the film: geography uses cones and a chevron path, not coloured slabs.
- Sign text comes from the story spec claim (Emergency Notification System sign: call the number, give the crossing ID). The phone number is a fictional 555 placeholder.
