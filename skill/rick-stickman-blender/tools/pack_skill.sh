#!/bin/bash
# the skill as one zip that runs by itself: this skill, the renderer and the character kit, in the folders where they expect each other. Takes what is committed.
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1; K=experimental/mromi_style/kit
git archive --format=zip -9 -o "${1:-rick-stickman-blender-skill.zip}" HEAD skill/rick-stickman-blender skill/rick-stickman-3d $K .claude/skills/rick-clips-shorts/templates/public/fonts \
  ":(exclude)$K/src/videos/[!2]*" ":(exclude)$K/src/videos/2[!5]*" ":(exclude)$K/src/videos/*/audio/*" ":(exclude)$K/src/videos/*/review/*" \
  ":(exclude)skill/rick-stickman-blender/film_spec/*/cast/*" ":(exclude)skill/rick-stickman-blender/film_spec/*_cast/*" && ls -lh "${1:-rick-stickman-blender-skill.zip}"
