# QA smoke_exterior_low: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | house: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |
| image | empty_region | fail | 31% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: LOW lens 27.0 f/5.6 purpose: the cottage looms
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.4% pixels crushed to black
- image/flat: luminance std 0.169
- image/palette: sat 0.64 warm 1.00