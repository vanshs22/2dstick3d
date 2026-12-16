# Notes from two more reference kits (Dec 2026)

Read: WinkLore/cartoon-shorts-kit (Remotion + three.js, 2D card characters in a painted 3D world) and the Sen Yapardin Blender shorts zip (scene.js, a fast browser draw or a path-traced Blender light pass).

## Already the same as ours
Flat cards in a 3D world, ink outlines, word-by-word captions, beds under -14 LUFS, deterministic frames, checkers that print PASS/FAIL.

## Taken
- Mood table idea (sun height, power, colour, sky strength, haze, exposure per time of day): kept as the way to describe a Blender scene's light. Our toaster scene is "sunny day".
- AgX with a named look, view exposure per mood: we already use AgX Punchy.
- One finishing pass after the render (grade, light drift, unsharp) instead of tuning inside the renderer: `kit/tools/render.sh` now ends with it (FINISH=0 skips it).
- Their flaw_scan (flicker and pops): needs a render WITHOUT captions; on a captioned render 168 events were all in the caption band, so it was not used.

## Not taken
- Volumetric haze cube for sun beams: Cycles volumes cost too much on 3060 boxes at 40 samples. We keep the compositor mist.
- Browser-ink plus Blender light handoff: our Blender clip draws its own ink shell.

## Open faults on the Blender clip (needs a re-render)
- Green hue share 55 % against the references' 0-23 %: lime trees and grass. Desaturate and shift the foliage towards olive and the tree crowns towards teal before the next round.
- Character look still varies a little between shots because the hat and glasses read differently at each lens.
