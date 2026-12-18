# QA plant_exterior_shot_003: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | street_scene: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |
| image | empty_region | fail | 39% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: WS lens 15 f/8.0 purpose: geography: Ford's Highland Park plant opened in 1910 as a second home for the Mod
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/flat: luminance std 0.212
- image/palette: sat 0.06 warm 0.52