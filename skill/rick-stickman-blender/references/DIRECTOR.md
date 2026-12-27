# Direct a film: what to show, when to move, how it is acted

**Upgraded AI director layer (plan point 1)**

Every short follows this structure:
- Hook (0–5 s): weird fact/action
- Setup/problem
- Experiment or visual metaphor
- Reveal
- Clear educational payoff

Tag every beat with one purpose: `establish`, `action`, `reaction`, `explanation`, `prop_focus`, `scale`, `payoff`.

The director (rule engine in `studio/auto_direct.py` + `tools/camera_grammar.py`) maps tags to camera choices (AI chooses by beat; validate no jolts, subject stays framed):

| Beat type | Preferred camera move |
|---|---|
| Establish / scale | Aerial / high-angle long shot or push |
| Action (fall, race, tracking) | Tracking / follow + slight dynamic |
| Reaction / emphasis | Slow push-in or medium close-up |
| Explanation | Medium shot or cutaway to diagram / blueprint overlay |
| Prop focus | Close-up or push on object |
| Payoff / reveal | Pull-back or elevated view of result |

Choose among: Push-in / pull-out (dolly), Tracking / follow, Pan / tilt, High angle / low angle / worm’s-eye, Continuous long take vs. motivated cut, Slight zoom (focal length change) for emphasis without physical move, Camera constraint to a path or subject bone. The AI receives the beat tags + story context and picks + parameterizes the move (speed, easing, FOV).

Output a timed storyboard (JSON or HTML via `tools/storyboard_schema.py`) with: spoken line, character action, camera intent (tag), caption, before any Blender generation.

Numbers marked (R) are measured on ten Rick's Clips Shorts (`.claude/skills/ricks-clips-check/research`). Numbers marked (J) are our own judgement: test them, do not treat them as facts.

## 1. The one rule

Mute the film. A stranger must be able to tell the story. So each line of the script needs one visible change:

`BEFORE -> what does it -> AFTER`

| the voice says | wrong picture | right picture |
|---|---|---|
| a speck of mould drifted in | a dish that already has mould | clean dish, then the mould spreads |
| the cold came down like a hammer | a glass in the dark | liquid, then ice bulges over the rim on "hammer" |
| the whole drink came out | he already holds the ice | he strains, it comes free, the glass is empty |
| it stops the germ building a wall | the dish again | a germ behind bricks, then the wall opens |
| he went on holiday | he walks about in the lab | he leaves with a suitcase |

If the change cannot be drawn with the parts that exist, build the part first. Never show a face looking at nothing instead.

## 2. The story

| part of the film | row | what the viewer feels | picture |
|---|---|---|---|
| 0 % | oddity | "what?" | a person already doing the odd thing on frame 1 |
| 5-20 % | setup | "who is this?" | he leaves, makes, wants something |
| by about 33 % | question | "how can that be?" | the thing at the heart of the puzzle |
| to about 65 % | worse, worse, worse | "oh no" | three steps, each stranger; somebody mocks him in quotes |
| about 60-75 % (R: the answer section starts at 55-75 %) | you_see | "ah" | one everyday comparison, drawn |
| next | answer | "ha!" | the loudest picture: energy 5 |
| last 10 % (R: starts at 83-94 %) | after, echo | "again" | the thing from frame 1 |

- Join rows with but, so, then, until. If "and then" fits between two rows, one of them is weak.
- One new thing to see about every 2 seconds (R: median 1.5-3.2 s between events). It can be a face, a prop or an effect; it need not be a cut.
- No pause before the reveal (R: none of 18 had one), no greeting, no call to action, no moral.
- Topic first. Take only a story with: a true cause, somebody who looks stupid, somebody who mocks him, a payoff that is a picture. A story everybody knows needs a new way in.

## 3. What size, and why

| the row needs | size |
|---|---|
| who is where | WS or EWS, once per place |
| a person doing something | MS or MWS |
| what he feels | MCU or CU, straight after the cause |
| the thing that changed | CU or ECU, before the line that explains it |
| two people disagree | TWO, then MCU of the one who speaks |
| effort or power | LOW |

Never the same size and subject twice in a row, except a before-and-after pair, where the camera must be identical.

## 4. When the camera moves

| story moment | move | speed |
|---|---|---|
| first frame | push in, already moving | 6-36 % a second (R) |
| quiet or sad | slow creep | under 10 % a second (R: 28 % of all pushes) |
| ordinary line | push in with a small drift sideways | about 21 % a second for about 1 s (R) |
| shock, a hit | crash in | over 40 % a second (R); ends on the hit word |
| reveal, "it was part of something bigger" | pull out | about 40 % a second for 0.7 s (R: 14 of 22 reveal shots pull out, 38 of 108 others) |
| he walks | go with him, same screen direction in the next shot (R: 67-81 %) | his speed |
| before and after | locked: only the thing changes (J) | 0 |
| last half second | come to rest (R: 9 of 10) | about 0 |

- One reason per move: it follows somebody, brings us to the thing, or shows more. No reason: slow creep.
- Never move away from the thing on the word that names it.
- Long lines: one shot of 5 s or more that travels through two or three framings (R: such shots hold about half of the film). Add at least two.

## 5. Cuts

- New place: dissolve of about 0.25 s (R). Same place: hard cut, best while something moves fast (R).
- The sentence starts first, the picture follows 0.1-0.25 s later (R).
- 11-21 shots a minute (R).

## 6. Acting

- Hold, then snap: a hit goes from the held pose to contact in 1-4 frames (R). Do not ease it.
- The face changes in one frame and stays (R). Change it on the word that causes it.
- Shock: ring eyes, sweat drop, arms or hat up, body stays where it is; all within 3 frames (R).
- Between actions: hold, small sway only (R). One or two people move, not three (R).
- Blink 1-3 frames, seldom (R). Mouth moves only on quoted lines (R).
- Hands touch the real thing. A held thing has a start: we see it picked up.

## 7. Effects and sound

- 7-14 effect moments a minute (R). Star glint 0.8 s, sweat drop 1.1 s, dust 1.4 s (R).
- An effect needs a cause in the picture. No glint on a line where nothing is found.
- Sound sits on contact, not on cuts or camera moves (R: none found there).
- The music bed never stops (R). About -14 LUFS (R).

## 8. Before drawing anything on a rented card

1. Read only the `was -> now` column aloud. Is it a story?
2. Contact sheet, muted, shown to somebody who does not know the script. He tells it back.
3. Any row he cannot tell: change the picture, not the words.
4. Moving preview at 270x480. Then ask before paying.
