# QA street_modern_medium: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | sedan: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: MWS lens 35.0 f/5.6 purpose: the red sedan at the lights
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.3% pixels crushed to black
- image/flat: luminance std 0.136
- image/empty_region: 14% of the frame is flat / empty
- image/palette: sat 0.34 warm 0.46