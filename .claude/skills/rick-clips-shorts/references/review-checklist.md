# Pre-delivery review: real mistakes from the first story Shorts, and the checklist that catches them

Every item below was a real mistake in an early story Short made with this starter, found in a 2 fps frame-by-frame
recheck. Run the checklist on **every draft before you show it to the member**, and again on the final.

## 1. Mistakes found in the first story Short

**Words vs picture: the biggest problem**
1. **The hook didn't show the hook.** "An inventor spent fourteen years boiling bottles…": the first 2.5 s showed only
   the pot, and the inventor appeared late. Line 1 must show **the person doing the crazy thing**.
2. **"…and the whole city laughed at him" showed nobody laughing.** The inventor stood alone in a wide shot. When the
   voice names people, show them: a crowd laughing, pointing.
3. **"He stuffed peas, meat and soup into bottles, corked them, wired them shut" showed a static row of bottles for ~6
   s.** Nobody stuffed anything; the corks dropped subtly and the wires were invisible. Every verb needs a readable
   action.
4. **"…the navy loaded his bottles onto a warship and sailed away" showed sailors standing idle.** No loading, and no
   ship leaving.
5. **The payoff was missing: "the sailors popped the corks… nothing had spoiled".** The bottle wasn't visible in the
   sailor's hand, the pop couldn't be seen, no fresh food was shown. **The payoff shot is the most important shot.**
   Check it at full size.
6. **The prize's tag was barely readable**, and the mockers' shocked reaction (the mocker losing) was tiny in the
   background.

**Framing**
7. **Characters cropped at frame edges.**
8. **Whips landing on empty frames:** after every move or glide the subject must be in frame on its first frame.
9. **Signs cut off** ("BOULAN…"), and a poster sat behind a lamppost for 1 s.

**Captions**
10. **Stray quote marks in captions:** `"you're`, `genius!"`. The starter strips them now.
11. **Proper nouns lowercased:** "paris", "france". Ricks Clips keeps the script's case. The starter keeps it now.
12. Captions were always one word. Ricks uses 1–3 words. The starter makes 1–2 word chunks; 3 is fine for short words.

**Sound**
13. **The effects were buried** (only +0.3 to +3 dB over the voice at their cues). Then a later draft at +4.4 to +6.4
    dB was "too loud". **Target: each SFX adds about +0.5 to +2.5 dB over the voice at its cue** (its loudest 100 ms ~1
    dB under the speech level); big hits in gaps between words.

**Facts**
14. **The hook leaned on dramatisation:** "all of the city laughed at him" is not documented. Dramatised details
    (mockers, their lines) are fine, but **the hook line must be a true claim**, or clearly a character's reaction ("the
    cooks next door laughed").

## 2. The checklist (draft and final)

**A. Words vs picture (go phrase by phrase down the script)**
- [ ] Line 1: the person and the crazy action are visible in the first 1.5 s.
- [ ] Every named person or group appears when named (crowds, soldiers, sailors…).
- [ ] Every verb has a readable action (stuffing, corking, loading, sailing, popping).
- [ ] The payoff shot shows the payoff object large and clear (full-size check), and the mocker visibly loses.
- [ ] Shot rate like Ricks (`cuts.py`): transitions 0.2–0.3/s, place changes ≤ 0.2/s, median hold ≥ 2 s, ≤ 3
      transitions in the first 6 s, ~0 hard cuts. Every hold is alive (acting, effects, slow drift); a hold may last
      5–6 s if the character acts.

**B. Framing**
- [ ] No character cropped by a frame edge unless it's a deliberate close-up.
- [ ] The first frame after every glide or move already has the subject in frame.
- [ ] Every sign, tag and label fully inside the frame, readable, not covered (lampposts, characters, props).
- [ ] Faces at 30–45% height, never under the captions.

**C. Captions**
- [ ] The script's case kept; no quote marks; spoken punctuation kept.
- [ ] 1–3 word chunks on word onsets; hidden after the last word.

**D. Sound**
- [ ] Voice clear, at its natural pace (words/s of the final = words/s of the raw recording).
- [ ] Music (if any) AUDIBLE but under the voice: `finish.py` default 16 LU under; ducked while the voice talks.
- [ ] Every SFX heard but not loud: +0.5 to +2.5 dB over the voice at its cue; big hits in gaps. No whooshes in the
      first ~10 s; other whooshes and pen/typing textures ~+0.5–1.5 dB.
- [ ] Master −14 LUFS, ≤ −1 dBTP (`finish.py` prints both).

