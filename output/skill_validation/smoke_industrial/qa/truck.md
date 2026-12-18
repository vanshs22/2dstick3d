# QA smoke_industrial_truck: FAIL (2 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | truck: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |
| image | empty_region | fail | 47% of the frame is flat / empty | add geography / mid-ground / vegetation layer there (scatter with density zone) or reframe |

## measured

- camera/shot: MS lens 42.5 f/4.0 purpose: the truck waits
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.0% pixels crushed to black
- image/flat: luminance std 0.141
- image/palette: sat 0.06 warm 0.04