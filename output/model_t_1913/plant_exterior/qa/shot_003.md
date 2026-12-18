# QA plant_exterior_shot_003: FAIL (3 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | street_scene: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |
| image | flat | fail | luminance std 0.076 | add light/shadow contrast, depth haze, and material variation; the frame is a flat tone |
| image | empty_region | fail | 58% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: EWS lens 21.0 f/11.0 purpose: geography: Ford's Highland Park plant opened in 1910 as a second home for the Mod
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/palette: sat 0.58 warm 1.00