**E. Facts**
- [ ] The hook is a true claim. Dramatised lines are only reactions or quotes from characters.
- [ ] Every number and date checked against a source; the sources listed for the member next to the upload text.

**F. Tools**
- [ ] `look_metrics.py` (clean look targets), `activity.py` (density targets), `cuts.py`, `flicker.py`,
      `analyze_pacing.py`, and the blank-frame scan (render-and-qa.md).
- [ ] A 2 fps contact sheet read twice: once with the script beside it (section A), once muted (does it read without
      sound?).

## 3. How to measure the SFX level
For each SFX cue, take 350 ms from the cue. Compare the master's RMS with the voice track's RMS over the same window
(voice scaled to the master's speech level). Extra = master − voice in dB. Target +0.5 to +2.5 dB.

## 4. Build lessons
**Planning and anchors**
- **Word anchors hit earlier words.** "It" matched "it." in "for it.", "And" matched "a hundred and eighty", "two"
  matched "World War Two", "So" matched "so sure", "The" #3 was "at the corpse" not "The corpse said". `plan_src.py`
  prints the word and time of every anchor: read that list before the first still, and again after every anchor edit.
  Common words (the, him, and, you, so) are the trap; anchor on a rarer neighbour, or give the right occurrence number.
- **The first ~6 s is always heavy cartoon animation**, never a map, a title card or a still. Those seconds decide
  whether people stay. A strong hook: the doer on frame 0 (worm's-eye), over his shoulder onto the people, the key
  object low with dust, the sign, the change happening with stars and puffs, all as ONE take in one set with a few
  camera flights of 0.4–1.0 s, not cuts between sets. Don't hold on empty frames.
- **Too many whooshes is the effect viewers notice most.** No whooshes in the first ~10 s, and every other whoosh ~9 dB
  under the other effects. Long texture effects (pen scratch, typewriter) sit low too. Only short story hits (slam,
  pop, boom) stay at the normal effect level.
- **Crowds in sensitive stories react honestly.** In a story about a dictator or a disaster, people look uneasy (worried
  brows, sweat), never cheering.
- **Bookend like Ricks:** the last shot can return to the opening's landmark, changed (the same sign now reading a new
  number).

**Camera and staging**
- **Cameras inside props.** Close framings went inside a glowing machine core (a solid orange frame) or through desk
  lamps. Check every framing's line of sight against nearby props; keep the camera ≥ 0.5 m from emissive parts.
- **Check the straight-line path of every camera glide**, not only the end framing: a push to a door flew through the
  building in front of it. Render 2–3 frames inside each glide. Move the target or the obstacle.
- **Giant sets: the camera must stay outside the subject's footprint.** A 62 m dome swallowed a camera placed 18 m
  away. Frame giants from far down an avenue (150–230 m), centred, so the buildings lead the eye to them.
- **A landmark behind a facade is hidden from close up.** Frame it from 15+ m, or shrink it, so the subject sits in the
  lower third and the landmark rises above it.
- **Vertical frames are narrow (fov 50 → only ~29° across).** Four buildings spread 20 m sideways never fit; lay them
  out in DEPTH (near-left, mid-right, far-left) under a high camera so depth maps to frame height.
- **Foreground characters 1-3 m from the lens fill the frame.** Put extras ≥ 5 m away in wide framings unless the
  close-up is meant.
- **Sky-tilt transitions (tilt up to the sky, dissolve, tilt down) are a bad default:** ~0.5 s of empty blue frames, and
  `cuts.py` counts each one as two place changes. Use a glide (`cameraAt` in `src/rc/core/plan.ts`) or a flight
  dissolve: the outgoing camera pushes forward ~30% of its distance (0.5-0.6 s), the incoming one settles from pulled
  back (0.7 s), and the two views cross-fade for 0.3 s.
- **Short reframes (≤ 0.6 s) inside a place count as transitions; slow pushes (≥ 1.3 s) mostly don't.** Turn a reframe
  onto the next speaker into a slow push.
- **Effect bursts count as transitions in `cuts.py`.** Keep bursts to ~7 puffs at ~0.7 m and stars ≤ 1.1 m at a wide
  framing, shake ≤ 0.012.
- **`cuts.py` "place changes" over-count inside one set:** a glide from a purple wall to an orange furnace in the SAME
  room counts as a place change. Read the event list and count real world changes by eye before acting on it.
- **Show the "before" state long enough to read before the gag puff** (~0.4 s): start the insert ~0.5 s earlier and put
  the puff on the second word.

**FlatChar**
- **FlatChar cards always face the camera**, so an over-the-shoulder shot of one character onto another is impossible.
  Stage two characters side-on (one screen-left facing right, one screen-right facing left) or give each its own
  framing.
- **Arms:** `armR` is always the screen-right arm and `armL` the screen-left arm, whatever `facing` is. Angles are
  [shoulder from straight down, elbow bend]; `[30, 150]` brings the right hand up beside the chin (good for showing a
  card), `[96, 6]` points sideways, `[150, 20]` cheers. A prop held in front of a FlatChar must sit ~0.08 m toward the
  camera from `flatHandWorld()`, or it vanishes inside the character's card (see the card in `StoryDemo.tsx`).
- **Seated FlatChar:** short legs (`scale.legs ≈ 0.32`) AND put the card low enough that the legs sit inside the seat
  box; on top of the cushion it reads as standing.
- **A character behind a tall prop is invisible.** Pop-ups come from beside it.
- **Hands held behind a counter are invisible.** Raise the character (a step stool, +0.28 m) so the hands clear it.
- **Disappointed/sad:** `brows: "raised"` + `eyes: "half"` + `mouth: "frown"`. `worried` brows can read as angry from
  the side.

**Sets and light**
- **Half-cylinder arches (tombstones, throne tops):** `cylG(r, r, depth, n, false, Math.PI / 2, Math.PI)` with rotation
  `[Math.PI / 2, 0, 0]` gives the TOP half facing the camera.
- **Relief sets without a draw-call explosion:** merge hundreds of stones, bricks, planks and jars into ONE
  vertex-colored mesh per set piece (`toonMaterial({ vertexColors: true })`), built once and cached by key. That gives
  relief (each block catches the light) at a few draw calls.
- **Light shafts as additive frustums read as a hard white wedge** in the clean look. Use a soft additive floor pool and
  dust motes instead.
- **Green glow lights wash the frame.** A glowing object with a 6× point light turned whole shots green; ~2× with a
  2.4 m distance plus a glow sprite reads as "glowing" and keeps the colors.
- **Big sunlit lime-green masses wash out a frame** (L* 68, p5 37 vs Ricks 51 / 13). Lowering exposure alone moved L*
  only 3 points; deeper base greens (`#2f9a3e`, grass `#468e30`, ground `#4a8a34`) plus contrast 1.34 did more.
- **Color changes on a word** (the example's buses): quantize the blend (8 steps) so the material cache stays small.

**Rendering**
- **Load images with `delayRender`, and REDRAW the 3D view before `continueRender`.** During a render the ThreeCanvas
  only draws when the frame number changes, so a texture that arrives later stays black in the first frame of every
  render tab. Load the image, set it in state, call `useThree().advance(performance.now())`, then `continueRender`.
- **Video clips inside the motion-blur composition:** the Sub composition runs at SUB × fps, so `<Sequence from>`,
  `durationInFrames` and `startFrom` must be multiplied by SUB there, or every clip lands 4× too early.
- **A props file overrides the Sub composition's `sub: true` default.** Rendering the Sub with `{"sub": false}` plays
  the story 4× fast and then freezes. Keep two files (`still_props.json` with `sub: false`, `sub_props.json` with
  `sub: true`). Check: a 2 fps sheet of the draft must change all the way to the end.
- **`gpu_lock.py` and quotes:** arguments with quote characters passed through `npx.cmd` on Windows can silently render
  nothing. Pass props as a file: `--props=work/props.json`, and make the file before the render starts.
- **`activity.py` takes `OUT.json` first** (`activity.py out.json draft.mp4`); passing the video first is refused.
- **Fast look-dev: a stills composition.** A composition that takes `times: number[]` and renders frame i at
  `times[i]` gives 20+ half-size stills from one `remotion render --sequence --image-format=jpeg` in under a minute,
  instead of one browser start per `remotion still`. `look_metrics.py` reads `.jpg`/`.png` only: rename `.jpeg` files.
- **Thumbnails without captions:** give the Short a `noCaps` prop and render the thumbnail frames full size instead of
  grabbing caption-burned frames from the final.
- **Patching a final:** re-render only the bad range of the Sub composition (`--frames=` on a multiple of 4, ×4 the
  output frames), splice the sub-frame streams with ffmpeg `trim` + `concat`, then run `finish.py` once on the whole
  stream.
- **A final went white after ~25 s** (GL errors in one tab at concurrency 6, full res) and `flicker.py` missed it. Run
  the blank-frame scan (render-and-qa.md) on every final, and render dense scenes at concurrency ≤ 2 in chunks.
