# Camera grammar

The rules measured from the references are in `reference_analysis/CAMERA_GRAMMAR.md` (size cycle, shot length, people per frame, head fill, angle by emotion, move by intent, insert at the word, landmark per place, depth, loop). This page adds how those rules are enforced for 9:16 storyboards.

- **Narrow frame.** With the 24.9 mm vertical sensor, the horizontal field of view is 2·atan(7.0/lens): 32° at 24 mm, 25° at 32 mm, 20° at 40 mm. Two subjects more than about 0.8 of the horizontal field apart will not both fit, so in the spec, aim the camera between them or go wider.
- **Lens guide** (`film/<id>/camera.json`): establishing 18–30 mm, story 32–50 mm, portrait 50–85 mm, telephoto reveal 85 mm.
- **Gate.** Every shot lists `must_see`. el4cteo `camera_frame` checks each subject's screen box. A face or sign must be at least 85 % in frame and not occluded; a vehicle or prop needs 30 %. Results are in `metadata/render_log.json`.
- **Screen direction.** The train always comes from screen-left in side views. The escape runs toward the train and away from the rails. The debris goes the way the train goes. Keep this consistent across cuts.
- **Size steps.** `film_spec_check` warns when two neighbouring shots in a scene share a size (jump-cut risk).
