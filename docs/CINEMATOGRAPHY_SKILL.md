# Cinematography skill
Module: `tools/camera_grammar.py`, `studio/film_spec.py`.
- Shot size -> lens range and subject fraction (`image_qa.SUBJECT`).
- `place(shot, pts, az, el, aspect, lens)`; az 0 = camera at -Y looking +Y.
- Portrait 9:16 punishes wide subjects: street scenes need the camera looking ALONG the street (az 55-70), not across it; a beat can override `az`, `el`, `lens`, `shot`.
- Story object is framed with its actor (WS..OTS). Enclosed spaces: `fit_in_bounds`. Occlusion: `clear_view` (ray tests, orbit/dolly/lift search).
- Every shot is rendered and viewed individually before sign-off.
