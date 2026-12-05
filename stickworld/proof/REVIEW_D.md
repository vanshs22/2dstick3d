# Review: film D (stealth) - first scene on clips + semantic planner + film_lib

Narration only; shots, acting, walks, cuts come from `parseEvents -> planMicro -> resolveShots -> tracksFromPlan -> driveCast` (scenes/film_lib.js). The scene file only supplies the world (cast, crates, box, paths, cover heights).

## What improved (verified in rendered frames, proof/filmD_*.jpg)
- Hide is physical: from f210 to f270 both boys drop behind the 3-crate stack, only the hat tops show over the cover (hide_strip). Nervous boy (orange) vs confident boy (blue) get different amplitude/timing from profiles.
- Narration is parsed into cause-ordered events (guard walks past -> boy freezes), 16 shots, no dropped establishing shot, walks are timed from the plan, cameras are solved against where actors will be during each shot (world.at), not where they start.
- Hold/cut rate is about 1 picture per 1.2 s (19.7 s, 16 shots).

## What is still wrong (gates NOT passed)
- Framing: hide and peek shots put the camera 1 m from the crates, the crate fills the frame and the hidden boy is a few pixels (f180-270). Needs a wide/over-cover shot for hide beats (micro flag `wide` exists but the director ignores it).
- Lift/carry is not legible: box lift (f380-495) shows crate corner and boy tops; the box follows the hands by a scripted hook, not a real contact solver; lift insert is framed on the box but not on the boys' bent knees/back lean.
- Guard close-ups (f520-560) still large and the guard walks toward the lens; final shot is a crate wall (insert fallback to nearest object picks a poor subject).
- Crates are plain boxes (no wood detail), pier has few props: environment dressing not done.
- Not built yet: transition planner, audio/SFX sync from clips, art-direction presets, pixel-level frame QC (glare, empty sky, static-hold, intruder), hidden-behind-cover QC as code, B3/A3 scenes, before/after sheet.
- Still 2D cards on billboards; the semantic parser is rule-based (keyword frames).

## Continuation plan (priority order)
1. Director: honour `wide` for hide/peek (over-cover wide + cut-in to the peek), min camera-to-cover distance, reaction/guard head cap in world metres, insert fallback must use the beat's own object.
2. Object contact: lift/carry hook replaced by hand-anchored attach with knee-bend timing from `liftHeavy`; QC that box y rises only while knees bend.
3. Run the same film_lib on B3 (laugh contagion) and A3 (hoist), then before/after sheets vs B2/A2.
4. Frame QC tool, transitions, SFX events from clips, presets, dressing helper.
