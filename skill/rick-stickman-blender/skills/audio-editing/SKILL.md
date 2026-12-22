---
name: audio-editing
description: Plan voice, effects, room sound and transitions tied to what is seen. Use after the shot list.
---

# Audio editing

Every effect names the shot and the visible event that causes it.

Code: `studio/audio_plan.py`, `studio/film_audio.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Give each shot its `sfx`. Add craft terms such as `j_cut` or `sudden_silence`.
2. Leave a hole in the sound just before or after the main impact.
3. Duck music and ambience 9 dB under the voice.
4. Target -14 LUFS, as measured in the references.

## Example

Input:

```
dict(at='platform', sfx=['crowd gasp', 'timber rattle'])
```

Output: `audio.json` with timed events. No sound files are made by this step.

## Known failures and the fix

- Effects on every shot tire the ear: keep the loud ones for the turning points.

## Quality standard

- No effect without a visible or implied source.

## Test

```
python3 studio/studio.py check ../../film/otis_1854
```
