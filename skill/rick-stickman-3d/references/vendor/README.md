# Vendored motion-graphics references (MIT)

Copied unchanged, with their licenses, so the rules our kit follows can be read at the source.

| Folder | Source | Commit | What we use |
|---|---|---|---|
| `herk-edit-kit/` | github.com/nateherkai/herk-edit-kit (Nate Herk, MIT) | 10511e5 (2026-10-14) | MOTION_PHILOSOPHY.md (the 11 laws, GSAP ease/duration dictionary, pre-flight checklist), STORYTELLING-WORKBOOK.md, EDITING-PLAYBOOK.md |
| `bang-motion/` | github.com/bangtutorial/bang-motion (Bang Tutorial, MIT) | c1aa65e (2026-09-15) | SKILL.md (anti-slideshow checks), references/techniques.md (transition menu, emphasis menu, deterministic counters, pitfalls), references/kartun-panggung.md (cartoon-stage laws), references/explainer.md. Written in Indonesian. |

Both kits build HTML + GSAP pages rendered with HyperFrames. Our kit renders with Remotion and draws 3D with three.js, so we
take their rules and GSAP recipes, not their runtime. How each rule lands in our kit: MOTION_GRAPHICS.md, "Rules taken from
Herk Edit Kit and Bang Motion". To use either kit for a standalone motion-graphics piece (an opener, a channel bumper), install
it as its own skill from its repository.

## Looked at, not vendored (2026-12-07)

From a list of animation repos the user shared. Blender tools are left for later, by the user's choice.

| Repo | Verdict |
|---|---|
| squall01337/mixamo-llm-mocap | Needs CUDA (about 8 GB) and Blender: cannot run on this CPU machine. Taken: its jitter metric (mean joint jerk), now in the kit's `tools/foot_slide.ts`. Later, its idea of comparing segment angles with 2D keypoints of a reference clip could check acting against a filmed performance. |
| effekseer/EffekseerForWebGL | A particle runtime for three.js, but effects are authored in the Effekseer desktop editor and played by stepping time forward, so seeking to a frame (Remotion renders frames out of order) means replaying from the start. Not used: fire, dust and sparks stay as the kit's own deterministic particles. |
| freemocap/freemocap | Markerless capture from the user's own camera footage. Useful only if the user films reference acting; not needed now. |
| godotengine/godot | A game engine; no use in a Remotion pipeline. |
| mrdoob/three.js | Already the renderer. |
| Blender ones (mcp-blender-agent, GameRig, BlenRig, Rokoko, jiggle physics, glTF-Blender-IO, VRM add-on) | Deferred: Blender is not used for now. |

## master-animated-shorts (the user's own skill, Google Drive "Master Animation skill", 2026-12-08)
`master-animated-shorts/SKILL.md`: a writing and direction skill for 40-65 s vertical shorts (Remotion + three.js, 2D painted characters in 3D sets).
Read for its story types, hook formulas, script voice and checklists; its look rules are for another renderer. What we took and what we did not: `../MASTER_SKILL_COMPARE.md`.
