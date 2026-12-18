# Universal studio: checklist (paused, low credits)

## Done and shown in renders
- Studio engine (story, period, director, direction sheet, film_spec, router, costume, QA): `skill/rick-stickman-blender/studio/`. 6 pure-python tests pass (`tests/test_studio.py`).
- Factory hall builder (3 variants), yard surroundings, workbench / parts bin / crate stack / barrel / tool rack / line shaft, factory clock, Kahn-type factory, chassis + rope assembly line, rebuilt Model T (radiator, lamps, hood), steam_loco + carriage registered.
- Camera: `fit_in_bounds`, `clear_view`, character-facing placement, object+subject framing, beat overrides (az, el, lens, shot).
- Cast re-dump automation (`studio.py cast`), `CAST_FALLBACK` warning, `time_compare` overlay, `image_qa` + `qa_run`.
- Model T 1913: 16 shots rendered at 360x640 / 16 samples. Interior shots read as a real hall. See `output/model_t_1913/`.
- Six validation scenes generated and rendered once (woodland, interior 1940s, 1905 street, modern street, factory hall, 1905 railway); a second fix round was running when paused.

## Not done / outstanding
1. Model T: exterior 003 has empty grey foreground; 016 has a column in the foreground; 004/006/010 framing weak; sentence 5 time-claim lint open; horse still blocky.
2. Validation scenes: street_1905 and street_modern wide shots show grass, not street (camera/portrait framing fix applied in specs, re-render not verified). Factory-hall wide has a column in front; boiler close reads as a black blob. Railway wide tiny.
3. Asset acceptance sheets (front/side/rear/3q/close/material/scale/env) NOT built. Catalogue sheet not rebuilt for new kinds.
4. Materials: no dedicated cobble, corrugated, roof tile, asphalt, aged-paint kinds.
5. Blender 5.3.1 NOT tested (not installed). bpy 4.2 production; bpy 5.0.1 smoke of new tools NOT run.
6. GLB export of new kinds NOT run. `spec_to_kit.py` on the new film NOT run; Remotion substitution check NOT done.
7. `image_qa` thresholds untuned; false positives on inserts / high shots. No signed human review table.
8. Docs: UNIVERSAL_STUDIO_SYSTEM_AUDIT and UNIVERSAL_STUDIO_VALIDATION_REPORT are short/partial; PRODUCTION_PIPELINE not updated.
9. Historical facts: web check this session supports ~12.5 h to ~93 min, but date of first chassis line (Aug vs 7 Oct 1913) and elapsed vs man-minutes stay DISPUTED; rope/winch UNCERTAIN.
10. Story contact sheet (16 shots with overlays) not rebuilt after the last renders.

## Gates
GPU render NOT approved. No Vast instance of mine running. Next film not started.
