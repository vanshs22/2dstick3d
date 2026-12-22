# Reference resources: access log, licences, techniques

Date of study: 22 December 2026. "Read" means opened and read, "listed" means the contents were listed and only the named parts were read. Nothing below is described from a title alone.

## Access log

| # | Resource | Result | Read | Not read |
|---|---|---|---|---|
| 1 | This repository | open | skills, studio, tools, kit, docs, outputs, known failures | |
| 2 | `WinkLore/cartoon-shorts-kit` @168c535 | cloned | SKILL.md, look_and_light, camera_and_cuts, acting_and_poses, character_sheet, character_techniques, script, known_errors, NOTICE, contacts.ts header | full example scene code |
| 3 | `nocodehack/animation-engine` @6f31782 | cloned | prompts (story, direction, review), checks, SCENE_API, NOTICE | effects and lighting shaders in detail |
| 4 | Faceless Shorts skill pack (Google Doc) | opened | whole text | |
| 5 | Tideframe quick start (Google Doc) and `tideframe-1.0.2.zip` | opened, downloaded | doc, SKILL.md, DIRECTION, STUDY | BUILD.md and the scripts |
| 6a | Drive folder `1AEh...` and others, "Ricks Claude Workflow" | opened | STORY_TO_FILM, CLAUDE.md, START HERE, check.py header, folder tree | skia engine source in full, story samples |
| 6b | Drive folder with free-lunch café kit | opened, downloaded | README, master prompt, scene API | every scene file |
| 6c | Drive folder "AI Playbook" (Viral Bits) | opened, downloaded | SKILL.md script skeleton, credits, model list | decisions log in full, 10 example videos |
| 6d | Drive folder with x3k zip | opened, downloaded | paper-cutout-shorts, retention auditor | |
| 7 | `EL4CTEO/blender-skills` @164b01d | cloned | environment-kits, hardsurface-modeling, asset-qa, weather-fx, core | the other skills |
| 8 | `arjun988/blender-skills` @7b6c2b1 | cloned | list of skills; an earlier audit is in `docs/BLENDER_SKILLS_AUDIT.md` | most skill texts, not read in this round |
| 9 | `ahujasid/mcp-for-blender` @ed60f22 | cloned | README, licence, tool list | |
| 10 | Three reference videos | opened | every 10 fps frame, on 45 sheets | sound was measured, not heard |
| 11 | `promptingatlas.com` | opened, term lists read | names of camera, framing, light, transition, style and motion terms | its example pictures were not kept |
| 12 | `3d-animator` and `blender-shorts` skill zips | unpacked and read | skill texts, renderer notes | |
| 13 | `Leonxlnx/earshot` | cloned | recipes, `make`, licence | |
| 14 | Scouty scroll test | opened | the panel method | the service itself was not used |

No link failed. The mapping of the four folder links to 6a to 6d is by content; the folders were opened one at a time.

## Licences and what that allows

| Source | Licence | Decision |
|---|---|---|
| WinkLore kit | MIT, with a Mr omi MIT licence kept beside it | ideas re-implemented, no code copied |
| animation-engine | Apache-2.0 with NOTICE | ideas re-implemented, no code copied |
| Tideframe | MIT | ideas only |
| EL4CTEO, arjun988 | MIT | an adapted part already lives in `vendor/` with its licence |
| mcp-for-blender | GPL-3.0, sends telemetry | development aid only, no code copied, not installed |
| AI Playbook models | CC0 (Kenney, KayKit, pm kits); horse MIT | may be used with credit; low-poly, so background only |
| Poly Haven | CC0 | textures and HDRI may be used |
| Playbook sounds | mixed, listed in its catalogue; `user-*` files belong to that channel | `user-*` files not used |
| promptingatlas.com | none stated | only common film terms are used; every definition and number in `studio/craft.py` is ours |
| 3d-animator, blender-shorts | no licence file | technique only, nothing copied |
| Earshot | MIT (Leon Lin, 2026) | used as an installed tool; it makes every effect in `studio/sound_mix.py` |
| The three films and the Google docs | belong to their makers | studied; frames kept as evidence, no scene, character or story copied |

## Techniques and where they went

Status of each target file is in `docs/STUDIO_STATUS.md`; a file named here may be planned rather than built.

| Technique | From | Integrated in |
|---|---|---|
| Study at 10 fps on 40-frame sheets; keep crops named by video, subject and time; every rule points to a crop | Faceless doc | `studio/film_analysis.py`, `references/film_analysis/`, `STYLE_RULES.json` |
| Separate edits from framings | our own finding | `setups.psv`, `studio/style_rules.py` |
| Every contact is measured; an empty contact list fails | WinkLore contacts.ts | `tools/contacts.py` |
| Hand is solved to the grip point of the object | WinkLore, Tideframe | `tools/contacts.py`, `tools/props_held.py` |
| Anticipation, strike, settle in frames; eyes first, then head, then hand | Tideframe, WinkLore | `tools/actions.py` |
| Test the hardest shot first; one sheet before any video | animation-engine | storyboard gate |
| Story as doubted act, stakes, doubter, danger, mechanism, picture | playbook, Hritik prompt, Ricks workflow | `studio/story_intel.py` and the story skill, corrected by the three films |
| Facts field first, two sources, soften what is uncertain | Ricks workflow | research gate |
| Establish silhouette and one known dimension before panels; a rim and a recess for each opening | EL4CTEO hard surface | asset procedure |
| Front, side, rear, three-quarter and close review sheet | EL4CTEO asset QA | `tools/asset_review.py` |
| Terrain from ridged noise, flatten disc, scatter by slope | EL4CTEO environment kits | `tools/env_builders.py` |
| A library of film terms, each with what it does to a viewer and the numbers that carry it out | promptingatlas.com for the names | `studio/craft.py` |
| Average many samples of one frame for soft shadow, lens blur and clean edges in three.js | 3d-animator, own work | `rick-stickman-3d/film3d/film.js` |
| Effects made from recipes, one per visible event | Earshot | `studio/sound_mix.py` |
| Ten first-time viewers, a reason counts when three share it | Scouty | `rick-stickman-3d/references/VIEWER_PANEL.md`, `studio/final_check.py` |

## Where the sources disagree with the films

- WinkLore says no depth of field and no motion blur. All three films blur the background in close shots and blur fast moves. The films win.
- Faceless doc says 1.5 to 2.5 s per shot. The car film has a 19.9 s take. What is constant is a new framing about every 1.6 s.
- Playbook puts the mechanism at 65 to 85 %. Train (80 %) and scientist (79 %) agree. Car explains three times and starts at 21 %.
- Black share under 3 % (WinkLore) does not hold for the storm chapter of the car film.
