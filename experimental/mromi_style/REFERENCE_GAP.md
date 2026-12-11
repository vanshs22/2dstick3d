# Skill vs Rick's Clips references: gap analysis (Duet loop, round 0)

Sources: the ten measured references (`.claude/skills/ricks-clips-check/research`, 164 shots), `refs/stills/*`, `refs/analysis/*`,
and the round 1 storyboards 19 to 22 (`kit/src/videos/<id>/review/sheet.jpg`). No new render: this environment has no headless
Chrome (the download hosts are closed here), so this round is judged from the existing round 1 stills.

Main finding: the REALISM_PLAN pushed the kit toward a photographic look (real-size CC0 props, shallow focus, grain, handheld,
3 s shot cap). The references measure the other way on most of those. Several skill rules fight the target.

| Area | References (measured) | Skill / round 1 output | Fix |
|---|---|---|---|
| Length and pace | 39-67 s (median 61 s), 3.5-3.9 words/s, words cover 86-91 % of the time | 28-30 s, 3.0 words/s (86 words) | pace target raised to 3.4-3.8 words/s; 30 s stays the default, 45-65 s allowed (R0-1) |
| Shot length | 10-22 shots; median 1.8-5.5 s; long travelling takes 5-12 s hold about half the time | gate LENGTH caps every shot at 3.0 s | LENGTH 1.2-8.0 s; each story needs 1+ travelling take of 5 s+ (R0-2) |
| Joins | 113 of 154 joins are ~6-frame dissolves over moving pictures; cuts are the exception | every join a cut unless `dissolve4` | dissolve4 is the default join in the skill; cut only for shock and a hard reveal (R0-3) |
| Camera | never locked (rest 8 %), forward travel dominant, chained eased phases ~1 s, no added shake | one move per shot; `rig:"handheld"` offered | handheld removed from the skill's tool list; long takes chain 2-4 eased keys (R0-4) |
| Focus | deep focus in 139 of 164 shots | default fstop 2.8 on every shot (blurred backgrounds everywhere) | default fstop 8; shallow focus only on a close-up that asks for it (R0-5) |
| Post | no grain, no lens artefacts, nothing over the picture but captions | grain 0.03, chromatic aberration on long lenses | grain 0, CA 0 (R0-6) |
| Prop size | a held or table prop is about one head tall (median 0.94 of the head, 16 props); doors, vehicles, animals life-size | props at catalog real height (a glass, a watch, a fuse are a few pixels) | hero scale: hand/table props drawn at 0.8-1.2 head heights by default; real size only for big things (R0-7) |
| Head and figure | head about 1/5 of frame width; 2.6-4.7 heads tall; head is the lightest surface | characters small in medium-wide shots | singles and two-shots framed so the head is 0.15-0.25 of frame width (R0-8) |
| Sets | detailed, story-specific, legible in-scene lettering, two colour families per shot, saturated | one generic facade + scattered potted plants reused in every shot; grey, low saturation | story set list in the plan: every scene names its 3 defining set pieces and one sign/lettering; no dressing reused as filler across places (R0-9, partly engine work) |
| Missing models | every named object shown, stylised | egg, fridge, sink, jar, keyboard, toaster, door, window... missing; glass drawn as a plate on a post | still open: needs modelled props (Sculta / kit builds). Script around them meanwhile |
| Effects | effects in ~3 of 4 shots (glints, sweat drops, sparks, dust) | almost none | open: effect kit not started |
| Light and colour | sunlit exteriors 40 %, saturated, faces bright | flat overcast grey frames | open: needs renders to tune (LUT/rig) |

Verification state: R0-1..R0-9 are rule and default changes. None is checked in a rendered frame yet.
