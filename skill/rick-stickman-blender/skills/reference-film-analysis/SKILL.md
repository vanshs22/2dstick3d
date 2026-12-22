---
name: reference-film-analysis
description: Measure a reference video before imitating it: edits, framings, camera motion, light, words per second, loudness. Use when someone gives an example film.
---

# Reference film analysis

Turns a video into numbers and rules with evidence, so that style is copied from facts and not from memory.

Code: `studio/film_analysis.py`, `studio/film_audio.py`, `studio/style_rules.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Put the video in its own folder. Run `film_analysis.py` for sheets at 10 frames per second and the shot table.
2. Look at every sheet. Fix false cuts in the table by hand; fast camera moves look like cuts to the detector.
3. Run `film_audio.py` for loudness and words per second.
4. Write each style rule with the frames that prove it into `references/film_analysis/STYLE_RULES.json`. Give a number and a range when it can be measured.
5. If a file cannot be opened, record the exact error in `docs/REFERENCE_RESOURCES.md` and claim nothing about it.

## Example

Input:

```
python3 studio/film_analysis.py sheets reference.mp4 out_dir
```

Output: contact sheets, shot table and per-film notes like those in `references/film_analysis/train`.

## Known failures and the fix

- A cut detector counts whip pans as cuts: check against the 10 fps sheet.
- A rule without a frame id is an opinion: leave it out.

## Quality standard

- Every rule names at least one frame.
- Counts are taken from the corrected table.

## Test

```
python3 studio/style_rules.py ../../film/otis_1854
```
