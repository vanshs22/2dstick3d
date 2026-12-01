# Production plan v2: story-first, every camera decision has a reason

## Why the films so far feel illogical (honest diagnosis)
1. **No real story.** "Mom cooks an extra pot, son laughs, boats came back late" has no odd act worth watching, no
   cause, no payoff, no reason. A camera cannot be logical when the story gives it nothing to reveal.
2. **Camera moves were chosen as decoration** ("push here, pull there") instead of answering *what must the viewer learn
   on this word?* So zooms start and stop at arbitrary moments and amounts.
3. **No previs/animatic.** We went from stills straight to 25-50 minute renders; timing problems were found only in the
   final video. Studios fix timing in a cheap animatic first.
4. **Grammar was measured but not decoded.** We know Rick pushes in 53 % of the time; we never extracted WHY each push
   happens (which word, which subject, what it reveals). The reference data to do that is already in `refs/analysis/`
   (every shot with its words and its move).

## The method (how a producer/director would do it)
```
STORY (true, causal, verified)  ->  BEAT SHEET (what the viewer must feel/learn per beat)
  -> SHOT DESIGN (one information goal per shot -> shot size + move + landing word, from the decoded grammar)
  -> BLOCKING MAP (top-down plan: who stands where, camera paths, 180-degree line)  -> ANIMATIC (cheap, timed to the voice)
  -> REVIEW (user + checks)  -> FINAL RENDER (GPU)  -> MEASURE vs reference -> fix the biggest gap
```

### Phase 1: decode the reference grammar (data, not opinion)
For every shot of the 16 reference shorts (words + move already measured), label:
- **information goal**: who/where (establish), action, object/clue, reaction, reveal, explanation, payoff;
- **trigger word**: the word the move lands on, and its type (object noun, person, verb, number, punchline);
- **move**: push / pull / pan / tilt / crane / whip, its size (start->end framing: wide/medium/close/insert) and
  duration; where it starts (on the setup word) and lands (on the trigger word);
- **why**: one line (e.g. "pull-back on 'told the emperor': reveals who hears it = the stakes").
Output: `refs/GRAMMAR_DECODED.md` = a rule table "when the line does X, the camera does Y, by Z amount".
Examples visible already in Ref-1: object noun -> push-in to insert; "told <person>" -> pull-back reveal of the
listener; "burst out laughing" -> push-in on the crowd's reaction; "You see," -> camera travels to the mechanism.

### Phase 2: the story (Rick's formula, verified)
1. 10 true candidate stories (odd act drawable in one picture, people laugh, they look right for a while, a clue,
   a visible payoff, a simple reason) with sources; strike the weak ones; you pick one of the top 3.
2. Fact table (two sources per claim). Script 45-60 s, 3.4 words/s, hook first, "You see" pivot at 55-85 %, payoff
   last. Two versions (natural / punchier hook).
3. **Causality check**: every sentence is caused by the previous one; every sentence is drawable literally.

### Phase 3: shot design from the beat sheet (the core fix)
For each sentence: information goal -> shot size -> move -> amount -> landing word, using the decoded table:
| line does | camera does | amount / timing |
|---|---|---|
| introduces the odd act | establishing MS of the hero doing it, slow creep | <=10 % scale over the line |
| names an object / clue | push-in to an insert of it | medium -> close (2-3x scale), lands ON the noun |
| tells who is affected / hears it | pull-back reveal of that person/crowd | close -> medium/wide, 0.4-0.8 s, lands on the person word |
| people laugh / doubt | reaction shot (crowd or face), small push | 10-20 %, on the verb |
| "You see," / explanation | travel to the mechanism (arc/track), or a diagram-like close-up | 1-1.5 s move |
| payoff | the biggest visible event, wide enough to see cause and effect, then a push to the hero's face | wide hold 1 s, then push |
| punchline / twist | hard stop or a hold; music cut; one final move at most | — |
Rules: one information goal per shot; never move without a goal; a move starts on the setup word and lands on the
trigger word; framing never repeats twice in a row; a reaction follows every reveal.

### Phase 4: blocking map + animatic (cheap, before any real render)
- **Blocking map**: a top-down image per place (`films/<f>/blocking.png`): set, characters, their facing, every
  camera key and path, the 180-degree line. Logic errors (camera crossing the line, passing through someone, a
  subject behind furniture) are visible here in seconds.
- **Animatic**: render at 360x640, every 2nd frame, no AO/DOF/bloom (~10x faster), cut with the real voice. Review
  timing: does every move land on its word, is anything dead, does the story read with the sound off?
- Fix the plan, re-animatic, only then final render.

### Phase 5: final render (GPU), measure, fix
- Final render on a rented GPU (vast.ai, as planned) in one batch: all takes of the film in parallel processes.
- Measure the MP4 against the references (shot lengths, moving %, push/pull, roll, DOF, brightness, saturation) and
  against its own storyboard (a still at every landing word). Fix the biggest gap first.

### Phase 6: make it the skill
The skill becomes this exact flow: `story.json` -> `beats.json` (information goals) -> generated shot list ->
blocking map -> animatic -> approval -> final render -> report. The AI writes story and intents; the engine computes
camera poses from the decoded grammar, checks them on the blocking map and every frame, and refuses what fails.

## What you will see, in order
1. `GRAMMAR_DECODED.md` + a one-page visual of 3 reference shots decoded (word -> move -> why).
2. 10 story ideas with sources -> you choose.
3. Script + beat sheet + shot design table -> you approve.
4. Blocking maps + animatic (fast, low-res, with voice) -> you approve.
5. Final 45-60 s film rendered on GPU + measured report.
