# Engine patches (apply to the Remotion kit, `src/engine/`)

- `scene.ts` -> `src/engine/look/scene.ts`. Scene light kinds: `office_day`, `overcast`, `harsh_noon`, `golden_hour`,
  `warm_interior`, `dusk_window`, `night_city`, `tense_dark`. Each sets key and rim colour and strength, hemisphere
  fill, ambient, image-based light, one accent light near the subject, saturation, contrast, bloom, depth of field,
  shadow softness and the room-tone kind used by the audio script.
- `Video.tsx` -> `src/engine/render/Video.tsx`. Reads `SCENES` from the video's `look.ts` (`[[seconds, kind], ...]`,
  blended over 0.5 s). It applies the kind to the lights, a generated soft environment (prefiltered once), the grade
  (saturation, contrast), bloom and lens blur. Without `SCENES` it renders exactly as before. Also holds the
  `msaa=N` render switch (default 4).
- To use a new scene type: add a kind to `SCENE_KINDS`, list it in the video's `scenes.json`, and give the same
  file to `audio/make_audio_b.py` (it reads `scenes.json` from its directory and builds the room-tone bed from the kind's `room`).
- Status: kinds are tuned for the Career Development Room story only. Other scene types (kitchen, beach, street) have not been rendered with them yet.
