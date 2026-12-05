# Proof A and B: review after the fix round (final-quality renders, every 4th/6th frame inspected)

## Ghosting root cause (instrumented, not guessed)
Reproduced by rendering frames 0,15,30,45 in sequence and dumping the scene: 5 cards, alphaTest 0.5 (opaque), no duplicates, polygonOffset not the cause (frame identical with it off).
The ghost was `main.js` view crossfade: when a card's view (front/side/back) or facing changed, a 5-frame canvas crossfade blended two different poses at partial alpha into ONE texture. Removed (hard switch). Cards are opaque again.
Also: `window.ctx` is exposed and render.mjs `DBG=<js>` evaluates an expression per frame for instrumentation. `QC=1` renders a composition overlay (bboxes, head circles, eyelines, thirds) and prints QC issues (web/qc.js).

## Test A (3.4 s, proof/proofA.mp4, proofA_sheet.jpg)
Shots: A1 crane dive from above the derrick onto the hanging block; A2 lateral dolly from the hauling crew (mast, haul line, ship behind) to Tudor beside the block; A3 push to Tudor, block edge behind him.
New: `liftRig` (block-and-tackle with three falls, sling legs, strapping, haul line to the crew, pendulum sway lagging the hook, pulse from the crew). The load is lowered to just above the deck so Tudor's touch is physically possible.
Works: continuous space (ice -> tackle -> crew -> ship -> Tudor), block visibly supported, A1 reads as a hook, Tudor's face reads and the ice stays in frame to the end.
Defects left: A1->A2 cut jumps from block close-up to crew (needs a bridging move); a black bollard dominates the foreground at A2 start; Tudor shows his back for ~6 frames while the camera passes him (A2 frames 48-52) and his face is partly cropped at the right edge there; ice looks like a glass panel with white refraction streaks and ghost images of the cards behind it; the crew's pull is a held pose, not a rhythm; barrel/crate scans still removed, so the pier is bare.

## Test B (5.0 s, proof/proofB.mp4, proofB_sheet.jpg)
Blocking redone (ice centre; m1 beside it in profile, m2 opposite, m3 and Tudor behind; nobody on the camera side of the ice). Hand-staggered performance: m1 thinks -> touches ice -> double-take -> bends over laughing -> slaps knee -> wipes tear; m2 notices m1 (double-take) -> laughs -> slaps knee; m3 points laughing -> bends; Tudor calm, then a small smile. Eyelines retarget (ice -> m1 -> m2).
Works: the story reads muted (touch, recoil, laugh spreading, calm Tudor flanked by laughing merchants); close-up of m1 is the best performance frame so far; the Tudor shot through the group frames him on the centre with laughing heads either side.
Defects left: B1 establishing is small (heads 6-9 % of frame height; a four-person row is inherently small in 9:16); B4 crane end is low-information; m1's elbows in 'laughBend'/'touch' still trigger zig-zag lint (visible as folded arms in some frames); the touch contact in B1 is tiny in the wide shot; m2 loses the right edge in B2b; characters are still flat cards seen at nearly the same angle.

## Verdict
A: passes the 'compelling continuous hook' test partially (first 1.5 s good, A2 transition weak). B: first convincing multi-character interaction, but the wide shot is weak. Neither is final. Test C not started, as instructed.
