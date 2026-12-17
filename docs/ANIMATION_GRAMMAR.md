# Animation grammar

The rules observed in the references are in `reference_analysis/ANIMATION_GRAMMAR.md` (pose first, face carries the emotion, hands do the story, motion by blur, world motion, contact).

How the storyboard applies them before any animation exists:

- **Each shot is one readable key pose.** It is set in `shots.json` with `act` (stand, run, walk, point, reach, hold_hand, phone, sit_drive, recoil, crouch, wave), `expr` and a `face` target.
- **Action shots have keyframes** (start / action / end, or contact / debris). They fix the main poses that animation will interpolate, with anticipation and follow-through added at the animation stage.
- **Hands touch what they act on.** `hold_hand` and `reach` share one world target point. The facing lint flags a hand target behind the body.
- **World motion per shot:** steam on the loco, smoke from the bonnet, lamps lit or dark, the barrier swing.

Still owed for animation (after approval): walk and run cycles with foot locking, blink and idle breathing, lip shapes for the dialogue line, and motion blur on the train.
