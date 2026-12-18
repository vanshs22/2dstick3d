# QA forest_autumn_close: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | clip_lo | fail | 38.0% pixels crushed to black | raise ambient / fill; large black areas lose the subject |

## measured

- camera/shot: MCU lens 55.0 f/2.8 purpose: face against layered foliage
- image/clip_hi: 0.0% pixels clipped to white
- image/flat: luminance std 0.170
- image/empty_region: 25% of the frame is flat / empty
- image/palette: sat 0.69 warm 0.91