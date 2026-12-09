# Captions, graphic cards and dissolves

> `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`; `K/tools` and `SK/tools` are different folders.

## Captions (kit: `src/engine/look/captions.ts`)

`chunkCaps(WORDS)` makes the captions from the voice's word timing; `Video.tsx` uses it for every video (the old `CAPS` in
timeline.ts is no longer read). Rules, matched to the reference Shorts:

- 1-2 words per caption, lowercase, white heavy type with a black outline, centred at about 70 % of the frame height, hard swaps.
- A function word (a, an, the, of, to, in, on, at, by, for, with, from, and, or, but, his, her, its, their, this, that, is, was ...)
  never stands alone: it rides with the next word. Chained function words make the only 3-word captions ("of the night").
- Two short content words (12 letters together or fewer) share a caption ("she lit"); a longer pair splits.
- A caption never runs over . , ! ? ; : or a pause longer than 0.25 s.

Self-test: `npx tsx src/engine/look/captions.test.ts` prints PASS.

## Graphic cards (kit: `src/engine/render/cards.tsx`)

A story lists full-frame cards in its `takes.ts`:

```ts
import type {CardSpec} from '../../engine/render/cards';
export const CARDS: CardSpec[] = [
  {t0: 12.4, t1: 14.6, kind: 'calendar', label: 'month', value: 6, title: 'still no light'},
  {t0: 20.0, t1: 22.0, kind: 'counter', from: 0, value: 1950, unit: 'the year', title: 'the last lamplighter'},
];
```

Kinds: `calendar` (label bar and a big number), `document` (title and lines that write on; an empty string is a grey line),
`map` (a route that draws between two pins; `places: [from, to]`), `counter` (a number that counts from `from` to `value`).
Times are real seconds (the voice clock). Each card enters in 0.35 s (drops in with a GSAP back-out), exits in 0.3 s, and its
timeline is built with `useGsapTimeline` from `@remotion/gsap`, so every frame is a pure function of the frame number.
Use a card where the story states a fact that a picture of the place cannot show (a date, a number, a distance, a letter).

## Dissolves

A shot with `"transition": "dissolve4"` in shots.json dissolves in over 4 frames. In `takes.ts`:
`export const DISSOLVES = dissolvesOf(SHOTS, SHOT_REAL);` (`engine/camera/direct.ts`). `K/tools/render.sh` then runs
`K/tools/dissolve.py` on the rendered picture: from the cut, 4 frames blend the last frame of the outgoing shot into the incoming
shot (20, 40, 60, 80 %). Use dissolves only at a change of place or time; a cut inside a scene stays a hard cut. Whips across a
place change come from `whipsOf()` (CAMERA_DIRECTION.md).

## Rules taken from Herk Edit Kit and Bang Motion

Sources (MIT, copied in `vendor/`): Herk Edit Kit `MOTION_PHILOSOPHY.md` and Bang Motion `SKILL.md` and `references/techniques.md`.
What each rule became in our kit:

| Rule (source) | In our kit |
|---|---|
| One idea per beat; scenes 1.0-2.0 s (Herk law 1, pacing) | DIRECT LENGTH 1.2-3.0 s per shot; CARD gate: a card is 1.0-3.0 s, a title of 5 words at most, 3 document lines at most |
| Camera never sleeps; static = death (Herk law 4; Bang "camera breathes") | DIRECT STILL and MOVING; a card's background breathes (slow 6 % scale over the card) |
| Every transition rides motion, no plain fades (Herk law 5; Bang 4b) | Cards enter from depth turning (rotateY -35 to 0) and leave flying past the lens with a directional blur; whips over place changes (`whipsOf`); a dissolve only at a change of place or time |
| At least two kinds of transition per video, one with depth; never one kind at every cut (Bang 4c) | Plan: mix cut, whip, dissolve4 and card entries; review the shot list for it |
| Hold the hero; give a 1 s rest after 7-8 s of density (Herk 2.5) | Hero shots may run to 3.0 s; plan a calm beat (intent calm) after dense stretches |
| Palette is symbolic: at most 5 hues, each with a meaning (Herk law 7) | Scene `warm`/`cool` in scenes.json and the card colours (ink, paper, one red accent) |
| Text levels: two at most per scene; a date block counts as an object (Bang structural rule 3) | Cards: the calendar block is the object, the title is the one text level |
| No Math.random / Date.now; tween ends on frame boundaries (Herk 3.6, 4) | Every frame is a pure function of the frame; card tween times are multiples of 1/30 s |
| Digits that change width make the card shake (Bang pitfalls) | Counter uses tabular digits |
| Captions outside the scene timelines (Herk 3.8) | Captions are drawn by Video.tsx over everything, from the word timing |
| A stage per scene, 10 or more things alive in it (Bang kartun-panggung law 3) | scenes.json `life` and the set's animated extras; every place needs moving life, not only the actors |
| View the frames before calling it done (Herk anti-patterns) | Same rule in our gates: stills are viewed before any claim |

The CARD gate (hard, `src/engine/check/check_cards.ts`): unknown kind, length outside 1.0-3.0 s, a title over 5 words, more
than 3 document lines, a counter with no value, a map with no places, a cut inside the card, or two cards overlapping.
