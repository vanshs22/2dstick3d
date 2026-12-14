# CPU round 1 (14 Dec 2026): no GPU, software GL, 540x960

What ran: story `22_noon_cannon`, first 240 frames (8.07 s) with its voice, `TEST_DRAFT=1 FRAMES=240 P=4 CHUNK=14 RESUME=1 RES=540 tools/render.sh`, final look tier (LOOK_TIER unset), then the dissolve pass and the voice mux.
About 75 min of wall time in total, because six Chrome workers starved each other on 8 cores (model load timed out at 300 s): use P=3 or 4.

Files
- `22_noon_cannon_first8s_cpu.mp4` the clip. `contact.jpg` ten frames from it (2.38 s and 5.7 s are mid-dissolve; 6.4 s and 7.0 s are the glint on and off).
- `sculta_props.jpg` the 15 in-house props as Sculta previews. `grade_before_after.jpg` frames 75 and 135, before (left of each pair) and after the sunny_day grade change.

What the clip shows: characters drawn right, cast shadows, HDRI light, bloom, the hero magnifier as a real model, glint + sparks + muzzle puff + dust motes, dissolves at 4 cuts.
What it does not show: the sunlit-saturated target. Measured on the same frames the grade moved saturation by +3 to +4 % and p5 luma by -0.01 (small); tuning against the reference sheet is for the GPU rounds (plan section 5).
Story 22 still FAILS its new gates (PACE 2.84 w/s, LONGTAKE, HEADFILL in 3 MS shots): the story needs rewriting, not the engine.
