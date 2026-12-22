# The layer stack (collections in the .blend: SKY, TERRAIN, FLORA, SET, CHARACTER, FX, CAMERA)
| Layer | What it is | Why (the reference look) |
|---|---|---|
| Sky | Nishita sky texture for ambient light and sky colour (sun disc off) | day sky that goes pale at the horizon, one soft key from the sun |
| Sun | Sun lamp, 1.2 degree angle (soft shadow edge), warm #fff1d6, from the camera side and above (el 36) | one clear light direction, readable shadows under props and feet |
| Air | Mist pass (start 5 m, depth 90 m, quadratic) mixed with a pale blue in the compositor; fog glow on bright values | distance goes light and blue: hills, far trees; foreground stays saturated |
| Depth | real DOF: f/8 wide shots (almost sharp), f/2.8 on macro inserts, focus keyed per shot | the references keep deep focus except on close inserts |
| Terrain | tiled plaza (brick node, object coordinates), dirt patches (noise + bump), turf, three hills with colour steps | the same place recipe as the kit's garden |
| Flora + wind | 16 + 6 lollipop trees swaying (noise-like sums of sines, keyed), geometry-nodes grass (200k blades, each tilted by a travelling 4D noise field, random spin and size), foreground plants | wind is the same field everywhere, so the scene moves as one |
| Air specks | 320 emissive pollen specks drifting on a wind force field | depth cue in sunlight, life in the air |
| Set | kit glTF props (table, toasters, parts, furnace with an emissive top + orange point light, pit, shovel, planter, crate), text signs | the story's nouns, framed as in the plan |
| Character | head bean + hat + glasses + face marks that swap on single frames, narrow body, noodle limbs with analytic IK, mitten hands, ink outline shell; every transform keyed each frame; restless idle on mismatched periods (seen in the reference; ours stays calm, because jitter read as shaking) | the stickman card, but a real 3D body that receives and casts shadow |
| Camera | one camera per shot bound to timeline markers (hard cuts), eased keys A -> B, focus distance keyed | the plan's shot list: size, side, focal, move |
| Grade | AgX Punchy, lift cool / gain warm, saturation 1.14 | the references' saturation band 0.31-0.57 |
