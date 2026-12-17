# Quality standards

The general standard is `VISUAL_QA_STANDARD.md`. Storyboard frames must also meet these checks (Part 12 of the master prompt). Each frame gets a verdict in `storyboard/<id>/reports/storyboard_qa.md`: **SHIP**, **SHIP WITH NOTES** or **NO-SHIP** (arjun988 qa-review), with severity **S1** (blocks the story), **S2** (visible flaw), **S3** (polish).

| Area | Pass when | How it is checked |
|---|---|---|
| Story | The frame shows its beat's visual event without the narration | eye |
| Character | The right cast member, expression and pose; face readable; feet on the ground; hands on target | gate (face in frame, not occluded) + eye |
| Environment | Same place, light and time of day as the neighbouring shots | eye |
| Props | Correct state (barrier, lamps, car or debris, train position) | spec state + eye |
| Camera | Subject reads; size and angle match the shot list; no accidental foreground block | `camera_frame` gate + eye |
| Visual quality | No black frames, no clipping through geometry, no noise blotches | eye |
| Continuity | Screen direction, positions and wardrobe carry over between cuts | eye + spec |

**Rules:** fix failures, then re-render only the failed shots (`--only`). Never hide a bad frame. If a defect is accepted, list it with its severity.

**Automated checks:**
- `film_spec_check.py` (schema, timing, continuity)
- storyboard gates (framing, occlusion, facing)
- `check_export` on every GLB
