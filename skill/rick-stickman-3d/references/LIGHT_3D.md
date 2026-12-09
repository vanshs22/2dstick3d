# Light and depth: what makes a set read as 3D

> `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`; `K/tools` and `SK/tools` are different folders.

Ideas taken from the "3d-animator" skill (a three.js, code-only film skill shared with us as a zip; no licence file, so none of
its code is copied here: these are our own kit components built on its notes). Our engine already had motion blur, AO, bloom and
the grade; these are what the tea shop lacked.

## Rules
- A room has a ceiling. Without one, any shot looking up showed black void above the walls. Light it (plaster, not dark wood).
- Every interior gets a **practical**: a light you can see (`Practical` kit: a bulb or flame that blooms, plus a real warm point
  light). A hanging lamp over the action gives the pool of light the eye goes to; a counter lamp pools on the counter.
- **Dust in the light** (`Dust` kit): 100-300 motes in a box near the light, drifting 12-40 mm/s (a third sinking), small
  (size ~0.008) and faint (opacity ~0.35). Too big or too many reads as white specks on the floor. Keep them off the lens.
- Dark corners are good; flat fill is the enemy. Lower fill before raising the key.
- Every frame is a pure function of the frame number: `Dust` uses a hash, never `Math.random()`.
- Seat every prop: the SUPPORT gate measures a model support's real top (`K/tools/model_probe.py`).
- Not ported (cost on CPU): sub-frame accumulation for soft shadows and sky-fill AO (n x render time), stencil window views.

## Gates that guard the room
CAMROOM fails a camera outside the floor or above the `ceiling` object; SETBLOCK fails a set object between the camera and a face.
