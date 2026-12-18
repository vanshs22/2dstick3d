# QA street_1905_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | street: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: geography of the street: both rows, lamps, depth
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/flat: luminance std 0.117
- image/empty_region: 27% of the frame is flat / empty
- image/palette: sat 0.29 warm 0.98