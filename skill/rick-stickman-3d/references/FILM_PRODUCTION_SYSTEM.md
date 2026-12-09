# Film production system (phase 3): how a short animated documentary is made here

> OLD ENGINE (`stickworld/`), not for kit videos. A kit video follows the KIT-VIDEO QUICKSTART in `SKILL.md`; this page is kept for measurements and ideas (`LEGACY_STICKWORLD.md`).

Pipeline, each stage with an owner, outputs and a gate. A stage may not start until the gate before it passes.
`SCRIPT -> STORY STRUCTURE -> VISUAL DIRECTION -> SHOT DESIGN -> ASSETS -> SCENE CONSTRUCTION -> CHARACTER ANIMATION -> CINEMATOGRAPHY -> RENDER -> EDIT -> SOUND -> FINAL QC`

| stage | produces | gate (automatic unless marked "eyes") |
|---|---|---|
| 1 Script | narration, fact table (2 sources per claim) | `story_lint`; every sentence drawable |
| 2 Story structure | beat sheet: hook, odd act, laugh, doubt, clue, payoff, reason, button; **a physical event that PROVES each beat** | each beat has a visual event, not just a camera move |
| 3 Visual direction | `direction.md`: world per location, palette per beat (one dominant + one accent), light, character designs, camera language, animation style | one style, one cast, palettes differ per place (eyes) |
| 4 Shot design | `shots.json`, 15 fields per shot | `node web/shotlint.js` (see below) |
| 5 Assets | prop and set builders, character looks, insert objects | prop sheets (every object nameable from its silhouette, eyes); `PLACE ISSUE` 0 |
| 6 Scene construction | sets built from archetypes; 3 depth layers; activity registered | `LOOK` gate (lum 111, sat 123), `PLACE ISSUE` 0, layers present |
| 7 Character animation | walks, turns, performances with staggered group reactions | `MOTION ISSUE` 0, foot slide measured, no repeated pose across adjacent shots |
| 8 Cinematography | rigs (dolly/track/orbit/crane/over/pov) at a fixed lens | `CAMERA ISSUE` 0 (lens change <= 5 %, foreground parallax, move size/timing) |
| 9 Render | animatic (FAST) then final | animatic reviewed first; `SHOT ISSUE` 0 |
| 10 Edit | transitions per join, cut on action | transition plan has a reason per join |
| 11 Sound | ambience per place, SFX from shot events, music with a silence before the reveal | levels (-14 LUFS, music -12 dB) |
| 12 Final QC | measured against `REFERENCE_FILM_ANALYSIS.md` | measured table (independent motion, moves, heights, locations) + shot-by-shot review |

## 1. Visual direction (before any scene)
A `direction.md` per film states: the 2D-cards-in-3D look (fixed for the channel style), the world per location (architecture, materials,
light, time of day), the palette per beat, camera language (which shot types, which heights), animation style (who moves how). The style is
fixed to the references: flat bean-head cards, painterly lit 3D worlds, heavy motion blur, word captions.

## 2. Story to spectacle (the missing step)
For every claim, write the **physical event** that proves it, then the shot that shows it. Example (Tudor):
| claim | physical event the viewer watches | shot type |
|---|---|---|
| he cut ice and sold it far away | men saw blocks from a frozen pond; blocks slide up a ramp onto sledges | wide + action |
| merchants laughed | a group turns, points at the ice, laughs, one wipes tears; Tudor stays calm | action + reaction |
| "it will melt and sink the ship" | the ship crosses the equator under a high sun; heat shimmer; an animated puddle spreading in a hull cutaway | wide + diagram |
| packed it in sawdust | men shovel sawdust between blocks in the hold | action + insert |
| why it works | a cross-section: heat arrows hit the sawdust layer and stop; the ice core stays blue | diagram |
| it survived | the hatch opens, the crowd gasps, a block lifted into the sun, glittering | payoff + reveal |
| merchants stopped laughing | the counting house: a ledger with the profit, a merchant's smile fades | insert + reaction |

