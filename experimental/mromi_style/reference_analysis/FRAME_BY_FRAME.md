# Frame by frame: what the three references do, and the rules we take from them

Sources: the three uploaded videos (shot table and labelled still sheets in `shots/`, one still per shot with start time and length),
the checker output in `checker/`, and the shared ideas from the Drive pack "Faceless Cartoon Shorts" (published doc) and its
`blender-shorts.zip` (read as ideas only: no licence stated, nothing copied). `ricks-clips-checker` on GitHub is the same checker we already use.
Observed in the stills unless marked ASSUMPTION. Shot counts come from the checker's automatic shot finder.

## What the shot sheets show
Video 3 (trains, 33 shots, 54 s). Shot lengths 0.8 to 2.7 s, most 1.6 to 2.4 s.
- Sizes alternate shot to shot: macro insert of the coupling (0.8 s) -> wide of the train -> medium of the old lady in the window -> bridge wide ->
  medium single -> close single -> two-shot on the platform -> extreme close of a face -> train rush. No two neighbours share a size.
- One character per shot in most shots; two in the wide establishing shot of the platform; never more than two in this video.
- The same set is shown from many angles (station sign WILLOW END, clock, brick wall, flower boxes) so the place stays recognisable.
- Close-ups fill 70 to 100 % of the frame width with the head; wide shots keep both characters about 1/3 of the width.
- Every named object appears at the word: GUARD plate, hook coupling, rose, letter with seal, hat.
- Motion blur on the passing carriage, steam and falling leaves for life, warm key light with a cool sky.
Video 1 (time test, 19 shots, 40 s).
- Fewer, longer shots with one 6.2 s and one 5.9 s hold, then 0.2 s flashes (shots 3, 5, 13): a rhythm of long, short, short.
- Extreme angles: top-down on the tower, upside-down fall, a 0.2 s eye macro. A wide lens inside the lab (round windows bend).
- Flat 2D inserts: blueprint board, a stack of papers, the number 418073. Colour block per scene (orange lab, blue sky, brown dark room).
- Eight characters in the crash-survivors circle: groups are shown wide and small, singles are close.
Video 2 (car and train, 29 shots, 84 s).
- Title cards for time jumps ("FOUR SUMMERS LATER", "TWO YEARS LATER"), a newspaper and a poster as inserts.
- Photographic-style sky, water, ice and rain behind simple characters; cracks and wind shown in the world, not on the characters.

## Rules to apply (this is what we change in both renderers)
1. Shot size cycle, no two neighbours alike: macro/insert, wide, medium, close, extreme close, two-shot. At least one extreme wide.
2. People per frame: 1 in most shots, 2 in establishing and relation shots, groups only in wide shots and small.
3. Head fill: close-up 0.6 to 1.0 of frame width, medium 0.3 to 0.5, wide 0.12 to 0.2. (Our HEADFILL gate says 0.15 to 0.25 for a full shot.)
4. Shot length 0.8 to 2.7 s, with one or two 5 s holds in a minute and a few 0.2 s flashes on beats.
5. Insert at the word: show the named object in the same second, as a macro or a flat 2D card.
6. A recognisable landmark per place (sign, clock) seen from several angles.
7. Camera never idle: push, orbit, crane, tracking, plus a blur on fast subjects.
8. Warm key against cool sky, one colour family per scene, no muddy green.
9. Captions 1 to 2 words, white with dark outline at about 70 % of the frame height.
10. Drive pack extras: cut on word starts; 4-frame dissolves as the default join; time passes through light, not title cards (video 2 uses cards,
    so both exist); the last shot returns to the first framing so it loops; 10-second preview before any full render.

## Characters (observed)
- White bean head with a thin shaded rim, big ring or dot eyes, line mouth, blush, moustache or cap per role; bean body with the costume drawn on
  (buttons, trim, sash); thin black limbs; hands as round mitts. Costume and hat stay the same across shots and angles.
- Head is about 1/3 to 1/2 of the figure height. The user says our current characters are good; keep them in both renderers.

## Not checked
No audio, no 10 fps frame extraction of every frame (the sheets are one still per shot), no camera-height or lens numbers. ASSUMPTION:
the worlds are 3D renders with 2D characters on top, as the Drive pack says for this channel style.
