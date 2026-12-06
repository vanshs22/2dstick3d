# Experimental copy: mromidev style packs

This folder is an isolated experiment. Nothing in `skill/rick-stickman-3d/` or the `stickworld/` engine imports from here or was changed for it.
If the experiment is not wanted, delete this folder (`git rm -r experimental/mromi_style`) and the main skill is exactly as it was.

Sources studied (both public, MIT):
- https://github.com/mromidev/claude-animated-shorts (cloned at commit e3b817b)
- https://github.com/mromidev/claude-blender-skills (cloned at commit 567116b)

What is here:
- `LEARNINGS.md`: what the two repos teach, as numbers, and which of it this experiment applied.
- `audio/`: `dsp.py`, `sfx_gen.py`, `instruments.py` copied from claude-animated-shorts (MIT licence file included), plus our own `make_voice.py` (piper voice, fitted per sentence) and `make_audio.py` (music bed, sound effects, ducking, -14 LUFS mix).
- `story.json`: the 30 s script with each sentence's start time.
- `remotion_story30/`: the Remotion project files of the 30 s short (set, stage, takes, timeline). They run inside the animated-shorts-kit project as `src/videos/04_story30`.

Rebuild the audio: `python3 audio/make_voice.py <dir>` then `python3 audio/make_audio.py <dir>` (needs piper, numpy, scipy, ffmpeg and a piper voice model).
