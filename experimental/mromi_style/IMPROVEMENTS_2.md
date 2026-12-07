# What the Rick Clips skills say about our scenes, and what to change

Sources: `.claude/skills/rick-clips-shorts` (the Remotion starter, MIT) and `.claude/skills/ricks-clips-check` (the measuring checker).
Measured with `rick-clips-shorts/scripts/look_metrics.py` on our latest 08_scenes stills at scale 1 (540x960).
Caveat: that skill says half-size stills read falsely soft, so the sharpness numbers are low by some factor. Re-measure at `--scale=1` of a 1080-wide composition before trusting them.

| metric | street | kitchen | beach | Rick Clips target |
|---|---|---|---|---|
| mean L* | 30 | 50 | 64 | 48-56 |
| chroma C* | 21 | 21 | 29 | 28-36 |
| vivid pixels | 10 % | 7 % | 22 % | 20-40 % |
| warm share | 71 % | 98 % | 53 % | 35-60 % |
| edge pixels | 2.2 % | 1.3 % | 1.2 % | 2.5-4 % |
| grain | 0.56 | 0.37 | 0.29 | <= 0.15 |
| sharpness | 45 | 44 | 51 | >= 450 (half-size, unreliable) |

## The main finding: photo textures push the wrong way
- The skill says the look is clean, crisp 3D sets, saturated, no ink on the set, structure lines (mortar, boards) and not painted noise, and "textures must not read as dirt". Our photo maps add fine noise: grain 0.3-0.56 against 0.10 in the references.
- Our street is dark and desaturated (L* 30, chroma 21), and the kitchen is a one-colour warm wash (98 % warm). The skill names both as its two biggest early failures.
- So photo PBR is right for scale, relief and reflections, but it must be used for large surfaces only, with quiet detail strength, and the set needs a cool-against-warm palette.

## Changes, in order
1. **Palette gate.** Pick one two-colour scheme per scene (cool vs warm) and measure warm share 35-60 %. Kitchen: cool wall colour (teal or blue) against warm wood. Street: lift exposure (L* 30 to about 50).
2. **Detail strength.** Photo maps carry quiet detail: plaster 0.25, wood 0.22, structural (brick, stone, ground) 0.6-0.7. Our maps are at full strength everywhere. Blend the colour map toward its mean colour by 1 minus strength.
3. **Ink only on characters.** Our ink pass still draws lines on the set. The skill turns set ink off (`cleanMood`: key x0.55, hemi x0.62, contrast 1.2, saturation 1.32, sharpen 1.0, bloom threshold 1.3).
4. **Dense dressing.** At least 12 distinct props in view, three depth layers (foreground prop near the lens, character, deep backdrop), a foreground element within 1-2 m of the lens in half the shots. Our plates have 5-8.
5. **Instanced ground detail.** Outdoors the lower 30-40 % of frame is hundreds of pebbles or thousands of grass blades as `InstancedMesh` with per-instance colour (blade radius 0.016 m, positions from a seeded hash). Our ground is a flat textured plane.
6. **Sky.** Use its `SkyDome` (gradient plus painted cumulus, 8 cloud variants) or the HDRI, with a deep saturated blue: top `#2560d8`, mid `#4f94f0`, bottom `#c4e0ff`.
7. **Water.** The skill draws water as clean cartoon shapes with outlines, and has a `liquid.tsx` material for thick liquids. Our animated normal-map sea is the realistic option; check it against the reference once rendered.
8. **QA gates to add to our pipeline.** `look_metrics.py` on full-size stills, `cuts.py`, `activity.py`, `flicker.py`, `analyze_pacing.py`, and the 180-line review checklist (words versus picture, framing, captions, sound levels). Plus `ricks-clips-check` on every draft.
9. **Render features worth taking.** 4 sub-frame motion blur over a 180 degree shutter (averaged by `finish.py`), the shadow PCF patch, determinism rules (every frame a pure function of the frame number, seeded hash, no `Math.random`), `gpu_lock.py` for one render at a time.
10. **Words side.** Story script checker (`story_check.py`), beat sheet (hook, "You see,", mocker, escalation, everyday picture, visual payoff), word-anchored shot plan (`plan_src.py`), caption rules (1-2 words, 70 % height, 2 frames early). We have captions and word times but no script checker or word-anchored planner.

## Not taken
- The skill's characters (FlatChar) are its own design; we keep ours.
- Its look is for story Shorts. The long-form (16:9) rules (calm holds, no captions) do not apply to our Shorts.

## Camera and movement check on story30b.mp4 (rick-clips-shorts QA scripts)
| measure | story30b | their target |
|---|---|---|
| hard cuts | 11 | about 0 (113 of 154 joins are dissolves of about 6 frames) |
| cuts per second | 0.33 | transitions 0.2-0.3 |
| place changes per second | 0.47 | at most 0.2 |
| median hold | 1.63 s | at least 2 s |
| first 6 s | 3 events | at most 3 |
| busy (activity.py) | 4.58 | at least 7.5 |
| action mean | 11.81 | at least 10.5 |
| still frames / fast frames | 2.7 % / 35 % | at most 15 % / at most 40 % |
| flicker spikes (flicker.py) | 22, worst at 23.7 s, 14.8 s, 14.3 s | none |
Fixes: replace hard cuts with 6-frame dissolves or glides, hold shots to 2 s or more, fewer place changes, more things moving in each shot (extras, props, effects), and look at frames 711, 443 and 428 for the flicker.

## Before and after (scenes plate): `before_after_scenes.jpg`
Measured with look_metrics at 540x960: edges street 2.2 to 2.9 %, brightness street L* 30 to 37, vivid pixels 10 to 15 %, grain 0.56 to 0.44. Not yet fixed: kitchen warm share 94 %, pebbles too large and sparse, rug too loud.