## 3. Shot design: the 15-field document (`films/<film>/shots.json`)
Fields: `id, dur, narration, purpose, visual_action, location, characters, character_actions, environment_activity, composition{fg,mg,bg},
camera{scale,rig,height,angle,fov,move}, lighting, transition, sfx, assets`.
`shotlint.js` rejects: a missing field; a shot with no action; no environment activity; a missing fg/mg/bg layer; groups without staggered
reactions; the same scale twice in a row in one place; `rig: zoom`; a film with fewer than 3 camera-height classes, no insert, no
cutaway/diagram, no explain shot, fewer than one new location per ~6 s, or under half the shots using a spatial camera move.
A narration sentence may span several shots and one shot may span several sentences.

## 4. Cinematography (reference-matched, implemented in `web/cinema.js`)
All rigs hold a fixed lens (lens change <= 5 %); a move is one eased motion (velocity peak at 40 %) with a creep before and after.
| rig | what it does | use for |
|---|---|---|
| `dolly` | straight move through space toward/away from a subject (parallax with foreground objects) | the default push/pull |
| `track` | camera travels beside a walking subject at an offset | following a walker, side-following |
| `orbit` | circles a centre: the background slides behind the subject | reveals of space, hero moments |
| `crane` | rises/falls while looking at the subject | establish -> down into the action; aerial reveal |
| `over` | behind A looking at B | dialogue, confrontation |
| `pov` | through a character's eyes | tension, discovery |
| `static` | held shot with a creep | reactions |
Presets by purpose: establish = crane-down or slow dolly from a high wide; reveal = pull-back dolly or orbit; reaction = static
close with creep; hero = low-angle dolly-in; mechanism = top-down crane or diagram; payoff = wide hold then dolly-in.
Burst moves (x2-3 in 0.3 s) are used about once per 11 s (hook, laugh, payoff). Roll only for drama.

## 5. Rendering and post (limits stated)
Three.js + Canvas2D cards + our post chain (ink, GTAO, bloom, depth of field, camera motion blur, grade). Limits: CPU software GL renders
at 10-20 s/frame at 1080x1920; animatic mode (360x640, no AO/DOF/bloom/blur) is 3-4x faster; crowds are instanced cards, not rigs;
no global illumination, so light rays are drawn (sprites), not computed. Best practical alternatives are used and noted per shot.

## 6. Character animation standards
Walk with planted feet (`walker`), run, turn to a target, idle life (bob + blink), performances with anticipation/overshoot
(`perform`), staggered group reactions (offsets 0.1-0.4 s per person), hands on objects (hold/work roles), no identical pose twice in adjacent
shots. Identity is fixed per character in `tudor_lib.js`-style cast files.

## 7. Environment standards
Every location is its own set (architecture, palette, time of day); three layers (foreground framing object, midground action, background
landmark); 30+ props; activity registered (`web/activity.js`): water travels, ships rock, smoke rises, snow/rain falls, flags sway, gulls
circle, motes drift, crowds loop. A harbour has working cranes, stacks, ropes, boats; a ship has deck, rigging, cargo.

## 8. Editing and sound
Transition per join with a reason: dissolve (place), flash (time jump), whip (masked cut), foreground wipe, match cut, cut on action.
Sound from events: ambience per place (waves, wind, crowd, saw), SFX per visible event (saw, splash, hammer, crowd laugh, hatch,
gasp), music bed that follows the emotion and drops to silence one beat before the reveal. Levels fixed: -14 LUFS, music -12 dB.

## 9. Quality control questions (answered per shot before final render)
Composition interesting? Depth (three layers)? Spatial camera move (not a zoom)? Characters acting and reacting? Environment alive?
Characters touching the scene? Does the picture alone carry the narration? Does it look like the references? Reject and redesign a
weak shot; never hide it with a zoom, an effect or faster cuts.
