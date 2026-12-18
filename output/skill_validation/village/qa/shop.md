# QA village_shop: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | occluded | fail | shop: line to a point is blocked | move the camera / the occluder; a foreground object must be motivated (frame or depth cue) and never cover sub |

## measured

- camera/shot: MS lens 22 f/5.6 purpose: a shopfront with awning and sign
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 2.2% pixels crushed to black
- image/flat: luminance std 0.179
- image/empty_region: 19% of the frame is flat / empty
- image/palette: sat 0.47 warm 0.99