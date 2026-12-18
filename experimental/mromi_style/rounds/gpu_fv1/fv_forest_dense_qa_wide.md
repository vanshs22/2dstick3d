# QA forest_dense_wide: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | clip_lo | fail | 31.2% pixels crushed to black | raise ambient / fill; large black areas lose the subject |

## measured

- camera/shot: WS lens 28.0 f/8.0 purpose: figure small in the forest: scale, depth, silhouettes
- image/clip_hi: 0.0% pixels clipped to white
- image/flat: luminance std 0.135
- image/empty_region: 11% of the frame is flat / empty
- image/palette: sat 0.68 warm 0.46