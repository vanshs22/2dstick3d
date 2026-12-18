# QA railway_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | car: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: where the car stands on the crossing
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.7% pixels crushed to black
- image/flat: luminance std 0.181
- image/empty_region: 23% of the frame is flat / empty
- image/palette: sat 0.33 warm 0.91